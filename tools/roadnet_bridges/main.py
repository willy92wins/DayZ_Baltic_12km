from pathlib import Path
import collections,hashlib,json,struct,sys,time,zipfile
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import format as fmt
need=fmt.need
ROOT=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111')
WORLD=ROOT/'scene-poses-20261112/product/backup/world.wrp'
SCENE=ROOT/'scene-composition-20261112/product-r1/scene.json'
WORLD_SHA='0da63d3f258923e784a62bcb59bb1d7f2ab99866816f530bfe73cd4211b23254'
SCENE_SHA='12dc20c21e82c3928396f91ad77e8b9e685f395161c37f0879744f1eb4ae8566'
PREFIX_SHA='61f2e60ee99ee5bbb1cc37267939b76102f69b8ce21a86d0bad64243962f6423'
START=15353563;END=16829521

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def dump(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)

def mesh(path):
    with zipfile.ZipFile(path) as z:need(sum(v.file_size for v in z.infolist())<=4*1024**2,'NPZ_CAP')
    with np.load(path,allow_pickle=False) as z:a={k:z[k] for k in ('vertices','faces','n','sections')}
    v=a['vertices'];f=a['faces'];n=a['n'];mask=np.arange(4)<n[:,None]
    need(v.ndim==2 and v.shape[1]==3 and np.isfinite(v).all() and f.shape==(len(n),4) and np.isin(n,[3,4]).all(),'MESH_SCHEMA')
    need(np.all(f[~mask]==-1) and np.all(f[mask]>=0) and np.all(f[mask]<len(v)),'FACE_INDICES')
    need(a['sections'].shape==(len(n),),'SECTIONS');return a

def inputs():
    pins={}
    def pin(p,h):
        p=Path(p);st=p.stat();need(st.st_size<=256*1024**2 and sha(p)==h,'INPUT_PIN')
        pins[str(p)]={'bytes':st.st_size,'sha256':h};return p
    pin(WORLD,WORLD_SHA);pin(SCENE,SCENE_SHA)
    for name,h in fmt.PINS.items():pin(fmt.DEP/name,h)
    scene=json.loads(SCENE.read_bytes());poses={}
    for key in ('ids','model','matrix'):
        item=scene['inputs']['poses/'+key+'.npy'];p=pin(item['path'],item['sha256'])
        poses[key]=np.load(p,mmap_mode='r',allow_pickle=False)
    need(poses['ids'].shape==(2578398,) and poses['matrix'].shape==(2578398,12),'POSE_SCOPE')
    local={}
    for model in scene['models']:
        if model['group']!='bridge':continue
        need(model['frame']=='LOCAL_FOUR_HYPOTHESES','FRAME')
        parts=[p for p in model['parts'] if p['kind']=='Roadway'];need(len(parts)==1,'ROADWAY_COUNT')
        item=scene['inputs'][parts[0]['input']];p=pin(item['path'],item['sha256']);a=mesh(p)
        need(len(a['n'])==parts[0]['faces'],'FACE_COUNT');local[model['index']]={'model':model,'path':str(p),'arrays':a}
    need(len(local)==4 and sum(v['model']['instances'] for v in local.values())==28,'BRIDGE_CENSUS')
    with WORLD.open('rb') as f:header=f.read(37);f.seek(START);raw=f.read(END-START)
    need(hashlib.sha256(raw).hexdigest()==PREFIX_SHA,'PREFIX_PIN')
    r=fmt.load_reader().Reader(header,time.monotonic()+10)
    need(bytes(r.blob(len(fmt.load_reader().PREFIX)))==fmt.load_reader().PREFIX,'HEADER')
    dims=fmt.load_reader().dimensions(r);need(dims==(256,256,2048,2048,48.0),'DIMS')
    need(r.pos==len(header),'HEADER_END')
    need(len(pins)<=24,'INPUT_COUNT');return pins,scene,poses,local,header,raw,dims

def verify_pins(pins):
    for p,h in pins.items():need(Path(p).stat().st_size==h['bytes'] and sha(p)==h['sha256'],'INPUT_CHANGED')

def verify_mesh(got,source,center,matrix):
    for key in ('faces','n','sections'):need(np.array_equal(got[key],source[key]),'MESH_CHANGED:'+key)
    fmt.verify_points(got['vertices'],source['vertices'],center,matrix)

def unique_pose_keys(poses,rows):
    keys={(int(poses['model'][r]),poses['matrix'][r].astype('<f4').tobytes()) for r in rows}
    need(len(keys)==len(rows),'POSE_AMBIGUOUS')

