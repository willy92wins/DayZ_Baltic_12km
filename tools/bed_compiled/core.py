from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys

BASE=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111')
ROOT=BASE/'bed-compiled-20261112';SOURCE=BASE/'world-inheritance-candidate/work/candidate/root'
RESOURCES=BASE/'world-inheritance-candidate/input-manifest.json'
RESOURCE_SHA='a5a6989225b8e08ed224b2ece14d7d5484a816e7056651b5e724e712f13d8123'
CANDIDATE=BASE/'bed-correction-20261112/product-r0/candidate.json';CANDIDATE_SHA='72b0e6429d9f4a6349e5df394131ad5febafb84afd186a132d8e814466d354d9'
PROOF=CANDIDATE.parent/'consumed-r1.json';PROOF_SHA='a60e0e8cf6a3d48d8e86a3ec60987a34de3bc1312e1d6dadf8ab3ccdc8625215'
ASSEMBLY=BASE/'bed-assemblies-20261112'
READER=Path('C:/temp/moto_lanes/review_g3/tools')
PY3D=Path('X:/BALTIC_WORKSPACE/DayZ-Modding-Knowledge-Pack/tools/py3d/py3d/__init__.py')
READER_PINS={READER/'odol_reader.py':'fa0d74b6fa8e9000041a2e0f2799b0b6971da8967ac5ae68b7776cde25a78f57',
 READER/'bis_reader.py':'c9e5194aaf03e3c1a54578fa52950a1e0236c52ecb6b2597756b6a9ee618b70b',
 READER/'math_types.py':'b6ac444ca190a5cb8a7e5c0f423fafeceb31ddc8a805f2374b466ae5da6fdd10',
 READER/'lzo_decompress.py':'5ecb852cca9f38258121e2b5246ff8ba438d672b04390442e2e536bc080b8658',
 READER/'lzss_decompress.py':'be3fdf6d38794494cc657639215823fb64035e8d0b26701a6fa0122b0f613898',
 PY3D:'47bf1432cc2b07712218fe8342cb3afd66718dd863f27438e67153691a3c089e'}
BINARIZE=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin/Binarize/binarize.exe')
BINARIZE_SHA='d67c3246855c6ec321d8717f018c21693a32a6e8b4dd68af9babc5cc7603afd3'
CONHOST=Path('C:/Windows/System32/conhost.exe');CONHOST_SHA='2266b396ef92534a2a2844438df043d4069a2ec47d4e464f55e8c1cd47124a98'
RULES=BINARIZE.parent.parent/'BinMake/binMakeRules.txt';RULES_SHA='916287c23744823e02cf194a861014b3af42a128eced44c0added9d65e52add6'
BED_RESOURCES=Path(__file__).with_name('bed-resources.json')
BED_RESOURCE_SHA='c40d3c30201d9c0c3d0ac4fefd35c20db8b11e8ccacf7dbbfe2747248d69d45d'
CHAIN_SHA='305ab20bb9bfce3f3243e30b985d447ec5979e57b88fe2f5447cd8c1e9da5604'
PINS_SHA='cddaaac56ad1b3d03133d22d5605d6380a9f82f092e7118d59479ca41bbd3349'
RECOVERED_ODOL='78c4d5b9e802840fa48cba14a289ab732da3fe974d80f96c5e49683421215b5d'
RECOVERED_TRACE='c339e5b415ea426e4a3741ebf3d076833dcde426959aabd05e68c55670f486ad'

def need(ok,why):
    if not ok:raise ValueError(why)
def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(path):return {'path':str(path),'bytes':Path(path).stat().st_size,'sha256':sha(path)}
def dump(path,value):
    with Path(path).open('x',encoding='utf-8') as f:json.dump(value,f,indent=2,allow_nan=False)
