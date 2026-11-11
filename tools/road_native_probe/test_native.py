from pathlib import Path
import hashlib,importlib.util,json,os,sys,tempfile,time,unittest,copy
from unittest.mock import patch
D=Path(__file__).parent
def mod(name):
 s=importlib.util.spec_from_file_location(name,D/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
A=mod('probe_native');V=mod('observe_native');R=mod('run_native')
ob=(D/'oracle.json').read_bytes();assert hashlib.sha256(ob).hexdigest()=='0a809df80c7766f114a5c330418145fa9a831dab80ccd593486a9e5a84de236b';O=json.loads(ob)
nb=(D/'oracle-c1c1.json').read_bytes();assert hashlib.sha256(nb).hexdigest()=='2f215d50773e5b84458ffe97e80b69f326b989c825dc216f779a566fb6af42f0';N=json.loads(nb)
def rec(p):
 b=p.read_bytes();s=p.stat();return {'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'identity':[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns]}
class Tests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.r=Path(self.t.name);self.image=self.r/'image.exe';self.image.write_bytes(b'SYNTHETIC IMAGE ONLY');self.ih=rec(self.image)['sha256'];self.logs=[]
  for rel,text in [('process/control/stdout',O['positive_log']),('process/control/stderr',''),('logs/control/AddonBuilder.rpt',O['positive_log'])]:
   p=self.r/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(text.encode());self.logs.append(rec(p))
  self.w=self.r/'output/control/temp/probe.wrp';self.w.parent.mkdir(parents=True);self.w.write_bytes(bytes.fromhex(O['valid_header_hex']));self.art=rec(self.w);self.art['header_hex']=self.w.read_bytes()[:8].hex();now=time.time()
  self.receipt={'started':now-2,'finished':now+2,'rc':0,'reason':None,'identities':{'123':now-1},'observed_processes':[{'pid':123,'birth':now-1,'observed_at':now,'exe':str(self.image),'image_path_sha256':self.ih,'argv':['literal synthetic']}]}
  self.rootimage=self.r/'tools/AddonBuilder/AddonBuilder.exe';self.rootimage.parent.mkdir(parents=True);self.rootimage.write_bytes(b'ROOT SYNTHETIC');self.rh=rec(self.rootimage)['sha256']
  self.c={'root':str(self.r),'prepared_root':str(self.r),'tool_root':'SYNTHETIC_TOOLS','prefix':'literal/addon','tools':{k:{'path':str(self.image),'sha256':self.ih} for k in ['binarize','cfgConvert','fileBank','dsSignFile']},'tool_files':[{**rec(self.rootimage),'dest':'AddonBuilder.exe'}]}
  project=self.r/'work/control/root';out=self.r/'output/control';args=[str(project/'literal/addon'),str(out/'out'),'-prefix=literal\\addon','-project='+str(project),'-temp='+str(out/'temp'),'-include='+str(self.r/'fixed/include.lst'),'-exclude='+str(self.r/'fixed/exclude.lst'),'-binarizeFullLogs','-toolsDirectory=SYNTHETIC_TOOLS']+['-'+k+'='+str(self.image) for k in ['binarize','cfgConvert','fileBank','dsSignFile']]
  self.receipt.update(command=[str(self.rootimage),*args],cwd=str(self.rootimage.parent));self.receipt['identities']['122']=now-1;self.receipt['observed_processes'].append({'pid':122,'birth':now-1,'observed_at':now,'exe':str(self.rootimage),'argv':self.receipt['command'],'image_path_sha256':self.rh})
  self.receipt.update(root_pid=122,root_birth=now-1);self.receipt['observed_processes'][0].update(parent_pid=122,parent_birth=now-1)
  self.receipt.update(seconds=1,peak_rss=100,observed_disk_peak=0);self.phase={'receipt':self.receipt,'logs':self.logs,'artifacts':[self.art],'envelope_seconds':2}
 def tearDown(self):self.t.cleanup()
 def gate(self,wrps=None):return A.gate(self.receipt,self.logs,[self.w] if wrps is None else wrps,self.ih,{self.ih,self.rh})
 def test_literal_positive(self):self.assertEqual(self.gate(),O['expected_positive']);self.assertEqual(V.arm_check(self.c,self.phase)['raw_header_hex'],O['valid_header_hex'][:16])
 def test_nonzero_and_timeout(self):
  self.receipt['rc']=1;self.assertEqual(self.gate(),O['expected_nonzero']);self.receipt['reason']='TIMEOUT';self.assertEqual(self.gate(),O['expected_timeout'])
 def test_logs_fail_closed(self):
  for text in O['negative_logs']:
   p=Path(self.logs[0]['path']);p.write_text(text);self.logs[0]=rec(p)
   q=Path(self.logs[2]['path']);q.write_text('');self.logs[2]=rec(q)
   self.assertNotEqual(self.gate(),O['expected_positive'])
 def test_no_marker(self):
  for i in [0,2]:p=Path(self.logs[i]['path']);p.write_text('diagnostic');self.logs[i]=rec(p)
  self.assertEqual(self.gate(),O['expected_missing_marker'])
 def test_no_child(self):
  self.receipt['observed_processes']=self.receipt['observed_processes'][1:];self.receipt['identities'].pop('123');self.assertEqual(self.gate(),O['expected_no_child'])
  with self.assertRaisesRegex(V.Reject,O['expected_no_child']):V.arm_check(self.c,self.phase)
 def test_bad_child(self):self.receipt['observed_processes'][0]['image_path_sha256']='0'*64;self.assertEqual(self.gate(),O['expected_bad_image'])
 def test_old_log(self):
  p=Path(self.logs[2]['path']);os.utime(p,(1,1));self.logs[2]=rec(p);self.assertEqual(self.gate(),O['expected_old_log'])
 def test_source_magic_and_comutation(self):
  self.w.write_bytes(bytes.fromhex(O['source_header_hex']));self.phase['artifacts'][0]=rec(self.w);self.phase['artifacts'][0]['header_hex']=self.w.read_bytes()[:8].hex();self.assertEqual(self.gate(),O['expected_source_header'])
  with self.assertRaisesRegex(V.Reject,'WRP_MAGIC'):V.arm_check(self.c,self.phase)
 def test_multiple_unreported_wrps(self):
  other=self.w.parent/'extra.wrp';other.write_bytes(self.w.read_bytes());self.assertEqual(self.gate([self.w,other]),O['expected_multiple'])
  with self.assertRaisesRegex(V.Reject,'WRP_COUNT'):V.arm_check(self.c,self.phase)
 def test_artifact_pin(self):
  self.phase['artifacts'][0]['sha256']='0'*64
  with self.assertRaisesRegex(V.Reject,O['expected_co_mutant']):V.arm_check(self.c,self.phase)
 def test_foreign_log(self):
  p=self.r/'unrelated.rpt';p.write_text(O['positive_log']);self.phase['logs'][2]=rec(p)
  with self.assertRaisesRegex(V.Reject,'LOG_BINDING'):V.arm_check(self.c,self.phase)
 def test_changed_and_extra_tree(self):
  p=self.r/'tree/data';p.mkdir(parents=True);q=p/'x';q.write_bytes(b'literal');expected={'data/x':(7,hashlib.sha256(b'literal').hexdigest())};self.assertEqual(V.stage_check(p.parent,expected,float('inf')),1)
  q.write_bytes(b'changed')
  with self.assertRaisesRegex(V.Reject,'ARTIFACT_PIN'):V.stage_check(p.parent,expected,float('inf'))
  q.write_bytes(b'literal');(p/'extra').write_bytes(b'x')
  with self.assertRaisesRegex(V.Reject,'EXTRA'):V.stage_check(p.parent,expected,float('inf'))
 def test_logger_delta(self):
  raw=(D/'logger-fixture.xml').read_bytes();dest=[self.r/n for n in ['a.rpt','b.rpt','c.rpt']];out=A.logger_bytes(raw,dest);A.verify_logger(raw,out,dest)
  with self.assertRaisesRegex(A.Stop,O['expected_extra_logger_change']):A.verify_logger(raw,out.replace(b'DEBUG',b'ERROR'),dest)
 def test_candidate_requires_control(self):
  for status,mutate in [('PROCESS_REJECTED',False),('ARTIFACT_OBSERVED_ONLY',True)]:
   with self.subTest(status=status):
    base=self.r/str(mutate);base.mkdir();root=base/'probe';source=base/'source';h=hashlib.sha256(b'x').hexdigest()
    for arm in ['control','candidate']:q=source/arm/'root/x';q.parent.mkdir(parents=True);q.write_bytes(b'x')
    def row(p):return {k:v for k,v in rec(p).items() if k in ['path','bytes','sha256']}
    logger=D/'logger-fixture.xml';inc=base/'include';inc.write_bytes(b'x');exc=base/'exclude';exc.write_bytes(b'');pre=base/'pre';pre.write_bytes(b'pass')
    c={'root':str(root),'source_stage':str(source),'c1b_consumer':row(pre),'os_helper':rec(self.image),'profile_roots':[],'prefix':'literal','tool_root':'SYNTHETIC','claims':{},'caps':{'total_seconds':1050,'observe_seconds':120},'tool_files':[{**row(self.rootimage),'dest':'AddonBuilder.exe'},{**row(logger),'dest':'logger.xml'}],'tools':{k:row(self.image) for k in ['binarize','cfgConvert','fileBank','dsSignFile']},'include':row(inc),'exclude':row(exc),'preflight':row(pre),'preflight_original':row(pre)}
    c['prepared_root']=str(base/'prepared')
    for row0 in c['tool_files']:
     dest=Path(c['prepared_root'])/'tools/AddonBuilder'/row0['dest'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(Path(row0['path']).read_bytes())
    calls=[];checks=[]
    def proc(cmd,cwd,out,*args):
     phase='preflight' if cmd[0]==sys.executable else ('help' if '-help' in cmd else 'control' if 'control' in str(cmd) else 'candidate');calls.append(phase);return {'rc':0,'reason':None}
    def trees(c,targets,deadline):
     checks.append(str(targets));
     if mutate and len(checks)==4:raise A.Stop('SOURCE_CHANGED')
     return []
    with patch.object(A,'prepared_binding'),patch.object(A,'canonical_check'),patch.object(A,'expected',return_value={a:{'x':(1,h)} for a in ['control','candidate']}),patch.object(A,'trees',side_effect=trees),patch.object(A,'proc_run',side_effect=proc),patch.object(A,'snapshot_logs',return_value=[]),patch.object(A,'command_check'),patch.object(A,'gate',side_effect=['HELP_OBSERVED',status]):
     result=A.mainrun(c,'literal')
    self.assertEqual(calls,['preflight','help','control']);self.assertEqual(result['status'],'PROBE_STOPPED');self.assertIn('WORK_INPUT_MUTATED' if mutate else status,result['reason'])
 def test_unmapped_identity(self):
  self.receipt['identities']['999']=time.time()-1;self.assertEqual(self.gate(),'PROBE_INCONCLUSIVE_NOT_OBSERVED')
  with self.assertRaisesRegex(V.Reject,'PROBE_INCONCLUSIVE_NOT_OBSERVED'):V.arm_check(self.c,self.phase)
 def test_command_binding(self):
  self.receipt['command']=['WRONG INPUT']
  with self.assertRaisesRegex(A.Stop,'ARG_BINDING'):A.command_check(self.c,self.receipt,'control')
  with self.assertRaisesRegex(V.Reject,'ARG_BINDING'):V.arm_check(self.c,self.phase)
 def test_help_unexpected_child(self):
  self.receipt['observed_processes'][0]['image_path_sha256']='0'*64
  self.assertEqual(A.gate(self.receipt,self.logs,[],self.ih,{self.rh},True),'UNEXPECTED_CHILD')
 def test_private_marker_required(self):
  p=Path(self.logs[2]['path']);p.write_text('diagnostic');self.logs[2]=rec(p);self.assertEqual(self.gate(),'NO_MARKER')
 def test_profile_and_portable_pins(self):
  row=rec(self.rootimage);row['dest']='AddonBuilder.exe';c={**self.c,'tool_files':[row]};A.portable_check(c,self.rootimage.parent,b'','control');self.rootimage.write_bytes(b'CHANGED')
  with self.assertRaises(A.Stop):A.portable_check(c,self.rootimage.parent,b'','control')
  with self.assertRaises(V.Reject):V.portable(c,'control')
 def test_preflight_saved_pins(self):
  for name,digest in [('preflight-original.py','9f8786a5f37b6b2abbd206bce51d4cad44d58536e766b97fd93bae692804c9a7'),('preflight-local.py','812e68aa2744428b3fce1b8016b552252e13244fa37eec7084e42763ab446646')]:self.assertEqual(hashlib.sha256((D/name).read_bytes()).hexdigest(),digest)
 def test_preparation_binding_negative_and_positive(self):
  c={'prepared_root':str(self.r/'prepared'),**{k:'literal:'+k for k in ['c1b','c1b_consumer','source_stage','tools','canonical_preflight','tool_files','prefix','os_helper','preflight_original']}}
  for key,name in [('include','include.lst'),('exclude','exclude.lst'),('preflight','preflight-local.py')]:
   c[key]={'path':str(Path(c['prepared_root'])/'fixed'/name),'bytes':0,'sha256':'0'*64}
  prior={k:v for k,v in c.items() if k!='prepared_root'};prior['root']=c['prepared_root']
  prior['fixed_destinations']={'include':'fixed/include.lst','exclude':'fixed/exclude.lst','preflight':'fixed/preflight-local.py'}
  def put(key,value):
   path=self.r/(key+'.json');path.write_text(json.dumps(value));c[key]=rec(path)
  put('prepared_contract',prior);pin=c['prepared_contract']['sha256']
  verdict={'status':'VERIFIED_PREPARED_PAIR_BYTES_ONLY','contract_sha256':pin}
  receipt={k:{'rc':0,'reason':None,'owned_retired':True,'command':['python','--sha',pin]} for k in ['producer','consumer']}
  receipt['status']='PAIR_FINISHED';receipt['consumer']['command']+=['--output',str(self.r/'prepared_verdict.json')]
  put('prepared_verdict',verdict);put('prepared_receipt',receipt)
  A.prepared_binding(c);V.preparation_check(c)
  for field,bad in [('status','INCOMPLETE'),('contract_sha256','0'*64)]:
   put('prepared_verdict',{**verdict,field:bad})
   for fn,exc in [(A.prepared_binding,A.Stop),(V.preparation_check,V.Reject)]:
    with self.assertRaisesRegex(exc,'PREPARATION_BINDING'):fn(c)
  put('prepared_verdict',verdict);c['prepared_root']='wrong'
  for fn,exc in [(A.prepared_binding,A.Stop),(V.preparation_check,V.Reject)]:
   with self.assertRaisesRegex(exc,'PREPARATION_BINDING'):fn(c)
  c['prepared_root']=prior['root'];receipt['consumer']['owned_retired']=False;put('prepared_receipt',receipt)
  for fn,exc in [(A.prepared_binding,A.Stop),(V.preparation_check,V.Reject)]:
   with self.assertRaisesRegex(exc,'PREPARATION_RECEIPT'):fn(c)
 def test_driver_rejects_fake_consumer_and_accepts_bound_result(self):
  for mode in ['wrong_report','missing','not_verified','positive']:
   with self.subTest(mode=mode):
    folder=self.r/mode;folder.mkdir();contract=folder/'contract.json';root=folder/'native'
    contract.write_text(json.dumps({'root':str(root)}));pin=rec(contract)['sha256']
    script=folder/'fake.py';script.write_text('# controlled fixture only')
    cfg={'out':str(folder/'run'),'contract':str(contract),'contract_sha256':pin,
         'producer':rec(script),'consumer':rec(script)}
    cfgpath=folder/'cfg.json';cfgpath.write_text(json.dumps(cfg));counter=[]
    def fake_run(command,cwd,dest,seconds,rsscap,diskroot=None):
     counter.append(command)
     if len(counter)==1:
      root.mkdir();(root/'report.json').write_text('{"status":"synthetic"}')
     elif mode!='missing':
      value={'status':'INCOMPLETE' if mode=='not_verified' else 'VERIFIED_COMPILE_PROBE_ONLY',
             'contract_sha256':pin,'report_sha256':'0'*64 if mode=='wrong_report' else rec(root/'report.json')['sha256']}
      (Path(cfg['out'])/'consumer.json').write_text(json.dumps(value))
     return {'rc':0,'reason':None,'owned_retired':True}
    with patch.object(R.sys,'argv',['run_native.py',str(cfgpath)]),patch.object(R,'run',side_effect=fake_run):
     rc=R.main()
    result=json.loads((Path(cfg['out'])/'result.json').read_bytes())
    self.assertEqual(rc,0 if mode=='positive' else 2)
    self.assertEqual(result['status'],'VERIFIED_COMPILE_PROBE_ONLY' if mode=='positive' else 'INCONCLUSIVE_PROBE_DIAGNOSTIC')
    self.assertEqual(result['config_sha256'],rec(cfgpath)['sha256'])
 def test_report_pin_comutation(self):
  p=self.r/'report.json';raw=b'{"status":"PROBE_STOPPED"}';p.write_bytes(raw);pin=hashlib.sha256(raw).hexdigest();p.write_bytes(b'{"status":"COMPILE_PROBE_OBSERVED_ONLY"}');os.utime(p,(self.receipt['started']+1,)*2)
  with self.assertRaisesRegex(V.Reject,'PIN'):V.readjson(p,pin)
 def test_observed_grandchild(self):
  child="import subprocess,sys,time;subprocess.Popen([sys.executable,'-I','-c','import time;time.sleep(4)']);time.sleep(4)"
  r=A.proc_run([sys.executable,'-I','-c',child],self.r,self.r/'grandchild',.6,268435456);self.assertEqual(r['reason'],'TIMEOUT');self.assertGreaterEqual(len(r['identities']),2)
  for pid,birth in r['identities'].items():
   try:self.assertNotEqual(A.psutil.Process(int(pid)).create_time(),birth)
   except A.psutil.NoSuchProcess:pass
 def test_real_child_receipt_and_timeout(self):
  ok=A.proc_run([sys.executable,'-I','-c','print("literal child")'],self.r,self.r/'child',5,268435456);self.assertEqual((ok['rc'],ok['reason']),(0,None));self.assertTrue(ok['identities']);self.assertEqual(Path(ok['stdout']['path']).read_text().strip(),'literal child')
  bad=A.proc_run([sys.executable,'-I','-c','import time;time.sleep(4)'],self.r,self.r/'timeout',.25,268435456);self.assertEqual(bad['reason'],'TIMEOUT')
  for pid,birth in bad['identities'].items():
   try:p=A.psutil.Process(int(pid));self.assertNotEqual(p.create_time(),birth)
   except A.psutil.NoSuchProcess:pass
 def helper(self):
  hp=self.r/'conhost.exe';hp.write_bytes(b'HELPER ONLY');self.c['os_helper']=rec(hp);p=copy.deepcopy(self.receipt['observed_processes'][0]);p.update(exe=str(hp),argv=[str(hp),'0xffffffff'],image_path_sha256=self.c['os_helper']['sha256'],image_identity=list(self.c['os_helper']['identity']));self.receipt['observed_processes'][0]=p;return p
 def test_parent_and_optional_helper(self):
  A.native_graph(self.c,self.receipt);V.process_tree(self.c,self.receipt);p=self.helper();A.native_graph(self.c,self.receipt);V.process_tree(self.c,self.receipt)
  self.assertEqual(A.gate(self.receipt,self.logs,[self.w],self.ih,{self.rh,p['image_path_sha256']}),N['helper_is_not_binarize'])
  p['parent_birth']-=1
  for fn,exc in [(A.native_graph,A.Stop),(V.process_tree,V.Reject)]:
   with self.assertRaisesRegex(exc,N['wrong_helper_parent']):fn(self.c,self.receipt)
 def test_helper_argv_identity_and_cycle(self):
  p=self.helper();p['argv'][1]='OTHER ARGUMENT'
  for fn,exc in [(A.native_graph,A.Stop),(V.process_tree,V.Reject)]:
   with self.assertRaisesRegex(exc,N['wrong_helper_argv']):fn(self.c,self.receipt)
  p['argv'][1]='0x123';p['image_identity'][1]+=1
  for fn,exc in [(A.native_graph,A.Stop),(V.process_tree,V.Reject)]:
   with self.assertRaisesRegex(exc,'OS_HELPER_IDENTITY'):fn(self.c,self.receipt)
  p['image_identity']=list(rec(Path(p['exe']))['identity']);p['parent_pid']=p['pid'];p['parent_birth']=p['birth']
  for fn,exc in [(A.native_graph,A.Stop),(V.process_tree,V.Reject)]:
   with self.assertRaisesRegex(exc,'PROCESS_PARENT'):fn(self.c,self.receipt)
 def test_phase_missing_started_and_closed(self):
  r={'phases':{}};self.assertEqual(V.phase_state(self.c,r,'help'),N['before_help']);folder=self.r/'phases';folder.mkdir();mark={'phase':'help','state':'STARTED','time':1};A.dump(folder/'help.started.json',mark)
  with self.assertRaisesRegex(V.Reject,N['started_without_close']):V.phase_state(self.c,r,'help')
  mark.update(command=['HELP'],logger_sha256='literal');A.dump(folder/'help.started.json',mark);entry={'state':'CLOSED','start':mark,'receipt':{'command':['HELP'],'started':2},'logger_sha256':'literal'};r['phases']['help']=entry;A.dump(folder/'help.closed.json',entry)
  with patch.object(V,'phase_logger',return_value=b'literal'):
   with self.assertRaisesRegex(V.Reject,'LOGGER_DELTA'):V.phase_state(self.c,r,'help')
  mark['phase']='candidate';A.dump(folder/'help.started.json',mark)
  with self.assertRaisesRegex(V.Reject,'PHASE_BINDING'):V.phase_state(self.c,r,'help')
 def test_original_logger_before_launch(self):
  raw=(D/'logger-fixture.xml').read_bytes();folder=self.r/'tools/AddonBuilder';(folder/'logger.xml').write_bytes(raw);self.c['tool_files'].append({**rec(D/'logger-fixture.xml'),'dest':'logger.xml'});fixed=self.r/'fixed';fixed.mkdir()
  for n in ['include','exclude']:(fixed/(n+'.lst')).write_bytes(b'');self.c[n]=rec(fixed/(n+'.lst'))
  V.portable(self.c,None);(folder/'logger.xml').write_bytes(raw+b' ')
  with self.assertRaisesRegex(V.Reject,'LOGGER_DELTA'):V.portable(self.c,None)
 def canonical_fixture(self):
  p=self.r/'canonical/preflight.py';p.parent.mkdir();p.write_bytes(b'ORIGINAL');a=p.parent.lstat();rows=[]
  for q in [p,*p.parents]:
   z=q.lstat();rows.append({'path':str(q),'dev':z.st_dev,'ino':z.st_ino,'is_dir':q.is_dir()})
  return {'canonical_preflight':{'file':rec(p),'ancestors':rows,'alias':{'path':str(p.parent),'dev':a.st_dev,'ino':a.st_ino,'tag':getattr(a,'st_reparse_tag',0),'target':'SYNTHETIC_TARGET'}}}
 def test_canonical_identity_and_changed_alias(self):
  c=self.canonical_fixture()
  with patch.object(os,'readlink',return_value='SYNTHETIC_TARGET'):
   self.assertEqual(A.canonical_check(c)['sha256'],c['canonical_preflight']['file']['sha256']);V.canonical(c)
  with patch.object(os,'readlink',return_value='OTHER_TARGET'):
   for fn,exc in [(A.canonical_check,A.Stop),(V.canonical,V.Reject)]:
    with self.assertRaisesRegex(exc,N['changed_alias']):fn(c)
 def test_canonical_changed_source_and_reparse(self):
  from types import SimpleNamespace
  c=self.canonical_fixture();p=Path(c['canonical_preflight']['file']['path']);p.write_bytes(b'CHANGED!')
  with patch.object(os,'readlink',return_value='SYNTHETIC_TARGET'):
   with self.assertRaisesRegex(A.Stop,N['changed_source']):A.canonical_check(c)
   with self.assertRaisesRegex(V.Reject,'ARTIFACT_PIN'):V.canonical(c)
  old=Path.lstat
  def fake(q,*a,**k):
   z=old(q,*a,**k)
   return SimpleNamespace(st_dev=z.st_dev,st_ino=z.st_ino,st_mode=z.st_mode,st_file_attributes=1024) if q==p else z
  with patch.object(os,'readlink',return_value='SYNTHETIC_TARGET'),patch.object(Path,'lstat',fake):
   for fn,exc in [(A.canonical_check,A.Stop),(V.canonical,V.Reject)]:
    with self.assertRaisesRegex(exc,N['new_reparse']):fn(c)
 def test_journal_command_time_and_logger_comutations(self):
  folder=self.r/'phases';folder.mkdir();raw=(D/'logger-fixture.xml').read_bytes();self.c['tool_files'].append({**rec(D/'logger-fixture.xml'),'dest':'logger.xml'});lh=hashlib.sha256(V.phase_logger(self.c,'help')).hexdigest();mark={'state':'STARTED','phase':'help','command':['EXPECTED'],'time':1,'logger_sha256':lh};entry={'state':'CLOSED','start':mark,'receipt':{'command':['EXPECTED'],'started':2},'logger_sha256':lh};r={'phases':{'help':entry}}
  def save():A.dump(folder/'help.started.json',mark);A.dump(folder/'help.closed.json',entry)
  save();self.assertEqual(V.phase_state(self.c,r,'help'),'CLOSED')
  for key,value,code in [('command',['OTHER'],'PHASE_BINDING'),('time',3,'PHASE_BINDING'),('logger_sha256','0'*64,'LOGGER_DELTA')]:
   old=mark[key];mark[key]=value;save()
   with self.assertRaisesRegex(V.Reject,code):V.phase_state(self.c,r,'help')
   mark[key]=old
 def test_caps_missing_prerequisites_and_bad_pin(self):
  for key,value in [('seconds',306),('peak_rss',2147483649),('observed_disk_peak',2147483649)]:
   r=copy.deepcopy(self.receipt);r[key]=value
   with self.assertRaisesRegex(V.Reject,'RECEIPT_CAP'):V.receipt_limits(r,300,2147483648)
  with self.assertRaisesRegex(V.Reject,'PREREQUISITE_INCOMPLETE'):V.prerequisite_check(self.c,{},dict(preflight='NOT_LAUNCHED',help='NOT_LAUNCHED',control='CLOSED',candidate='CLOSED'))
  with self.assertRaisesRegex(V.Reject,'PIN_SCHEMA'):V.checkfile(self.rootimage,{'sha256':self.rh})
 def test_logger_independent_extra_change(self):
  row=rec(D/'logger-fixture.xml');self.c['tool_files'].append({**row,'dest':'logger.xml'});raw=Path(row['path']).read_bytes();paths=[self.r/'logs/help'/n for n in ['AddonBuilder.rpt','AddonBuilderProcess.rpt','AddonBuilder.User.rpt']];self.assertEqual(V.phase_logger(self.c,'help'),A.logger_bytes(raw,paths))
 def test_preflight_binding_profiles_and_prerequisites(self):
  c=copy.deepcopy(self.c);c['preflight']={'path':str(D/'preflight-local.py')};r=copy.deepcopy(self.receipt);r['command']=[sys.executable,'-I','-B','-X','utf8',c['preflight']['path']];r['cwd']=c['root'];root=r['observed_processes'][1];pin=rec(Path(sys.executable));root.update(exe=sys.executable,argv=r['command'],image_path_sha256=pin['sha256'],image_identity=pin['identity']);r['observed_processes'][0]['image_identity']=rec(self.image)['identity'];V.preflight_check(c,r)
  report={'phases':{'preflight':r},'seconds':10,'input_validation_seconds':5,'profile_before':[],'profile_after':[]};states={x:'CLOSED' for x in ['preflight','help','control','candidate']};V.prerequisite_check(c,report,states)
  report['profile_after']=[{'path':'changed','bytes':0,'sha256':'0'*64}]
  with self.assertRaisesRegex(V.Reject,'PROFILE_CHANGED'):V.prerequisite_check(c,report,states)
  r['command'][0]='OTHER'
  with self.assertRaisesRegex(V.Reject,'ARG_BINDING'):V.preflight_check(c,r)
if __name__=='__main__':unittest.main()
