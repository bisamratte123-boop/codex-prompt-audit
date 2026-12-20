"""Offline checks for the new local mode and the broad opt-in."""
from pathlib import Path
import json, subprocess, runpy, sys, unittest
root=Path(__file__).resolve().parents[1]
skill=root/'skills/prompt-audit'
scripts=skill/'scripts'
ev=runpy.run_path(str(scripts/'review.py'))
class Scope(unittest.TestCase):
    def plan(self,mode):
        return json.loads(subprocess.check_output([sys.executable,'-I','-B',str(scripts/'review.py'),'plan',mode]))
    def test_isolation(self):
        self.assertEqual(set(self.plan('efficiency')),{'localGuidance','nestedRules','skills','agents'})
        self.assertEqual(set(self.plan('workload')),{'chatHistory','chatQuality','localUsage','runtime','schedules',
                         'runs','plan','meter','overlap','routing','outcomes'})
    def test_scopes_cannot_borrow_evidence(self):
        f={'asOf':'2026-01-01T00:00:00Z','kind':'fixture','records':{}}
        self.assertEqual(len(ev['evaluate'](f,'efficiency')['groups']['partial']),4)
        for mode,wrong in [('efficiency','localUsage'),('workload','localGuidance')]:
            f['records']={wrong:ev['example'](wrong)}
            with self.assertRaises(ValueError):ev['evaluate'](f,mode)
    def test_local_evidence_is_enough(self):
        doc={'asOf':'2026-01-01T00:00:00Z','kind':'fixture','records':{
             k:ev['example'](k) for k in self.plan('efficiency')}}
        out=ev['evaluate'](doc,'efficiency')
        self.assertEqual(len(out['groups']['verified']),4)
        self.assertEqual(json.loads((root/'plugin.json').read_text())['version'],out['version'])
    def test_bounded_guide(self):
        self.assertLess(len((skill/'SKILL.md').read_bytes()),4096)
        self.assertLess(len((skill/'references/efficiency.md').read_bytes()),6144)
if __name__=='__main__':unittest.main()
