"""Prepare, never commit, a native device staging root and an explicitly limited XML fallback."""
import argparse,json,hashlib,shutil,subprocess,concurrent.futures,xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote
ap=argparse.ArgumentParser();ap.add_argument('--decoded',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--current-tracks',type=Path);ap.add_argument('--stage-root',type=Path);a=ap.parse_args()
assert not a.output.exists(),'Use a new output directory';a.output.mkdir(parents=True)
r=json.loads(a.decoded.read_text());source=Path(r['summary']['source_root']).resolve();tracks={t['id']:t for t in r['tracks']};pls=r['playlists'];assert len(pls)==1,'Select one playlist per proof'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((a.decoded.parent/'source-manifest.json').read_text());assert all(sha(Path(f['path']))==f['sha256'] for f in manifest)
def dump(name,x):(a.output/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
# This XML is a fallback candidate, not proof of equivalent native import.
xml=ET.Element('DJ_PLAYLISTS',Version='1.0.0');ET.SubElement(xml,'PRODUCT',Name='DJ Indiana device-import preparation',Version='0.1',Company='Local project');col=ET.SubElement(xml,'COLLECTION',Entries=str(len(tracks)))
for t in tracks.values():
 m=t['metadata'];p=Path(t['audio_path']);attrs={'TrackID':str(t['id']),'Name':t['title'],'Artist':t['artist'],'Album':t['album'],'Genre':t['genre'],'Tonality':t['key'],'AverageBpm':str(t['bpm']),'TotalTime':str(m['duration']),'Size':str(p.stat().st_size),'SampleRate':str(m['sampleRate']),'BitRate':str(m['bitrate']),'Year':str(m['year']),'Rating':str(int(m['rating'])*51),'Comments':m.get('comment',''),'Location':'file://localhost'+quote(str(p),safe='/')}
 assert 0<=int(m['rating'])<=5,'Native PDB rating must be 0..5 before XML conversion'
 node=ET.SubElement(col,'TRACK',attrs)
 for g in t['beatgrids']:
  for b in g['beats']:
   assert 1<=b['beatNumber']<=4
   ET.SubElement(node,'TEMPO',Inizio=f"{b['time']/1000:.3f}",Bpm=f"{b['tempo']/100:.2f}",Metro='4/4',Battito=str(b['beatNumber']))
 for c in t['cues']:
  attrs={'Name':c['comment'],'Type':'4' if c['kind']=='loop' else '0','Start':f"{c['start_ms']/1000:.3f}",'Num':str(c['hot_cue_number']-1 if c['bank']=='hot' else -1)}
  if c['kind']=='loop':attrs['End']=f"{c['end_ms']/1000:.3f}"
  ET.SubElement(node,'POSITION_MARK',attrs)
pt=ET.SubElement(xml,'PLAYLISTS');top=ET.SubElement(pt,'NODE',Name='ROOT',Type='0',Count='1');pl=pls[0];pn=ET.SubElement(top,'NODE',Name='DJ Indiana Import Test — '+pl['name'],Type='1',KeyType='0',Entries=str(len(pl['entries'])))
for e in pl['entries']:ET.SubElement(pn,'TRACK',Key=str(e['track_id']))
xmlpath=a.output/'xml-fallback-candidate.xml';ET.ElementTree(xml).write(xmlpath,encoding='UTF-8',xml_declaration=True)
check=ET.parse(xmlpath).getroot();assert [int(x.get('Key')) for x in check.findall('.//PLAYLISTS/NODE/NODE/TRACK')]==[e['track_id'] for e in pl['entries']]
for t in tracks.values():
 node=next(n for n in check.find('COLLECTION') if int(n.get('TrackID'))==t['id']);assert len(node.findall('POSITION_MARK'))==len(t['cues']);assert int(node.get('Rating'))==int(t['metadata']['rating'])*51;assert node.get('Comments')==t['metadata'].get('comment','')
 assert [(round(float(n.get('Start'))*1000),round(float(n.get('End'))*1000) if n.get('End') else None,int(n.get('Num'))) for n in node.findall('POSITION_MARK')]==[(c['start_ms'],c['end_ms'],c['hot_cue_number']-1 if c['bank']=='hot' else -1) for c in t['cues']]
 assert len(node.findall('TEMPO'))==sum(len(g['beats']) for g in t['beatgrids'])
# Inspect actual durations to flag cue points beyond media, without editing tags/audio.
probe=shutil.which('ffprobe')
def probe_track(t):
 p=Path(t['audio_path']);info={'track_id':t['id'],'title':t['title'],'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p),'max_cue_loop_time_ms':max((c['end_ms'] or c['start_ms'] for c in t['cues']),default=0)}
 if probe:
  q=subprocess.run([probe,'-v','error','-show_entries','format=duration','-of','json',str(p)],capture_output=True,text=True,check=True);info['duration_seconds']=float(json.loads(q.stdout)['format']['duration']);info['cue_beyond_reported_duration']=info['max_cue_loop_time_ms']>info['duration_seconds']*1000+100
 return info
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:durations=list(pool.map(probe_track,tracks.values()))
dump('audio-validation.json',durations)
current=[json.loads(x) for x in a.current_tracks.open()] if a.current_tracks else []
exact=[{'source_track_id':t['id'],'existing_id':c['ID'],'path':t['audio_path']} for t in tracks.values() for c in current if c['FolderPath'].casefold()==t['audio_path'].casefold()]
basenames=[{'source_track_id':t['id'],'source_title':t['title'],'existing_id':c['ID'],'existing_path':c['FolderPath']} for t in tracks.values() for c in current if Path(c['FolderPath']).name.casefold()==Path(t['audio_path']).name.casefold()]
dump('existing-track-review.json',{'exact_audio_path_matches':exact,'same_basename_candidates_not_confirmed_matches':basenames,'limit':'No full-library audio fingerprinting. Same title/filename is not proof of identical audio. Native importer duplicate/metadata prompts require inspection.'})
staged=[]
if a.stage_root:
 target=a.stage_root.resolve();assert target!=source and source not in target.parents and target not in source.parents
 target.mkdir(parents=True,exist_ok=True)
 assert not (target/'Contents').exists() and not (target/'PIONEER').exists(),'Never merge over an existing device export'
 for folder in ['Contents','PIONEER']:shutil.copytree(source/folder,target/folder)
 for f in manifest:
  if Path(f['relative_path']).parts[0] not in ['Contents','PIONEER']:continue
  dest=target/f['relative_path'];assert sha(dest)==f['sha256'];staged.append({'relative_path':f['relative_path'],'sha256':f['sha256']})
 dump('staged-source-files.json',staged)
assert all(sha(Path(f['path']))==f['sha256'] for f in manifest)
dump('import-plan.json',{'state':'PREPARED_NOT_IMPORTED','source_root':str(source),'selected_playlist':pl['name'],'tracks':len(pl['entries']),'source_hot_cues':r['summary']['hot_cues'],'source_hot_loops':r['summary']['hot_loops'],'source_memory_cues':r['summary']['memory_cues'],'source_beatgrid_records':r['summary']['beatgrid_records'],'preferred_route':'Rekordbox native Devices → playlist → Import Playlist; select Copy to a permanent audio destination, then read-back verification.','native_staging_root':str(a.stage_root) if a.stage_root else None,'staged_files_byte_verified':len(staged),'native_staging_is_recognized_device':False,'xml_candidate':str(xmlpath.resolve()),'xml_order_times_slots_and_beat_markers_roundtrip_checked':True,'xml_rating_scale_and_track_comments_roundtrip_checked':True,'xml_runtime_import_verified':False,'xml_limits':['Modern hot-cue slots D-H must be tested in installed app; old official schema only documents A-C.','Native cue colors, active-loop flags, loop fractions and opaque fields are retained in decoded/native evidence but not asserted preserved by this XML.','Each original beat is represented by a TEMPO marker; runtime treatment of this dense grid requires validation.','Waveform/phrase/device settings are not represented by XML. XML contains a common track-metadata subset; the full original metadata remains in decoded/native evidence.'],'source_database_audio_size_warnings':r['summary']['warnings'],'audio_probe_available':bool(probe),'cues_beyond_actual_audio_duration':[x for x in durations if x.get('cue_beyond_reported_duration')],'exact_existing_path_matches':len(exact),'same_basename_candidates':len(basenames),'original_source_hashes_unchanged':True,'live_library_written':False})
print(json.dumps({'state':'PREPARED_NOT_IMPORTED','tracks':len(pl['entries']),'cue_loop_definitions':sum(len(t['cues']) for t in tracks.values()),'staged_files':len(staged),'exact_path_collisions':len(exact),'same_basename_candidates':len(basenames),'audio_duration_overruns':sum(x.get('cue_beyond_reported_duration',False) for x in durations)}))
