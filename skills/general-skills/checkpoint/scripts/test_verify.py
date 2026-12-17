import importlib.util
import hashlib
import tempfile
import unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('checkpoint_verify',Path(__file__).with_name('verify.py'))
v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)

class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name)/'evidence.md';self.p.write_text('original history\n')
        self.before=v.snapshot([{'path':str(self.p),'mode':'append'}])
        self.receipt={'artifacts':[{'path':str(self.p),'sha256':hashlib.sha256(self.p.read_bytes()).hexdigest()}], 'stages':{k:{'status':'pass','summary':'Reviewed fixture evidence','evidence':[str(self.p)]} for k in v.REQUIRED},'required_paths':[str(self.p)],'semantic_review':{k:'Fixture evidence checked' for k in ['objective','constraints','decisions','completed','blockers','next_action']}}
        self.receipt['stages']['git']={'status':'not_applicable','reason':'Fixture has no repository','evidence':[str(self.p)]}
    def check(self): return v.verify(self.receipt,self.before)
    def refresh(self): self.receipt['artifacts'][0]['sha256']=hashlib.sha256(self.p.read_bytes()).hexdigest()
    def test_append_pass_and_rewrite_fails_even_with_new_hash(self):
        self.p.write_text('original history\nnew entry\n');self.refresh();self.assertTrue(self.check()['passed'])
        self.p.write_text('rewritten history\n');self.refresh();self.assertFalse(self.check()['passed'])
    def test_immutable_edit_fails(self):
        self.before[0]['mode']='immutable';self.p.write_text('changed');self.refresh();self.assertFalse(self.check()['passed'])
    def test_missing_required_stage_and_unsupported_skip_fail(self):
        del self.receipt['stages']['vault'];self.assertFalse(self.check()['passed'])
        self.receipt['stages']['vault']={'status':'not_applicable','reason':'missing','evidence':[str(self.p)]};self.assertFalse(self.check()['passed'])
    def test_failed_push_prevents_complete(self):
        self.receipt['stages']['git']['status']='failed';self.assertFalse(self.check()['passed'])
    def test_stale_hash_and_missing_reference_fail(self):
        self.p.write_text('original history\nextra');self.assertFalse(self.check()['passed'])
        self.refresh();self.receipt['required_paths'].append(str(self.p.parent/'absent'));self.assertFalse(self.check()['passed'])
    def test_unchanged_requires_matching_snapshot(self):
        self.receipt['stages']['local']['status']='unchanged';self.assertTrue(self.check()['passed'])
        self.p.write_text('original history\nextra');self.refresh();self.assertFalse(self.check()['passed'])
    def test_git_pass_without_verified_remote_receipt_fails(self):
        self.receipt['stages']['git']={'status':'pass','summary':'Claimed push','evidence':[str(self.p)]}
        self.assertFalse(self.check()['passed'])
    def test_bad_frontmatter_and_hot_word_limit_fail(self):
        self.receipt['artifacts'][0]['frontmatter']=True;self.assertFalse(self.check()['passed'])
        self.receipt['artifacts'][0]['frontmatter']=False;self.receipt['artifacts'][0]['word_limit']=1;self.assertFalse(self.check()['passed'])

if __name__=='__main__':unittest.main()
