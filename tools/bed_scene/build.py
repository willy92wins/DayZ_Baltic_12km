from pathlib import Path
import copy,json,sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *

def update_arrays(arrays,moves):
    out={k:v.copy() for k,v in arrays.items()}
    for key in ('bed','road_bed','source_grid'):
        flat=out[key].reshape(-1,3)
        for a,b in moves.items():flat[np.all(flat==a,axis=1)]=b
    return out

def run(out):
    start=time.monotonic();out=Path(out);out.mkdir(exist_ok=False);source=Inputs();backups=[]
    for i,(p,r) in enumerate(source.backup_sources().items()):backups.append({'source':p,**copy_file(p,out/'backup'/(f'{i:02d}-'+Path(p).name))})
    backup_ok(backups,source.backup_sources());dump(out/'backups.json',backups)
    scene=copy.deepcopy(source.scene);meta=copy.deepcopy(source.meta);byid={r['instance_id']:r for r in meta}
    proto=loadz(SCENE/'prototypes.npz');boxes=np.load(SCENE/'bounds.npy',allow_pickle=False);changes=[]
    for t in source.targets:
        before=loadz(source.scene['inputs'][t['label']]['path']);after=update_arrays(before,source.moves);identity=t['candidate']['id'];mi=t['model']['index']
        q=out/'models'/Path(t['meta']['file']).name;q.parent.mkdir(exist_ok=True)
        with q.open('xb') as f:np.savez_compressed(f,**after)
        row=pin(q);scene['inputs'][t['label']]={'source':str(q),**row};byid[identity]['sha256']=row['sha256']
        scene['models'][mi]['epoch']='q11-candidate-2026-11-12'
        points=np.concatenate([after[k][np.arange(4)<after[k+'_n'][:,None]] for part in t['model']['parts'] for k in part['keys']])
        box=np.stack([np.floor(points.min(0)),np.ceil(points.max(0))]).astype('<i8')
        proto['own'][mi]=box;proto['bounds'][mi]=box;boxes[t['row']]=box
        changes.append({'id':identity,'model':mi,'row':t['row'],'input':t['label'],'before':source.scene['inputs'][t['label']],
                        'after':row,'origin':t['candidate']['origin'],'mlod_sha256':t['candidate']['sha256'],'box':box.tolist()})
    dump(out/'models.json',meta);scene['inputs'][META]={'source':str(out/'models.json'),**pin(out/'models.json')}
    with (out/'bounds.npy').open('xb') as f:np.save(f,boxes,allow_pickle=False)
    with (out/'prototypes.npz').open('xb') as f:np.savez_compressed(f,**proto)
    copy_file(SCENE/'queries.json',out/'queries.json')
    scene['outputs']={name:{k:v for k,v in pin(out/name).items() if k!='path'} for name in source.scene['outputs']}
    delta={'schema':1,'status':'CORRECTED_SOURCE_SCENE_WRITTEN','base_scene_sha256':PINS[SCENE/'scene.json'],
           'candidate_sha256':PINS[BASE/'bed-correction-20261112/product-r0/candidate.json'],'changes':changes,
           'inputs':list(source.pins.values()),'backups_sha256':sha(out/'backups.json'),
           'limits':['SOURCE overlay; not native frame, exposure, road footprint, physics or human acceptance.',
                     'Old face winding retained; MLOD parity checked as unoriented material-labelled geometry.']}
    dump(out/'delta.json',delta);scene['q11_delta']=pin(out/'delta.json');dump(out/'scene.json',scene)
    dump(out/'produced.json',{'status':'CORRECTED_SOURCE_SCENE_WRITTEN','scene_sha256':sha(out/'scene.json'),'queries_sha256':sha(out/'queries.json')})
    source.verify();print(json.dumps({'status':delta['status'],'models':len(changes),'scene_sha256':sha(out/'scene.json'),'seconds':time.monotonic()-start}),flush=True)
if __name__=='__main__':run(sys.argv[1])