def build(out):
    started=time.monotonic();out.mkdir(parents=True,exist_ok=False)
    pins,scene,poses,local,header,raw,dims=inputs();backup=out/'backup';backup.mkdir()
    for name,data in [('prefix.bin',raw),('header.bin',header)]:
        with (backup/name).open('xb') as f:f.write(data)
        need((backup/name).read_bytes()==data,'BACKUP')
    parsed=fmt.parse(raw,dims,time.monotonic()+30);fmt.verify_serialized(parsed,raw)
    need(len(parsed['classes'])==6553 and len(parsed['roads'])==28 and len(parsed['counts'])==65536,'CENSUS')
    links=fmt.bind(parsed['roads'],scene['models'],poses['model'],poses['matrix'],poses['ids'])
    rows=set(np.flatnonzero(np.isin(poses['model'],list(local))).tolist())
    need({v['pose_row'] for v in links}==rows,'ALL_BRIDGE_POSES')
    surfaces=[];outputs={}
    for index,(road,link) in enumerate(zip(parsed['roads'],links)):
        source=local[link['model_index']];a=source['arrays'];center=source['model']['center']
        vertices=fmt.world_points(a['vertices'],center,road['matrix']);name=f'bridge-{index:02d}.npz'
        with (out/name).open('xb') as f:np.savez_compressed(f,vertices=vertices,faces=a['faces'],n=a['n'],sections=a['sections'])
        outputs[name]={'bytes':(out/name).stat().st_size,'sha256':sha(out/name)}
        surfaces.append({'road_index':index,**link,'model':road['model'],'local_input':source['path'],'center':center,'output':name,'faces':len(a['n']),'vertices':len(a['vertices'])})
    dump(out/'parsed.json',parsed);outputs['parsed.json']={'bytes':(out/'parsed.json').stat().st_size,'sha256':sha(out/'parsed.json')}
    verify_pins(pins)
    manifest={'status':'ROADNET_BRIDGES_WRITTEN','inputs':pins,'outputs':outputs,'frames':fmt.FRAMES,'surfaces':surfaces,
      'prefix':{'start':START,'end':END,'sha256':PREFIX_SHA},'dims':dims,'seconds':time.monotonic()-started,
      'native_frame':False,'visibility':False,'physical_acceptance':False,'map_repaired':False,
      'limits':['One pinned historical WRP; not a general format decoder.','Four declared source frame hypotheses; native frame not certified for bridges.',
                'All Roadway faces preserved; no quad triangulation, bbox width or physical passage inferred.','Roadnet absence applies to this serialized WRP only.']}
    need(sum(v['bytes'] for v in outputs.values())+len(raw)<32*1024**2,'OUTPUT_CAP');dump(out/'manifest.json',manifest)
    print(json.dumps({'status':manifest['status'],'bridges':len(surfaces),'faces_per_frame':sum(v['faces'] for v in surfaces),'seconds':manifest['seconds']}))

def consume(out,receipt):
    started=time.monotonic();m=json.loads((out/'manifest.json').read_bytes());pins,scene,poses,local,header,raw,dims=inputs()
    need(m['inputs']==pins and tuple(m['frames'])==fmt.FRAMES and m['dims']==list(dims),'MANIFEST_BINDING')
    need((out/'backup/prefix.bin').read_bytes()==raw and (out/'backup/header.bin').read_bytes()==header,'BACKUP')
    for name,pin in m['outputs'].items():need((out/name).stat().st_size==pin['bytes'] and sha(out/name)==pin['sha256'],'OUTPUT_PIN')
    p=json.loads((out/'parsed.json').read_bytes());fmt.verify_serialized(p,raw)
    need(len(p['classes'])==6553 and p['class_end']==710481 and p['road_start']==1210129 and p['road_bytes']==265829 and len(p['counts'])==65536 and len(p['roads'])==28,'PREFIX_PROFILE')
    need(p['object_size']==165017472 and p['max_id']==int(poses['ids'].max()),'OBJECT_PROFILE')
    need(len(m['surfaces'])==28 and [v['road_index'] for v in m['surfaces']]==list(range(28)),'SURFACE_COVERAGE')
    expected_rows=set(np.flatnonzero(np.isin(poses['model'],list(local))).tolist());seen=set();face_count=0
    unique_pose_keys(poses,expected_rows)
    with WORLD.open('rb') as f:
        for s,road in zip(m['surfaces'],p['roads']):
            row=s['pose_row'];need(type(row) is int and row in expected_rows and row not in seen,'POSE_ROW');seen.add(row)
            f.seek(END+64*row);record=f.read(64);oid,mi,*rest=struct.unpack('<II12fII',record)
            need(s['object_id']==oid==int(poses['ids'][row]) and s['model_index']==mi==int(poses['model'][row]),'POSE_ID')
            need(struct.pack('<12f',*rest[:12])==struct.pack('<12f',*road['matrix'])==poses['matrix'][row].astype('<f4').tobytes(),'POSE_MATRIX')
            source=local[mi];need(s['model']==road['model']==scene['models'][mi]['name'] and s['local_input']==source['path'] and s['center']==source['model']['center'],'MODEL_BINDING')
            a=source['arrays'];need(s['faces']==len(a['n']) and s['vertices']==len(a['vertices']),'FACE_CENSUS')
            with np.load(out/s['output'],allow_pickle=False) as z:got={k:z[k] for k in ('vertices','faces','n','sections')}
            verify_mesh(got,a,s['center'],rest[:12]);face_count+=len(a['n'])
    need(seen==expected_rows,'BRIDGE_COVERAGE');verify_pins(pins)
    result={'status':'ROADNET_BRIDGE_SURFACES_VERIFIED','roadnet_records':28,'nonempty_cells':sum(v>0 for v in p['counts']),
      'class_records':len(p['classes']),'road_models':dict(collections.Counter(r['model'] for r in p['roads'])),'static_pose_joins':len(seen),
      'faces_per_frame':face_count,'frames':list(fmt.FRAMES),'vertices_all_frames':sum(v['vertices'] for v in m['surfaces'])*4,
      'other_roadnet_models':0,'manifest_sha256':sha(out/'manifest.json'),'seconds':time.monotonic()-started,
      'native_frame':False,'physical_acceptance':False,'map_repaired':False}
    dump(receipt,result);print(json.dumps(result))

if __name__=='__main__':
    if sys.argv[1]=='build':build(Path(sys.argv[2]))
    elif sys.argv[1]=='consume':consume(Path(sys.argv[2]),Path(sys.argv[3]))
    else:raise ValueError('COMMAND')
