#!/usr/bin/env python3
"""Local media evidence pipeline. No external service calls except optional model download."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, math, re, shutil, subprocess, sys, time, zipfile
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter

STAMP = r'(?:\d{1,3}:)?\d{1,2}:\d{2}(?:[.,]\d{1,3})?'
STAMP_LINE = re.compile(r'^\s*\[?('+STAMP+r')\]?\s*(?:-->\s*('+STAMP+r').*)?$')
STAMP_INLINE = re.compile(r'^\s*\[('+STAMP+r')\]\s*(.*)$')
BARE_INLINE = re.compile(r'^\s*('+STAMP+r')\s+(.+)$')

def save(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    content = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.",
                                     mode="w", encoding="utf-8", delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(content)
            handle.flush()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def sec(value):
    if isinstance(value,(int,float)): n=float(value)
    else:
        parts=str(value).replace(',','.').split(':')
        if len(parts)>3: raise ValueError('Invalid timestamp: '+str(value))
        nums=[float(p) for p in parts]
        if len(nums)>1 and (nums[-1]>=60 or (len(nums)==3 and nums[-2]>=60)):
            raise ValueError('Invalid clock timestamp: '+str(value))
        n=sum(x*60**i for i,x in enumerate(reversed(nums)))
    if not math.isfinite(n) or n<0:raise ValueError('Timestamp must be finite and nonnegative')
    return n

def fmt(t):
    return f'{int(t//3600):02d}:{int(t%3600//60):02d}:{t%60:06.3f}'

def run(cmd,timeout=120):
    p=subprocess.run([str(x) for x in cmd],capture_output=True,text=True,timeout=timeout)
    if p.returncode:raise RuntimeError(f'{Path(str(cmd[0])).name} exit {p.returncode}: {p.stderr[-2000:]}')
    return p.stdout

def probe(path):
    data=json.loads(run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',path]))
    duration=float(data.get('format',{}).get('duration',0))
    if not math.isfinite(duration) or duration<=0:raise ValueError('Media has no positive finite duration')
    return {'path':str(Path(path).resolve()),'duration_seconds':duration,
            'size_bytes':Path(path).stat().st_size,
            'streams':[{k:s[k] for k in ('index','codec_type','codec_name','width','height','sample_rate','channels') if k in s} for s in data['streams']]}

def fingerprint(path):
    p=Path(path); h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(8*1024*1024),b''):h.update(block)
    return {'path':str(p.resolve()),'size_bytes':p.stat().st_size,'sha256':h.hexdigest()}

def read_transcript(path):
    p=Path(path)
    if p.suffix.lower()=='.docx':
        with zipfile.ZipFile(p) as z:root=ET.fromstring(z.read('word/document.xml'))
        ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
        lines=[''.join(t.text or '' for t in x.findall('.//w:t',ns)) for x in root.findall('.//w:p',ns)]
        boundary=next((i for i,s in enumerate(lines) if s.strip()=='📖 Transcript'),None)
        return lines[boundary+1:] if boundary is not None else lines, '\n'.join(lines), (boundary+2 if boundary is not None else 1)
    return p.read_text(encoding='utf-8-sig').splitlines(),p.read_text(encoding='utf-8-sig'),1

def parse_captions(lines):
    records=[];preamble=[];blocks=[];block=[]
    for number,line in enumerate(lines,1):
        if not line.strip():
            if block:blocks.append(block);block=[]
        else:block.append((number,line))
    if block:blocks.append(block)
    cue_re=re.compile(r'^('+STAMP+r')\s+-->\s+('+STAMP+r')')
    # Some YouTube-generated VTT tracks separate the time header from its
    # payload with blank lines. Only join when the open cue has no payload and
    # the next nonempty block is neither a new cue nor VTT metadata.
    if lines and lines[0].lstrip("\ufeff").startswith("WEBVTT"):
        merged = []
        for block in blocks:
            if (merged and len(merged[-1]) == 1 and cue_re.match(merged[-1][0][1].strip())
                    and not block[0][1].strip().startswith(("NOTE", "STYLE", "REGION", "WEBVTT"))
                    and not any(cue_re.match(line.strip()) for _, line in block[:2])):
                merged[-1].extend(block)
            else:
                merged.append(block)
        blocks = merged
    for block in blocks:
        first=block[0][1].strip()
        # VTT comments/metadata are blocks, not keywords inside cue text.
        if first.startswith('WEBVTT') or first=='NOTE' or first.startswith('NOTE ') or first in ('STYLE','REGION'):
            preamble.extend({'line':n,'text':t} for n,t in block);continue
        index=next((i for i,(_,line) in enumerate(block[:2]) if cue_re.match(line.strip())),None)
        if index is None:raise ValueError('Caption block lacks timing at line '+str(block[0][0]))
        m=cue_re.match(block[index][1].strip());speech=block[index+1:]
        if not speech:continue
        row={'id':f'R{len(records)+1:06d}','start':sec(m[1]),'end':sec(m[2]),'text':'\n'.join(t for _,t in speech),'source_lines':[n for n,_ in speech]}
        if index:row['cue_identifier']=block[0][1]
        records.append(row)
    return records,preamble

def parse_transcript(path):
    p=Path(path)
    if p.suffix.lower()=='.json':
        data=json.loads(p.read_text());items=data if isinstance(data,list) else data.get('segments',data.get('records',[]))
        if not isinstance(items,list):raise ValueError('JSON must contain a segments/records list')
        records=[]
        for i,item in enumerate(items,1):
            text=str(item.get('text','')).strip()
            if not text:continue
            start=item.get('start',item.get('t'));end=item.get('end')
            records.append({'id':f'R{i:06d}','start':sec(start) if start is not None else None,'end':sec(end) if end is not None else None,'text':text,'source_lines':[i]})
        return records,[],p.read_text()
    lines,full,firstline=read_transcript(p)
    if p.suffix.lower() in ('.srt','.vtt'):
        records,preamble=parse_captions(lines)
        return records,preamble,full
    records=[];preamble=[];current=None
    caption=p.suffix.lower() in ('.srt','.vtt')
    note=False
    def new(start,end,text,line):
        nonlocal current
        current={'id':f'R{len(records)+1:06d}','start':start,'end':end,'text':text,'source_lines':[line] if text else []}
        records.append(current)
    for number,line in enumerate(lines,firstline):
        s=line.strip()
        if not s:
            note=False
            continue
        if caption and (s.startswith(('WEBVTT','Kind:','Language:','NOTE','STYLE','REGION')) or note):
            preamble.append({'line':number,'text':line});note=s.startswith(('NOTE','STYLE','REGION')) or note;continue
        if caption and s.isdigit() and number-firstline+1 < len(lines) and '-->' in lines[number-firstline+1]:continue
        # Caption cue timing includes positioning settings; isolate the end timestamp.
        m=re.match(r'^('+STAMP+r')\s+-->\s+('+STAMP+r')',s) if caption else None
        if m:
            new(sec(m[1]),sec(m[2]),'',number);continue
        m=STAMP_LINE.match(s)
        if m:
            new(sec(m[1]),sec(m[2]) if m[2] else None,'',number);continue
        m=STAMP_INLINE.match(s) or (BARE_INLINE.match(s) if not caption else None)
        if m:
            new(sec(m[1]),None,m[2],number);continue
        if current is None:preamble.append({'line':number,'text':line})
        else:
            current['text']+= ('\n' if current['text'] else '')+line
            current['source_lines'].append(number)
    records=[x for x in records if x['text'].strip()]
    if not records:
        records=[{'id':f'R{i:06d}','start':None,'end':None,'text':x['text'],'source_lines':[x['line']]} for i,x in enumerate(preamble,1)]
        preamble=[]
    for i,x in enumerate(records,1):x['id']=f'R{i:06d}'
    return records,preamble,full

def validate_records(records,duration=None,offset=0):
    if not records:raise ValueError('No transcript records; ingestion incomplete')
    previous=-1
    for r in records:
        if r['start'] is None:continue
        start=r['start'];end=r['end']
        if not math.isfinite(start) or start<0:raise ValueError('Invalid start time')
        if start<previous:raise ValueError('Transcript timestamps are not monotonic')
        if end is not None and (not math.isfinite(end) or end<start):raise ValueError('Invalid cue end')
        if start+offset<0:raise ValueError('Offset moves transcript before media start')
        if duration is not None and (start+offset>duration+0.25 or (end is not None and end+offset>duration+0.25)):
            raise ValueError('Transcript exceeds media duration; inspect alignment')
        previous=start

def segment(records,out,minutes=10,words=1500,offset=0,duration=None):
    if minutes<=0 or words<=0:raise ValueError('Segment sizes must be positive')
    groups={};untimed=0;wordcount=0
    for r in records:
        if r['start'] is None:
            key=('untimed',untimed)
            if wordcount and wordcount+len(r['text'].split())>words:untimed+=1;wordcount=0;key=('untimed',untimed)
            wordcount+=len(r['text'].split())
        else:key=('timed',int((r['start']+offset)//(minutes*60)))
        groups.setdefault(key,[]).append(r)
    index=[];emitted=[]
    for i,(key,items) in enumerate(groups.items(),1):
        start=key[1]*minutes*60 if key[0]=='timed' else None
        end=min(start+minutes*60,duration) if start is not None and duration is not None else (start+minutes*60 if start is not None else None)
        path=out/f'{i:03d}.md';body=[f'# Segment {i:03d}', '',f"Range: {fmt(start)+' to '+fmt(end) if start is not None else 'untimed; no video alignment'}",'', '## Source records','']
        for r in items:
            stamp=f'[{fmt(r["start"]+offset)}] ' if r['start'] is not None else ''
            body += [f'{stamp}[{r["id"]}] {r["text"]}',''];emitted.append(r['id'])
        save(path,'\n'.join(body));index.append({'id':f'S{i:03d}','file':str(path.name),'start':start,'end':end,'record_ids':[r['id'] for r in items]})
    expected=[r['id'] for r in records]
    if sorted(emitted)!=sorted(expected) or len(set(emitted))!=len(expected):raise RuntimeError('Coverage loss/duplication')
    save(out/'index.json',index)
    return {'input_records':len(expected),'output_records':len(emitted),'missing_ids':sorted(set(expected)-set(emitted)),'duplicate_ids':[key for key, count in Counter(emitted).items() if count > 1],'segments':len(index),'passed':True}

def asr(media,out,model,start,end,language,engine=None):
    import wave

    import numpy as np
    from faster_whisper import WhisperModel
    info=probe(media)
    if not any(s['codec_type']=='audio' for s in info['streams']):raise ValueError('Media has no audio stream')
    end=info['duration_seconds'] if end is None else end
    if start<0 or end<=start or end>info['duration_seconds']+0.05:raise ValueError('ASR window outside media')
    wav=out/'audio.wav'
    run(['ffmpeg','-nostdin','-v','error','-ss',start,'-i',media,'-t',end-start,'-map','0:a:0','-ac','1','-ar','16000','-c:a','pcm_s16le','-y',wav],timeout=1800)
    print('Audio extracted; starting local ASR',flush=True)
    if engine is None:
        engine=WhisperModel(model,device='cpu',compute_type='int8')
    # FFmpeg already produced model-rate PCM. Pass samples directly so the
    # transcriber does not re-decode the same audio with a second media stack.
    with wave.open(str(wav), "rb") as audio:
        samples = np.frombuffer(audio.readframes(audio.getnframes()), dtype="<i2")
    waveform = samples.astype(np.float32) / 32768
    # Alignment keeps cue bounds tied to the words after VAD has skipped
    # silence. Unaligned segment ends can reach the next speech island.
    stream, details = engine.transcribe(
        waveform, beam_size=5, vad_filter=True, language=language, word_timestamps=True
    )
    records=[];last_progress=0
    # Incremental journal survives a long-run interruption.
    with (out/'asr-progress.jsonl').open('w') as journal:
        for i,s in enumerate(stream,1):
            if not s.text.strip():continue
            row={'id':f'R{i:06d}','start':float(s.start)+start,'end':min(float(s.end)+start,end),'text':s.text.strip(),'source_lines':[]}
            records.append(row);journal.write(json.dumps(row,ensure_ascii=False)+'\n');journal.flush()
            if s.end-last_progress>=60:print(f'ASR through {fmt(float(s.end)+start)}',flush=True);last_progress=s.end
    return records,{'method':'faster-whisper','model':model,'language':details.language,'language_probability':details.language_probability,'start':start,'end':end,'scope':'full' if start==0 and end==info['duration_seconds'] else 'partial'}

def ingest(a):
    out=Path(a.out)
    if out.exists() and any(out.iterdir()):raise ValueError('Output is not empty; choose a new run directory')
    out.mkdir(parents=True,exist_ok=True);raw=out/'raw';raw.mkdir(exist_ok=True)
    manifest={'schema':1,'status':'running','started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'stages':[],'offset_seconds':a.offset,'alignment_verified':False}
    save(out/'manifest.json',manifest);started=time.monotonic()
    def stage(name,result):
        manifest['stages'].append({'name':name,'status':'complete','result':result});save(out/'manifest.json',manifest)
    try:
        info=probe(a.media) if a.media else None
        manifest['media']=info
        if a.media:manifest['media_fingerprint']=fingerprint(a.media)
        stage('probe',info or 'no media supplied')
        if a.transcript:
            records,preamble,full=parse_transcript(a.transcript)
            manifest['transcript_fingerprint']=fingerprint(a.transcript)
            shutil.copyfile(a.transcript,raw/('supplied'+Path(a.transcript).suffix))
            save(raw/'document-text.txt',full);save(raw/'preamble.json',preamble)
            manifest['transcription']={'method':'supplied','scope':'supplied-document; completeness against audio unverified','preamble_lines':len(preamble)}
        else:
            if not a.media:raise ValueError('Supply --media and/or --transcript')
            records,method=asr(a.media,raw,a.model,a.asr_start,a.asr_end,a.language)
            manifest['transcription']=method
        save(raw/'records.json',records)
        validate_records(records,info['duration_seconds'] if info else None,a.offset)
        stage('transcript',{'records':len(records),'method':manifest['transcription']})
        coverage=segment(records,out/'segments',a.minutes,offset=a.offset,duration=info['duration_seconds'] if info else None)
        save(out/'coverage.json',coverage);stage('segment',coverage)
        manifest['status']='ready-for-extraction';manifest['knowledge_status']='not-extracted';manifest['visual_status']='not-inspected'
    except Exception as ex:
        manifest['status']='failed';manifest['error']=str(ex)
        manifest['elapsed_seconds']=round(time.monotonic()-started,3);save(out/'manifest.json',manifest);raise
    manifest['elapsed_seconds']=round(time.monotonic()-started,3);save(out/'manifest.json',manifest)
    print(json.dumps({'out':str(out.resolve()),'status':manifest['status'],'coverage':coverage}))

def frames(a):
    out=Path(a.out)
    if out.exists() and any(out.iterdir()):raise ValueError('Frame output is not empty')
    out.mkdir(parents=True,exist_ok=True);info=probe(a.media)
    if not any(s['codec_type']=='video' for s in info['streams']):raise ValueError('No video stream')
    if not a.at or len(a.at)>100:raise ValueError('Supply 1 to 100 explicit frame timestamps')
    if len(set(a.at))!=len(a.at):raise ValueError('Duplicate frame timestamps')
    manifest={'status':'running','source':info,'frames':[]};save(out/'frames.json',manifest)
    try:
        for t in a.at:
            if t<0 or t>=info['duration_seconds']:raise ValueError('Frame timestamp outside video')
            f=out/f'frame-{t:012.3f}s.jpg'
            if f.exists():raise ValueError('Frame filename collision')
            run(['ffmpeg','-nostdin','-v','error','-ss',t,'-i',a.media,'-frames:v','1','-q:v','2','-y',f])
            if not f.exists() or f.stat().st_size==0:raise ValueError('No decoded frame')
            manifest['frames'].append({'file':f.name,'source_seconds':t,'inspected':False})
            save(out/'frames.json',manifest)
        manifest['status']='captured-not-reviewed'
    except Exception as ex:
        manifest['status']='failed';manifest['error']=str(ex);save(out/'frames.json',manifest);raise
    save(out/'frames.json',manifest);print(json.dumps(manifest))

def clip(a):
    out=Path(a.out)
    if out.exists():raise ValueError('Clip already exists; refusing overwrite')
    out.parent.mkdir(parents=True,exist_ok=True)
    sidecar=out.with_suffix(out.suffix+'.json')
    if sidecar.exists():raise ValueError('Clip run record already exists; choose a new output')
    manifest={'status':'preflight','source_path':str(Path(a.media).resolve()),'start':a.start,'end':a.end,'editorial_status':'source-excerpt-not-reviewed'}
    save(sidecar,manifest)
    try:
        info=probe(a.media);manifest['source']=info
        if a.end<=a.start or a.start<0 or a.end>info['duration_seconds']+0.05:raise ValueError('Clip window outside media')
        if not any(s['codec_type']=='video' for s in info['streams']):raise ValueError('Clip requires video')
        duration=a.end-a.start;manifest['expected_duration']=duration;manifest['status']='rendering';save(sidecar,manifest)
        run(['ffmpeg','-nostdin','-v','error','-ss',a.start,'-i',a.media,'-t',duration,'-map','0:v:0','-map','0:a:0?','-c:v','libx264','-preset','fast','-crf','20','-c:a','aac','-movflags','+faststart','-n',out],timeout=1800)
        actual=probe(out);manifest['output']=actual
        if abs(actual['duration_seconds']-duration)>0.25:raise ValueError('Rendered clip duration mismatch')
        manifest['status']='exported-not-reviewed'
    except Exception as ex:
        manifest['status']='failed';manifest['error']=str(ex);save(sidecar,manifest);raise
    save(sidecar,manifest);print(json.dumps(manifest))

def doctor():
    print(json.dumps({'python':sys.version,'ffmpeg':shutil.which('ffmpeg'),'ffprobe':shutil.which('ffprobe'),'faster_whisper':bool(importlib.util.find_spec('faster_whisper')),'yt_dlp_optional':bool(importlib.util.find_spec('yt_dlp'))},indent=2))

def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('doctor')
    p=sub.add_parser('ingest');p.add_argument('--media');p.add_argument('--transcript');p.add_argument('--out',required=True);p.add_argument('--minutes',type=int,default=10);p.add_argument('--offset',type=float,default=0);p.add_argument('--model',default='base');p.add_argument('--language');p.add_argument('--asr-start',type=sec,default=0);p.add_argument('--asr-end',type=sec)
    p=sub.add_parser('frames');p.add_argument('--media',required=True);p.add_argument('--at',type=sec,nargs='+',required=True);p.add_argument('--out',required=True)
    p=sub.add_parser('clip');p.add_argument('--media',required=True);p.add_argument('--start',type=sec,required=True);p.add_argument('--end',type=sec,required=True);p.add_argument('--out',required=True)
    a=parser.parse_args()
    try:
        if a.command=='doctor':doctor()
        elif a.command=='ingest':ingest(a)
        elif a.command=='frames':frames(a)
        elif a.command=='clip':clip(a)
    except Exception as ex:
        print(json.dumps({'status':'failed','error':str(ex)}),file=sys.stderr);return 1
    return 0
if __name__=='__main__':raise SystemExit(main())
