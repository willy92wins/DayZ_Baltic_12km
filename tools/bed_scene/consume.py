from pathlib import Path
import collections,copy,gc,io,json,math,sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *

def geometry_key(points,texture,material):
    p=tuple(tuple(float(x) for x in q) for q in points);need(len(p) in (3,4),'FACE_ARITY')
    candidates=[q[i:]+q[:i] for q in (p,tuple(reversed(p))) for i in range(len(p))]
    return (min(candidates),norm(texture),norm(material))
def npz_faces(arrays,part):
    faces=collections.Counter();points=[]
    sections=part['sections']
    for key in part['keys']:
        n=arrays[key+'_n'];ids=arrays[key+'_source_ids']
        need(np.isin(n,[3,4]).all() and ids.shape==(len(n),2),'FACE_SCHEMA')
        for row,count,(_,si) in zip(arrays[key],n,ids):
            need(0<=si<len(sections),'SECTION');s=sections[si];v=row[:int(count)];need(np.isfinite(v).all(),'FACE_FINITE')
            faces[geometry_key(v,s['texture'],s['material'])]+=1;points.extend(v.tolist())
    return faces,points

def verify_arrays(old,new,moves):
    need(set(old)==set(new),'ARRAY_DOMAIN');seen=set()
    for k in old:
        a,b=old[k],new[k];need(a.dtype==b.dtype and a.shape==b.shape,'ARRAY_SCHEMA:'+k)
        if k not in ('bed','road_bed','source_grid'):need(equal(a,b),'PROTECTED_ARRAY:'+k);continue
        aa=a.reshape(-1,3);bb=b.reshape(-1,3)
        need(np.array_equal(aa[:,[0,2]],bb[:,[0,2]],equal_nan=True),'XZ_CHANGED')
        for x,y in zip(aa,bb):
            if np.isnan(x).all():need(np.isnan(y).all(),'PADDING');continue
            key=tuple(x);expected=moves.get(key,key);need(tuple(y)==expected,'POINT_DELTA:'+k)
            if key in moves:seen.add(key)
    need(np.all(new['bed_n']==3),'BED_TRIANGLES')
    need(np.array_equal(new['bed'],new['road_bed'],equal_nan=True),'BED_ROADWAY')
    grid=new['source_grid'].reshape(-1,3);tri=new['source_triangles']
    need(tri.shape==(len(new['bed']),3) and np.all(tri>=0) and np.all(tri<len(grid)),'GRID_TOPOLOGY')
    for stored,indices in zip(new['bed'],tri):need(set(map(tuple,stored[:3]))==set(map(tuple,grid[indices])),'GRID_FACES')
    return seen

def compare_faces(actual,expected):need(actual==expected,'MLOD_FACE_PARITY')
def check_box(box,points):
    want=[[math.floor(min(p[j] for p in points)) for j in range(3)],[math.ceil(max(p[j] for p in points)) for j in range(3)]]
    need(np.array_equal(box,want),'BOX_GEOMETRY');return want
def unchanged_rows(old,new,changed):
    need(old.shape==new.shape and old.dtype==new.dtype,'INDEX_SCHEMA')
    rows=set(np.flatnonzero(np.any(old!=new,axis=tuple(range(1,old.ndim)))).tolist())
    need(rows<=set(changed),'FOREIGN_INDEX_DELTA');return sorted(rows)
def check_targets(rows):need(len(rows)==8 and {r['id'] for r in rows}==IDS and len({r['model'] for r in rows})==8 and len({r['row'] for r in rows})==8,'DELTA_DOMAIN')
def check_metadata(actual,original,hashes):
    expected=copy.deepcopy(original)
    for r in expected:
        if r['instance_id'] in hashes:r['sha256']=hashes[r['instance_id']]
    need(actual==expected,'METADATA_DELTA')
def check_lods(parts,lods):
    need(len(parts)==2 and {p['kind'] for p in parts}=={'Visual','Roadway'} and len({p['lod'] for p in parts})==2,'LOD_DOMAIN')
    for p in parts:
        i=p['lod'];need(type(i) is int and 0<=i<len(lods),'LOD_INDEX');lod=lods[i]
        need(bool(lod.faces),'EMPTY_LOD')
        need(0<=lod.resolution<1000 if p['kind']=='Visual' else lod.resolution==float(np.float32(3e15)),'LOD_RESOLUTION')
def prototype_frames(old,new):
    need(set(old)==set(new),'PROTOTYPE_SCHEMA')
    for k in set(old)-{'own','bounds'}:need(equal(old[k],new[k]),'PROTOTYPE_FRAME:'+k)

