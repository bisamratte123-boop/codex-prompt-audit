"""Offline tests for the installed release. No account access."""
import copy,json,runpy,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
scripts=ROOT.parent/'skills'/'prompt-audit'/'scripts'
R=runpy.run_path(str(scripts/'review.py'))
B=runpy.run_path(str(scripts/'baseline.py'))
S=runpy.run_path(str(scripts/'scenarios.py'))
def doc():
    return {'asOf':'2025-01-01T01:00:00Z','kind':'fixture','records':{k:R['example'](k) for k in R['SPEC']}}
def payload():
    d=doc()
    d['kind']='live' # simulated local clock in a disposable test folder
    inv={'sources':[{'index':i,'scope':s,'counts':{'SECRET':1},'status':'inventory',
        'deep':{'fingerprint':str(i)*64,'fingerprint_files':10,'fingerprint_complete':True}}
        for i,s in enumerate(['home','personal','project','project','project','project'])]}
    return {'evidence':d,'inventory':inv}
def sample():
    return {'method':'stratified','prior':True,'strata':2,'covered':2,'reviewed':True}
def assess(d):
    return R['evaluate'](d,'deep')['groups']

# Independent negative check for a domain-specific criterion in every area.
critical=dict(personalization='instructions',memoryControls='contextModes',memoryReview='conflicts',
 work='executionBoundary',dot='routines',chatProjects='deduplicated',projectRules='meaningCompared',
 projectSources='versionChecked',gpts='ownership',chatHistory='archivePages',chatQuality='acceptance',
 localDefaults='resolved',runtime='actualEffort',localGuidance='trust',localProjects='rootsChecked',
 nestedRules='precedence',skills='dependencies',agents='capabilities',hooks='effects',mcp='permissions',
 localSchedules='states',localUsage='reconciled',cloudEnvironments='pagination',cloudRules='environmentPolicy',
 clients='enforcement',plugins='defaultPolicy',grants='scopes',schedules='zones',runs='deliveryEvidence',
 dataControls='retention',sharing='audience',plan='entitlements',meter='reset',overlap='identity',
 transfers='revision',routing='alternatives',outcomes='accepted')
class EachArea(unittest.TestCase):
    pass

def case(area,criterion):
    def run(self):
        d=doc()
        self.assertIn(area,assess(d)['verified'])
        d['records'][area]['checks'].remove(criterion)
        self.assertIn(area,assess(d)['partial'])
        d['records'][area]={'reason':'permission'}
        self.assertIn(area,assess(d)['blocked'])
        d['records'][area]={'reason':'not_yet_run'}
        self.assertIn(area,assess(d)['awaiting'])
    return run
for k,signal in critical.items():
    setattr(EachArea,'test_'+k,case(k,signal))

