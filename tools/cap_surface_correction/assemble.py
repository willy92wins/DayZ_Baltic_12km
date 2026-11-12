"""Integrate four models and two compensating positions in isolated packages."""
from pathlib import Path
import copy,gc,struct,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
from compiled_check import inputs,legacy,PACKAGE,PACKAGE_SHA
from world import *
COMPILED_SHA='435981fa278b0ba0f74b633bba5ba473b896511f2f557916dbf084d061c5f93b'
META='legacy/pilot-visible-surface-extraction-20261028/models.json'
PACK=ROOT/'package'

def current():
    product,scene=inputs();proof=ROOT/'compiled/consumed-r1.json';need(sha(proof)==COMPILED_SHA,'COMPILED_PROOF');compiled=read(proof)
    need(compiled['status']=='FOUR_CAP_COMPILED_GEOMETRY_REQUIRES_POSE_DELTA' and len(compiled['models'])==4 and {r['id'] for r in compiled['pose_changes']}=={19394363,19394388},'COMPILED_DOMAIN')
    for row in compiled['models']:need(sha(ROOT/'compiled/output'/Path(row['name']).name)==row['compiled_sha256'],'ODOL_CHANGED')
    need(sha(WORLD)==WORLD_SHA and WORLD.stat().st_size==223102089 and sha(WORLD_PBO)==WORLD_PBO_SHA and WORLD_PBO.stat().st_size==775454487,'WORLD_SOURCE')
    return product,scene,compiled
def poses(scene):
    a={}
    for key in ('ids','model','matrix'):
        r=scene['inputs']['poses/'+key+'.npy'];need(sha(r['path'])==r['sha256'],'POSE_INPUT');a[key]=np.load(r['path'],mmap_mode='r',allow_pickle=False)
    return a
def bounds(data,model):
    pts=np.concatenate([data[k][np.arange(4)<data[k+'_n'][:,None]] for part in model['parts'] for k in part['keys']]);need(np.isfinite(pts).all(),'BOUNDS_FINITE');return np.stack([np.floor(pts.min(0)),np.ceil(pts.max(0))]).astype('<i8')
def prepare():
    start=time.monotonic();product,scene,compiled=current();backup=PACK/'backup';backup.mkdir(exist_ok=False)
    copied=[]
    for p in (WORLD_PBO,PACKAGE,ROOT/'compiled/consumed-r1.json',SCENE/'scene.json'):
        copied.append({'source':str(p),**copy_file(p,backup/p.name)})
    dump(PACK/'backups.json',copied)
    origin=Path(__file__).with_name('pbo_origin.py');need(sha(origin)=='717b81469e0a799690d1586cd7a4492f079c3b2db626eec7e2815cd15896e062','PBO_READER');reader=module('cap_pbo_origin',origin)
    raw,props,entries=reader.read_pbo(PACKAGE);pc,consumer=legacy('package');need(consumer.parse(raw)==(props,entries),'PBO_READERS_AGREE');need(len(entries)==202,'STREAM_ENTRIES');stage=PACK/'stage/baltic_stream_pilot';stage.mkdir(parents=True)
    replacements={Path(r['name']).name:ROOT/'compiled/output'/Path(r['name']).name for r in product['models']}
    for name,old in entries.items():
        q=stage/name;q.parent.mkdir(parents=True,exist_ok=True);data=replacements[name].read_bytes() if name in replacements else old
        with q.open('xb') as f:f.write(data)
    del entries,raw;gc.collect()
    arrays=poses(scene);byid={r['instance_id']:r for r in scene['models'] if 'instance_id' in r};patches=pose_patches(WORLD,compiled['pose_changes'],arrays['ids'],arrays['model'],arrays['matrix'],byid)
    out=PACK/'world';out.mkdir();write_delta(WORLD,out/'baltic_trial.wrp',patches);verify_delta(WORLD,out/'baltic_trial.wrp',patches)
    props,entries=pbo_header(WORLD_PBO);wrp=entries['baltic_trial.wrp'];need(len(entries)==6827 and wrp=={'offset':392134,'bytes':223102089} and segment_hash(WORLD_PBO,wrp['offset'],wrp['bytes']).hex()==WORLD_SHA,'WORLD_PBO_BINDING')
    world_patches=[{**r,'offset':r['offset']+wrp['offset']} for r in patches];package=out/'narva_trial.pbo';write_delta(WORLD_PBO,package,world_patches)
    footer=segment_hash(package,0,package.stat().st_size-21,'sha1')
    with package.open('r+b') as f:f.seek(-20,2);f.write(footer)
    with WORLD_PBO.open('rb') as f:f.seek(-20,2);old_footer=f.read(20)
    world_patches.append({'offset':package.stat().st_size-20,'before':old_footer.hex(),'after':footer.hex()});verify_delta(WORLD_PBO,package,world_patches)
    scene_out=PACK/'scene';scene_out.mkdir();new=copy.deepcopy(scene);matrix=np.array(arrays['matrix'])
    for r,change in zip(patches,compiled['pose_changes']):need(r['id']==change['id'],'PATCH_ORDER');matrix[r['row'],9:]=change['after']
    with (scene_out/'matrix.npy').open('xb') as f:np.save(f,matrix,allow_pickle=False)
    new['inputs']['poses/matrix.npy']={'source':str(scene_out/'matrix.npy'),**pin(scene_out/'matrix.npy')};del matrix
    metadata=read(scene['inputs'][META]['path']);meta={r['instance_id']:r for r in metadata};boxes=np.load(SCENE/'bounds.npy',allow_pickle=False);proto=loadz(SCENE/'prototypes.npz')
    for row in product['models']:
        model=byid[row['id']];labels={p['input'] for p in model['parts']};need(len(labels)==1,'LABEL');label=labels.pop();p=Path(row['npz']['path']);need(pin(p)==row['npz'],'NPZ_PIN');new['inputs'][label]={'source':str(p),**pin(p)};meta[row['id']]['sha256']=row['npz']['sha256']
        new['models'][model['index']]['epoch']='q11-full-caps-2026-11-12';box=bounds(loadz(p),model);index=np.flatnonzero(arrays['ids']==row['id']);need(len(index)==1,'SCENE_ROW');boxes[index[0]]=box;proto['own'][model['index']]=box;proto['bounds'][model['index']]=box
    dump(scene_out/'models.json',metadata);new['inputs'][META]={'source':str(scene_out/'models.json'),**pin(scene_out/'models.json')}
    with (scene_out/'bounds.npy').open('xb') as f:np.save(f,boxes,allow_pickle=False)
    with (scene_out/'prototypes.npz').open('xb') as f:np.savez_compressed(f,**proto)
    new['outputs']={n:{k:v for k,v in pin(scene_out/n).items() if k!='path'} for n in scene['outputs']};copy_file(SCENE/'queries.json',scene_out/'queries.json')
    delta={'source_candidate_sha256':sha(ROOT/'product-r0/candidate.json'),'source_proof_sha256':sha(ROOT/'consumed-r1.json'),'compiled_proof_sha256':COMPILED_SHA,'world':pin(out/'baltic_trial.wrp'),'world_pbo':pin(package),'pose_changes':compiled['pose_changes'],'wrp_patches':patches,'pbo_patches':world_patches,'model_ids':sorted(CAPS)}
    dump(PACK/'delta.json',delta);new['q11_cap_correction']=pin(PACK/'delta.json');dump(scene_out/'scene.json',new);(PACK/'output').mkdir();print(json.dumps({'status':'FOUR_CAP_INTEGRATION_PREPARED','models':4,'wrp_float_changes':2,'seconds':time.monotonic()-start}),flush=True)