def run(out,receipt):
    started=time.monotonic();out=Path(out);source=Inputs();scene=read(out/'scene.json');delta=read(out/'delta.json');produced=read(out/'produced.json')
    need(produced['status']==delta['status']=='CORRECTED_SOURCE_SCENE_WRITTEN' and produced['scene_sha256']==sha(out/'scene.json'),'PRODUCT')
    need(scene['q11_delta']==pin(out/'delta.json') and delta['base_scene_sha256']==PINS[SCENE/'scene.json'] and delta['candidate_sha256']==PINS[BASE/'bed-correction-20261112/product-r0/candidate.json'],'LINEAGE')
    need(delta['inputs']==list(source.pins.values()),'INPUT_CENSUS');need(delta['backups_sha256']==sha(out/'backups.json'),'BACKUP_PIN');backup_ok(read(out/'backups.json'),source.backup_sources())
    check_targets(delta['changes']);changes={r['id']:r for r in delta['changes']};meta=read(out/'models.json');expected_meta=copy.deepcopy(source.meta);em={r['instance_id']:r for r in expected_meta}
    expected=copy.deepcopy(source.scene);expected['q11_delta']=scene['q11_delta']
    oldproto=loadz(SCENE/'prototypes.npz');proto=loadz(out/'prototypes.npz');prototype_frames(oldproto,proto)
    boxes=np.load(out/'bounds.npy',mmap_mode='r',allow_pickle=False);oldboxes=np.load(SCENE/'bounds.npy',mmap_mode='r',allow_pickle=False)
    need(sha(PY3D)==PY3D_SHA,'PY3D_PIN');py3d=module('bed_scene_py3d',PY3D);seen=set();counts=collections.Counter();bounds_changed=[];per_model=[]
    for t in source.targets:
        identity=t['candidate']['id'];c=changes[identity];mi=t['model']['index'];q=out/'models'/Path(t['meta']['file']).name
        need((c['model'],c['row'],c['input'],c['before'],c['origin'],c['mlod_sha256'])==(mi,t['row'],t['label'],source.scene['inputs'][t['label']],t['candidate']['origin'],t['candidate']['sha256']),'TARGET_LINK')
        need(c['after']==pin(q),'TARGET_PIN');old=loadz(source.scene['inputs'][t['label']]['path']);new=loadz(q);seen|=verify_arrays(old,new,source.moves)
        raw=Path(t['candidate']['path']).read_bytes();need(hashlib.sha256(raw).hexdigest()==t['candidate']['sha256'],'MLOD_BYTES');model=py3d.P3D(io.BytesIO(raw));need(len(model.lods)==4,'MLOD_LODS')
        check_lods(t['model']['parts'],model.lods);points=[];lod_rows=[]
        for part in t['model']['parts']:
            lod=model.lods[part['lod']];expected_faces=collections.Counter();mlodpoints=[]
            for f in lod.faces:
                p=[tuple(float(x+y) for x,y in zip(v.point.coords,t['candidate']['origin'])) for v in f.vertices]
                expected_faces[geometry_key(p,f.texture,f.material)]+=1;mlodpoints.extend(p)
            need(bool(expected_faces),'EMPTY_LOD');got,_=npz_faces(new,part);compare_faces(got,expected_faces);points.extend(mlodpoints);counts[part['kind']]+=len(lod.faces)
            lod_rows.append({'kind':part['kind'],'index':part['lod'],'resolution':lod.resolution,'faces':len(lod.faces)})
        want=check_box(boxes[t['row']],points);need(c['box']==want and np.array_equal(proto['own'][mi],want) and np.array_equal(proto['bounds'][mi],want),'PROTOTYPE_BOX')
        expected['inputs'][t['label']]={'source':str(q),**pin(q)};expected['models'][mi]['epoch']='q11-candidate-2026-11-12';em[identity]['sha256']=sha(q)
        per_model.append({'id':identity,'lods':lod_rows,'metadata_keys':sorted(t['meta'])})
        del model,raw;gc.collect()
    need(seen==set(source.moves),'MOVE_COVERAGE');check_metadata(meta,source.meta,{identity:em[identity]['sha256'] for identity in IDS})
    expected['inputs'][META]={'source':str(out/'models.json'),**pin(out/'models.json')}
    for name in ('bounds.npy','prototypes.npz'):expected['outputs'][name]={k:v for k,v in pin(out/name).items() if k!='path'}
    need(scene==expected,'SCENE_COMPLEMENT')
    allowed_models=[c['model'] for c in changes.values()];allowed_rows=[c['row'] for c in changes.values()]
    for k in ('own','bounds'):unchanged_rows(oldproto[k],proto[k],allowed_models)
    bounds_changed=unchanged_rows(oldboxes,boxes,allowed_rows)
    need(sha(out/'queries.json')==produced['queries_sha256']==sha(SCENE/'queries.json'),'QUERY_PIN')
    query=module('bed_scene_public_query',ROOT/'query-source/query.py');queries=[]
    for q in read(out/'queries.json'):
        actual=query.query(out,q['region']);need(all(actual[k]==q[k] for k in ('rows','ids','model_index')),'PUBLIC_QUERY_CHANGED')
        queries.append({'chain':q['chain'],'candidates':len(actual['rows'])})
    source.verify();need(sha(PY3D)==PY3D_SHA,'READER_CHANGED')
    changed_inputs=sum(scene['inputs'][k]!=source.scene['inputs'].get(k) for k in scene['inputs'])
    result={'status':'CORRECTED_SOURCE_SCENE_VERIFIED','scene':pin(out/'scene.json'),'delta':pin(out/'delta.json'),'models':len(changes),'world_vertices':len(seen),'inputs_changed':changed_inputs,'per_model':per_model,
            'faces':dict(counts),'instance_bounds_changed':bounds_changed,'queries':queries,'backups':len(read(out/'backups.json')),'seconds':time.monotonic()-started,
            'native_frame':False,'visibility':False,'physical_acceptance':False,'limits':delta['limits']+[
                'Public queries consume index and poses only; all boxes remained unchanged in this dataset.',
                'Downstream geometry must load scene.inputs[part.input].path; old Sources constructors rebuild historical geometry.',
                'Pose rotation, compiled centre plus author origin and stored translation verified; native frame still unverified.',
                'Face cycles are compared up to rotation and reversal; no oriented winding claim.']}
    dump(receipt,result);print(json.dumps(result),flush=True)
if __name__=='__main__':run(*sys.argv[1:])
