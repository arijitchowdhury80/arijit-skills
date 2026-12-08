#!/usr/bin/env python3
import json,subprocess,tempfile,unittest,sys,zipfile
from pathlib import Path
import video

class EvidenceTests(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def parse(self,text,suffix='.md'):
        p=self.root/('input'+suffix);p.write_text(text);return video.parse_transcript(p)
    def test_continuation(self):
        records,pre,_=self.parse('Title\n[00:00:20]\nSpeaker: alpha\ncontinuation\n[00:10:10] beta\nmore\n')
        self.assertEqual([x['text'] for x in records],['Speaker: alpha\ncontinuation','beta\nmore'])
        self.assertEqual(pre[0]['text'],'Title')
        result=video.segment(records,self.root/'segments');self.assertEqual(result['output_records'],2);self.assertEqual(result['segments'],2)
    def test_bare_timestamps(self):
        r,_,_=self.parse('00:00:20\nSpeaker: first\n00:10:10\nSpeaker: second')
        self.assertEqual([x['start'] for x in r],[20,610])
    def test_srt_numeric_speech(self):
        r,_,_=self.parse('1\n00:00:01,000 --> 00:00:03,000\n42\nwords\n\n2\n00:00:03,000 --> 00:00:04,000\nnext','.srt')
        self.assertEqual(r[0]['text'],'42\nwords');self.assertEqual(r[0]['end'],3)
    def test_vtt(self):
        r,pre,_=self.parse('WEBVTT\n\n00:00:01.000 --> 00:00:03.000 align:start\nHello\nworld','.vtt')
        self.assertEqual(r[0]['text'],'Hello\nworld');self.assertEqual(r[0]['start'],1)
    def test_vtt_note_inside_speech_and_cue_ids(self):
        r,pre,_=self.parse('WEBVTT\n\nintro\n00:00:01.000 --> 00:00:03.000\nNOTE this distinction carefully.\nA continuation.\n\nsecond-cue\n00:00:03.000 --> 00:00:04.000\n42','.vtt')
        self.assertEqual(r[0]['text'],'NOTE this distinction carefully.\nA continuation.')
        self.assertEqual(r[1]['text'],'42');self.assertEqual(r[1]['cue_identifier'],'second-cue')
        self.assertNotIn('second-cue',r[0]['text'])
    def test_vtt_metadata_is_not_speech(self):
        r,pre,_=self.parse('WEBVTT\n\nNOTE metadata only\nnot spoken','.vtt')
        self.assertEqual(r,[])
        with self.assertRaises(ValueError):video.validate_records(r)
    def test_untimed(self):
        r,_,_=self.parse('alpha\nbeta\ngamma')
        self.assertEqual(' '.join(x['text'] for x in r),'alpha beta gamma');self.assertTrue(all(x['start'] is None for x in r))
    def test_timestamp_validation(self):
        with self.assertRaises(ValueError):video.sec('00:99:10')
        with self.assertRaises(ValueError):video.sec(float('nan'))
        r,_,_=self.parse('[00:01:00] first\n[00:00:10] second')
        with self.assertRaises(ValueError):video.validate_records(r)
    def test_bounds_and_offset(self):
        r,_,_=self.parse('[00:00:10] hi')
        with self.assertRaises(ValueError):video.validate_records(r,9)
        with self.assertRaises(ValueError):video.validate_records(r,20,-11)
        video.validate_records(r,20,2)
    def test_gemini_docx_tabs(self):
        p=self.root/'notes.docx';ns='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
        paras=['Quick notes','summary','📖 Transcript','Date','00:00:20','Speaker: full words','second line']
        body=''.join('<w:p><w:r><w:t>'+s+'</w:t></w:r></w:p>' for s in paras)
        with zipfile.ZipFile(p,'w') as z:z.writestr('word/document.xml',f'<w:document xmlns:w="{ns}"><w:body>{body}</w:body></w:document>')
        r,pre,full=video.parse_transcript(p);self.assertEqual(r[0]['text'],'Speaker: full words\nsecond line');self.assertIn('summary',full);self.assertNotIn('summary',r[0]['text'])
    def test_json(self):
        r,_,_=self.parse(json.dumps({'segments':[{'start':1,'end':2,'text':'hi'}]}),'.json');self.assertEqual(r[0]['end'],2)
    def test_failed_manifest(self):
        p=self.root/'empty.md';p.write_text('');out=self.root/'run'
        result=subprocess.run([sys.executable,str(Path(video.__file__)),'ingest','--transcript',str(p),'--out',str(out)],capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0);self.assertEqual(json.loads((out/'manifest.json').read_text())['status'],'failed')
    @unittest.skipUnless(video.shutil.which('ffmpeg') and video.shutil.which('ffprobe'),'media tools absent')
    def test_real_media_boundaries(self):
        media=self.root/'source.mp4'
        video.run(['ffmpeg','-v','error','-f','lavfi','-i','testsrc=size=160x90:rate=10','-f','lavfi','-i','sine=frequency=440:sample_rate=16000','-t','12','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-y',media])
        out=self.root/'clip.mp4'
        video.clip(video.argparse.Namespace(media=str(media),start=4,end=6,out=str(out)))
        self.assertAlmostEqual(video.probe(out)['duration_seconds'],2,delta=.15)
        self.assertTrue(any(s['codec_type']=='audio' for s in video.probe(out)['streams']))
        frames=self.root/'frames';video.frames(video.argparse.Namespace(media=str(media),at=[4,6],out=str(frames)))
        f=json.loads((frames/'frames.json').read_text());self.assertEqual([x['source_seconds'] for x in f['frames']],[4,6]);self.assertEqual(len(list(frames.glob('*.jpg'))),2)
        with self.assertRaises(ValueError):video.clip(video.argparse.Namespace(media=str(media),start=4,end=6,out=str(out)))
if __name__=='__main__':unittest.main(verbosity=2)