def read(path,h):need(sha(path)==h,'PIN:'+str(path));return json.loads(Path(path).read_bytes())
def safe(path):
    info=Path(path).lstat();need(not getattr(info,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT,'REPARSE:'+str(path))
def canonical(value):return value.replace('\\','/').lower()

def directory_command(project,root,source):
    return [str(BINARIZE),'-targetBonesInterval=56','-maxProcesses=1','-always','-silent',
            '-addon='+str(project),'-textures='+str(root/'resources'/source.stem),
            '-binpath='+str(BINARIZE.parent),str(source.parent),str(root/'output'),source.name]

def raw_command(command):
    # Binarize parses option="value", not the Windows quoting of "option=value".
    need(all('"' not in x for x in command),'QUOTE_IN_ARGUMENT')
    return ' '.join(['"'+command[0]+'"',*command[1:5],
                    *(x.split('=',1)[0]+'="'+x.split('=',1)[1]+'"' for x in command[5:8]),
                    *('"'+x+'"' for x in command[8:])])

def chain_module():
    path=ROOT/'run-r1/source/native_chain.py';need(sha(path)==CHAIN_SHA,'CHAIN_PIN')
    spec=importlib.util.spec_from_file_location('bed_native_chain',path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value

def native_resources(project,root,source,runtime=None):
    manifest=json.loads((root/'input-manifest.json').read_bytes())
    return chain_module().resource_routes(project,(runtime or root)/'resources'/source.stem,manifest)

def check_trace(done,command,project,routes,recovered=False):
    need(done['command']==command and done['raw_command']==raw_command(command) and done['cwd']==str(project),'TRACE_COMMAND')
    need(done['all_exited'],'TRACE_RETIREMENT')
    if recovered:
        need(done['rc']==15 and done['reason']=='OBSERVATION_ERROR:ValueError:NATIVE_CWD'
             and len(done['processes'])==2 and command[-1]=='cs_65p0_0_0000.p3d','RECOVERY_NOT_ALLOWED')
    else:need(done['rc']==0 and not done['reason'],'TRACE_COMPLETION')
    chain=chain_module();tools=read(ROOT/'run-r1/source/native-pins.json',PINS_SHA)
    validate=chain.validator(tools,command,routes);prior=[]
    # Replay CREATE-order validation without pretending prior final EXIT was live then.
    for row in done['processes']:
        event=dict(row);validate(event,prior);event['exit_code']=None;prior.append(event)
        expected_cwd=project if not row['parent_key'] else BINARIZE.parent.parent/'BinMake'
        need(canonical(row['cwd'])==canonical(str(expected_cwd)),'TRACE_CWD')
    need(done['events'].get('3')==done['events'].get('5')==len(prior) and all(r['exit_code']==(15 if recovered else 0) for r in done['processes']),'TRACE_EVENTS')
    if recovered:need([p['role'] for p in prior]==['binarize','binmake'] and prior[1].get('resource_rule')=='copy','RECOVERY_CHAIN')
    elif any(r.get('role')=='binmake' for r in done['processes']):chain.consume_trace(done,routes)
    else:need(len(prior)==1 and prior[0]['role']=='binarize','TRACE_UNDECLARED')
    return len(prior)
def inputs():
    product=read(CANDIDATE,CANDIDATE_SHA);proof=read(PROOF,PROOF_SHA)
    need(proof['status']=='BED_BOUNDARY_CORRECTION_MLOD_VERIFIED' and proof['candidate_sha256']==CANDIDATE_SHA,'SOURCE_GATE')
    need(len(product['models'])==8 and len({r['id'] for r in product['models']})==8,'MODEL_CENSUS')
    for row in product['models']:
        need(sha(row['source'])==row['before_sha256'] and sha(row['path'])==row['sha256'],'MLOD_SOURCE')
    for path,h in READER_PINS.items():need(sha(path)==h,'READER_PIN:'+str(path))
    for path,h in ((BINARIZE,BINARIZE_SHA),(CONHOST,CONHOST_SHA),(RULES,RULES_SHA)):need(sha(path)==h,'TOOL_PIN')
    return product
def readers():
    # Frozen local copies, no module installation or modifications to upstream.
    root=ROOT/'reader';saved=sys.path.copy()
    try:
        sys.path.insert(0,str(root))
        for path,h in READER_PINS.items():need(sha(root/('py3d_frozen.py' if path==PY3D else path.name))==h,'FROZEN_READER')
        import odol_reader,py3d_frozen
        return odol_reader,py3d_frozen
    finally:sys.path[:]=saved