class Validation(unittest.TestCase):
    def test_all(self):
        self.assertEqual(set(critical),set(R['SPEC']))
        self.assertEqual(R['exercise']()['areas'],37)
    def test_quality_sample_is_independent(self):
        d=doc()
        d['records']['chatHistory']={'reason':'unavailable_history'}
        d['records']['chatQuality'].update(done=2,sample=sample())
        self.assertIn('chatQuality',assess(d)['sampled'])
        self.assertEqual(R['evaluate'](d,'deep')['areasDetail']['chatQuality']['sample'],sample())
        self.assertIn('outcomes',assess(d)['sampled'])
        d['records']['chatQuality']['sample']['prior']=False
        self.assertIn('chatQuality',assess(d)['partial'])
        self.assertIn('outcomes',assess(d)['partial'])
    def test_sampling_limits(self):
        for field,value in [('strata',3),('reviewed',False),('covered',1)]:
            d=doc()
            d['records']['projectRules'].update(done=2,sample={**sample(),field:value})
            self.assertIn('projectRules',assess(d)['partial'])
        d=doc()
        d['records']['meter'].update(done=2,sample=sample())
        with self.assertRaises(ValueError):assess(d)
    def test_no_access_and_empty(self):
        d=doc()
        d['records']['gpts']={'reason':'retired_unconfirmed'}
        self.assertIn('gpts',assess(d)['blocked'])
        d['records']['gpts']={'source':'ui','absence':'retired_confirmed','total':0}
        self.assertIn('gpts',assess(d)['not_applicable'])
        d['records']['plugins']={'source':'tool','absence':'complete_empty','total':0}
        self.assertIn('plugins',assess(d)['verified'])
        self.assertIn('grants',assess(d)['partial'])
    def test_malformed(self):
        for changes in [{'total':True},{'total':0},{'source':'provided','absence':'complete_empty'},
                        {'checks':['invalid']},{'label':'SECRET'},{'issues':-1},{'source':None}]:
            d=doc()
            d['records']['schedules'].update(**changes)
            with self.assertRaises(ValueError):assess(d)
        with self.assertRaises(ValueError):R['parse'](b'{"a":1,"a":2}')
        with self.assertRaises(ValueError):R['parse'](b'A'*270000)
    def test_absence_of_rows(self):
        d=doc()
        d['records'].clear()
        self.assertEqual(len(assess(d)['partial']),37)
        self.assertEqual(len(R['evaluate'](d,'deep')['omitted']),37)
    def test_task_grading(self):
        self.assertEqual(S['grade'](['A']*16)['accepted'],5)
        self.assertEqual(S['grade'](list('BACBACBACBBCABCA'))['accepted'],16)
        with self.assertRaises(ValueError):S['grade'](['private'])
    def test_permitted_scope(self):
        d=doc()
        with self.assertRaises(ValueError):R['evaluate'](d,'chatgpt')
        d['records']={'projectRules':d['records']['projectRules']}
        self.assertIn('projectRules',assess(d)['partial'])
    def test_change_effects(self):
        d=doc()
        f=copy.deepcopy(d)
        f['asOf']='2025-01-02T01:00:00Z'
        f['records']['localDefaults']['issues']=1
        delta=R['changes'](d,f)
        self.assertIn('localDefaults',delta['changed'])
        self.assertIn('routing',delta['affected'])
        self.assertIn('outcomes',delta['affected'])
        self.assertIn('plugins',delta['needsRefresh'])
    def test_baseline(self):
        a=payload()
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            target=Path(tmp)/'records'
            self.assertEqual(B['run']('changes',a,target)['status'],'no_baseline')
            self.assertFalse(target.exists())
            self.assertTrue(B['run']('save',a,target)['saved'])
            saved=next(target.iterdir())
            old=saved.read_bytes()
            self.assertNotIn(b'SECRET',old)
            with self.assertRaises(ValueError):B['run']('save',a,target)
            a['evidence']['asOf']='2025-01-02T01:00:00Z'
            roots=a['inventory']['sources']
            roots[2]['deep'],roots[3]['deep']=roots[3]['deep'],roots[2]['deep']
            self.assertEqual(B['run']('changes',a,target)['reviewRoots'],[])
            roots[4]['deep']['fingerprint']='b'*64
            self.assertEqual(B['run']('changes',a,target)['reviewRoots'],[4])
            roots[0]['deep']['fingerprint']='e'*64
            self.assertTrue(set([0,2,3,4,5])<=set(B['run']('changes',a,target)['reviewRoots']))
            self.assertTrue(B['run']('save',a,target)['saved'])
            self.assertEqual(saved.read_bytes(),old)
            self.assertEqual(len(list(target.iterdir())),2)
    def test_status_never_collects_or_writes(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            folder=Path(tmp)/'new'
            self.assertEqual(B['run']('status',folder=folder),{'status':'no_baseline'})
            self.assertFalse(folder.exists())
            B['run']('save',payload(),folder)
            saved=next(folder.iterdir())
            before=saved.read_bytes()
            self.assertEqual(B['run']('status',folder=folder),{'status':'available'})
            self.assertEqual([f.read_bytes() for f in folder.iterdir()],[before])
            saved.write_bytes(b'{}')
            with self.assertRaises(ValueError):B['run']('status',folder=folder)
            self.assertEqual(saved.read_bytes(),b'{}')
    def test_baseline_rejects(self):
        for mode in ['partial','future','fixture','extra']:
            a=payload()
            if mode=='partial':a['evidence']['records'].pop('meter')
            if mode=='future':a['evidence']['asOf']='2999-01-01T00:00:00Z'
            if mode=='fixture':a['evidence']['kind']='fixture'
            if mode=='extra':a['evidence']['records']['agents']['raw']='not permitted'
            with self.assertRaises(ValueError):B['make'](a)
    def test_broken_prior(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            target=Path(tmp)
            (target/'v030-20250101T000000Z.json').write_bytes(b'{}')
            with self.assertRaises(ValueError):B['run']('save',payload(),target)
            self.assertEqual(len(list(target.iterdir())),1)

if __name__=='__main__':unittest.main()