def consume(dest):
    start=time.monotonic();product,old,compiled=current();delta=read(PACK/'delta.json');arrays=poses(old);byid={r['instance_id']:r for r in old['models'] if 'instance_id' in r};patches=pose_patches(WORLD,compiled['pose_changes'],arrays['ids'],arrays['model'],arrays['matrix'],byid)
    need(delta['wrp_patches']==patches and delta['pose_changes']==compiled['pose_changes'] and delta['model_ids']==sorted(CAPS),'DELTA_IDENTITY')
    new_world=PACK/'world/baltic_trial.wrp';new_pbo=PACK/'world/narva_trial.pbo';need(delta['world']==pin(new_world) and delta['world_pbo']==pin(new_pbo),'WORLD_OUTPUT_PIN');verify_delta(WORLD,new_world,patches)
    props,entries=pbo_header(new_pbo);props0,entries0=pbo_header(WORLD_PBO);need(props==props0 and entries==entries0,'WORLD_PBO_STRUCTURE');wrp=entries['baltic_trial.wrp'];need(segment_hash(new_pbo,wrp['offset'],wrp['bytes']).hex()==sha(new_world),'WORLD_PBO_CONTENT')
    with WORLD_PBO.open('rb') as f:f.seek(-20,2);footer0=f.read(20)
    footer=segment_hash(new_pbo,0,new_pbo.stat().st_size-21,'sha1');expected=[{**r,'offset':r['offset']+wrp['offset']} for r in patches]+[{'offset':new_pbo.stat().st_size-20,'before':footer0.hex(),'after':footer.hex()}];need(delta['pbo_patches']==expected,'PBO_DELTA_DOMAIN');verify_delta(WORLD_PBO,new_pbo,expected)
    pc,checker=legacy('package');stream=PACK/'output/baltic_stream_pilot.pbo';replacements={Path(r['name']).name:(ROOT/'compiled/output'/Path(r['name']).name).read_bytes() for r in product['models']};comparison=checker.compare(PACKAGE.read_bytes(),stream.read_bytes(),replacements);need(comparison['entries']==202 and comparison['unchanged']==198 and len(comparison['changed'])==4,'STREAM_COMPLEMENT')
    for name,r in comparison['payloads'].items():need(pin(PACK/'stage/baltic_stream_pilot'/name)['sha256']==r['sha256'],'STAGED_ENTRY')
    need({p.relative_to(PACK/'stage/baltic_stream_pilot').as_posix() for p in (PACK/'stage/baltic_stream_pilot').rglob('*') if p.is_file()}==set(comparison['payloads']),'STAGE_DOMAIN')
    scene_path=PACK/'scene/scene.json';new=read(scene_path);changed_labels={p['input'] for i in CAPS for p in byid[i]['parts']};allowed=changed_labels|{META,'poses/matrix.npy'};need(set(new['inputs'])==set(old['inputs']),'SCENE_INPUT_DOMAIN')
    for key,r in old['inputs'].items():
        if key not in allowed:need(new['inputs'][key]==r,'SCENE_COMPLEMENT')
    for row in product['models']:
        model=byid[row['id']];label=model['parts'][0]['input'];need(new['inputs'][label]=={'source':row['npz']['path'],**row['npz']},'SCENE_GEOMETRY_BINDING')
    need({k:v for k,v in new.items() if k not in ('inputs','models','outputs','q11_cap_correction')}=={k:v for k,v in old.items() if k not in ('inputs','models','outputs','q11_cap_correction')},'SCENE_HEADER')
    wanted=copy.deepcopy(old['models'])
    for i in CAPS:wanted[byid[i]['index']]['epoch']='q11-full-caps-2026-11-12'
    need(new['models']==wanted,'MODEL_METADATA_COMPLEMENT');need(new['q11_cap_correction']==pin(PACK/'delta.json'),'DELTA_PIN')
    for key in (META,'poses/matrix.npy'):
        r=new['inputs'][key];need(r=={'source':r['path'],**pin(Path(r['path']))},'NEW_INPUT_PIN')
    meta0=read(old['inputs'][META]['path']);meta1=read(new['inputs'][META]['path']);need(len(meta0)==len(meta1),'META_LENGTH');npz_byid={r['id']:r['npz'] for r in product['models']}
    for a,b in zip(meta0,meta1):need(b==({**a,'sha256':npz_byid[a['instance_id']]['sha256']} if a['instance_id'] in CAPS else a),'META_COMPLEMENT')
    matrix=np.load(new['inputs']['poses/matrix.npy']['path'],mmap_mode='r',allow_pickle=False);need(matrix.shape==arrays['matrix'].shape and matrix.dtype==arrays['matrix'].dtype,'MATRIX_SCHEMA');diff=np.argwhere(matrix!=arrays['matrix']);need(diff.tolist()==sorted([[p['row'],10] for p in patches]),'MATRIX_DELTA')
    with new_world.open('rb') as f:
        for row in compiled['models']:
            index=int(np.flatnonzero(arrays['ids']==row['id'])[0]);f.seek(START+index*STRIDE);record=struct.unpack('<II12fII',f.read(64));need(record[0]==row['id'] and list(record[2:14])==matrix[index].tolist() and list(record[11:14])==row['position'],'COMPILED_WRP_PLACEMENT')
    a=np.load(SCENE/'bounds.npy',allow_pickle=False);b=np.load(PACK/'scene/bounds.npy',allow_pickle=False);p0=loadz(SCENE/'prototypes.npz');p1=loadz(PACK/'scene/prototypes.npz');need(a.shape==b.shape and a.dtype==b.dtype and set(p0)==set(p1),'BOUND_SCHEMA')
    for row in product['models']:
        m=byid[row['id']];box=bounds(loadz(row['npz']['path']),m);index=int(np.flatnonzero(arrays['ids']==row['id'])[0]);need(np.array_equal(b[index],box),'BOUND_VALUE');a[index]=box;p0['own'][m['index']]=box;p0['bounds'][m['index']]=box
    need(np.array_equal(a,b),'BOUND_COMPLEMENT')
    for k in p0:need(p0[k].dtype==p1[k].dtype and p0[k].shape==p1[k].shape and p0[k].tobytes()==p1[k].tobytes(),'PROTOTYPE_COMPLEMENT')
    for name,r in new['outputs'].items():need({k:v for k,v in pin(PACK/'scene'/name).items() if k!='path'}==r,'SCENE_OUTPUT_PIN')
    need((SCENE/'queries.json').read_bytes()==(PACK/'scene/queries.json').read_bytes(),'QUERY_COMPLEMENT')
    backed=read(PACK/'backups.json');need({r['source'] for r in backed}=={str(p) for p in (WORLD_PBO,PACKAGE,ROOT/'compiled/consumed-r1.json',SCENE/'scene.json')},'BACKUP_DOMAIN')
    for r in backed:need(sha(r['source'])==sha(r['path'])==r['sha256'],'BACKUP_RECHECK')
    result={'status':'FOUR_CAP_PACKAGES_AND_SCENE_VERIFIED','surface_proof_sha256':sha(ROOT/'consumed-r1.json'),'compiled_proof_sha256':COMPILED_SHA,'stream_pbo':pin(stream),'world_pbo':pin(new_pbo),'world':pin(new_world),'scene':pin(scene_path),'pose_changes':compiled['pose_changes'],'world_complement':'exact except two float32 positions','stream_changed':comparison['changed'],'stream_unchanged':198,'world_entries':6827,'protected_world_entries':6826,'seconds':time.monotonic()-start,'native_runtime_acceptance':False}
    dump(dest,result);print(json.dumps(result),flush=True)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else consume(Path(sys.argv[2]))
