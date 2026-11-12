"""Bind original PBO and new native ODOL to the consumed full-cap MLOD delta."""
from pathlib import Path
import gc,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
PROOF_SHA='8ab556e8c27e02027d40ae12ff37eb1b040b8c0ababf64107cbabb14cb322918'
PRODUCT_SHA='ee5a2cbd853de84f141a2e5fdd38378185d819734c107dbb7840fde6cb854829'
PACKAGE=BASE/'bed-package-20261112/output/baltic_stream_pilot.pbo'
PACKAGE_SHA='3fdd6297bd2da354d07ca088a6ffcaf9290490704f785329fd9a13a10311ab83'
BUNDLES={'compiled':{'core.py':'aacc9fdfdd7db0c4c6373e698c9dd57b12a812ec6799b54b436c5687508f385b','consume.py':'5b91450b09c5acc1b289f64dc505403d01ca09026edc2085cb41b281ec4c8c1d'},
         'package':{'core.py':'360e6b472f1d1094a747da295f6ee6d9edc96d3b5ecf6fc8bedcfac8bf25258e','consume.py':'f09d7cc4fb720423873d04fd74eb258db7866cff90623ebc5d2a98d860f42137'}}

def legacy(name):
    folder=ROOT/'compiled/source'/name
    for n,h in BUNDLES[name].items():
        if h:need(sha(folder/n)==h,'FROZEN_'+name)
    saved=sys.modules['core'];path=sys.path.copy()
    try:
        sys.path.insert(0,str(folder));c=module('core',folder/'core.py');v=module('surface_'+name+'_reader',folder/'consume.py')
    finally:sys.modules['core']=saved;sys.path[:]=path
    return c,v

def inputs():
    p=ROOT/'product-r0/candidate.json';r=ROOT/'consumed-r1.json';need(sha(p)==PRODUCT_SHA and sha(r)==PROOF_SHA,'SOURCE_GATE_PIN');product=read(p);proof=read(r)
    need(proof['status']=='FOUR_CAP_SURFACES_MLOD_VERIFIED' and proof['candidate_sha256']==PRODUCT_SHA and {m['id'] for m in product['models']}==set(CAPS),'SOURCE_GATE')
    need(sha(PACKAGE)==PACKAGE_SHA,'PRIOR_PACKAGE');need(sha(SCENE/'scene.json')==PINS[SCENE/'scene.json'],'SCENE_PIN')
    return product,read(SCENE/'scene.json')

def run(arm,dest,measure_poses=False):
    start=time.monotonic();need(arm in ('control','candidate'),'ARM');product,scene=inputs();c,checker=legacy('compiled');pc,parser=legacy('package');props,old=parser.parse(PACKAGE.read_bytes());need(props=={'prefix':'baltic_stream_pilot','product':'dayz ugc'} and len(old)==202,'PRIOR_PBO')
    odol,py3d=c.readers();poses={}
    for key in ('ids','model','matrix'):
        r=scene['inputs']['poses/'+key+'.npy'];need(sha(r['path'])==r['sha256'],'POSE_PIN');poses[key]=np.load(r['path'],mmap_mode='r',allow_pickle=False)
    original={m['instance_id']:m for m in scene['models'] if 'instance_id' in m};results=[]
    for row in product['models']:
        raw=Path(row['source'] if arm=='control' else row['path']).read_bytes();need(hashlib.sha256(raw).hexdigest()==(row['before_sha256'] if arm=='control' else row['sha256']),'MLOD_PIN')
        p=ROOT/'compiled/output'/Path(row['name']).name;data=old[p.name] if arm=='control' else p.read_bytes();indices=np.flatnonzero(poses['ids']==row['id']);need(len(indices)==1 and poses['model'][indices[0]]==original[row['id']]['index'],'POSE_IDENTITY')
        result=checker.verify_model(raw,data,row['origin'],np.asarray(poses['matrix'][indices[0]],float),odol,py3d)
        need(result['pose']['unchanged'] or measure_poses,'POSE_REQUIRES_EXPLICIT_WRP_DELTA')
        results.append({'id':row['id'],'name':row['name'],'source_sha256':hashlib.sha256(raw).hexdigest(),'compiled_sha256':hashlib.sha256(data).hexdigest(),**result});gc.collect()
    changes=[{'id':r['id'],'name':r['name'],**r['pose']} for r in results if not r['pose']['unchanged']]
    result={'status':'FOUR_CAP_COMPILED_GEOMETRY_REQUIRES_POSE_DELTA' if changes else 'FOUR_CAP_COMPILED_GEOMETRY_VERIFIED','arm':arm,'source_proof_sha256':PROOF_SHA,'product_sha256':PRODUCT_SHA,'prior_package_sha256':PACKAGE_SHA,'models':results,'pose_changes':changes,'seconds':time.monotonic()-start}
    dump(dest,result);print(json.dumps({'status':result['status'],'arm':arm,'models':len(results),'faces':sum(m['faces'] for m in results),'pose_changes':result['pose_changes'],'seconds':result['seconds']}),flush=True)
if __name__=='__main__':run(sys.argv[1],sys.argv[2],len(sys.argv)>3 and sys.argv[3]=='measure-poses')
