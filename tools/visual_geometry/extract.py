"""Complete principal Visual, Geometry and Roadway, relative to the pinned decoder."""
from pathlib import Path
import hashlib,importlib,json,sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from capture import need,digest,norm,save_json

ROADWAY=float(np.float32(3e15));GEOMETRY=float(np.float32(1e13))
MAX_NPZ=128*1024**2

def reader(snapshot):
    manifest=json.loads((snapshot/'manifest.json').read_bytes())
    for name,sha in manifest['reader'].items():need(digest(snapshot/name)==sha,'READER_PIN')
    sys.path.insert(0,str(snapshot/'reader'))
    return importlib.import_module('odol_reader').ODOL

def load_payload(snapshot,row,ODOL):
    p=snapshot/row['payload'];need(p.stat().st_size==row['bytes']<=64*1024**2,'PAYLOAD_SIZE')
    raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()==row['sha256'],'PAYLOAD_PIN')
    need(raw[:4]==b'ODOL','ODOL_MAGIC');obj=ODOL.from_bytes(raw,strict=True)
    need(not obj.lod_errors and len(obj.lods)==len(obj.resolutions) and all(v.lod_end_ok for v in obj.lods),'INCOMPLETE_ODOL')
    need('fallback' not in obj.parse_mode,'FALLBACK_ODOL');return obj

def chosen_lods(obj):
    res=np.array([v.resolution for v in obj.lods]);need(np.isfinite(res).all(),'LOD_FINITE')
    viable=[(v,i) for i,v in enumerate(res) if 0<=v<1000];need(viable,'NO_VISUAL')
    smallest=min(v for v,i in viable);vis=[i for v,i in viable if v==smallest];need(len(vis)==1,'VISUAL_AMBIGUOUS')
    selected=[(vis[0],'Visual')]
    for target,label in ((ROADWAY,'Roadway'),(GEOMETRY,'Geometry')):
        ids=[i for i,v in enumerate(res) if v==target];need(len(ids)<=1,'LOD_AMBIGUOUS')
        selected.extend((i,label) for i in ids)
    return sorted(selected)

def vector(v):return [v.x,v.y,v.z]

def proxy_record(p):
    t=p.transformation;matrix=sum([vector(v) for v in (t.orientation.aside,t.orientation.up,t.orientation.dir,t.position)],[])
    need(np.isfinite(matrix).all(),'PROXY_FINITE');name=norm(p.model);name+= '' if name.endswith('.p3d') else '.p3d'
    return {'model':name,'matrix':matrix,'sequence_id':p.sequence_id,'bone_index':p.bone_index,'section_index':p.section_index,'named_selection_index':p.named_selection_index}

def material_record(s,lod):
    need(-1<=s.texture_index<len(lod.textures) and -1<=s.material_index<len(lod.materials),'MATERIAL_INDEX')
    return {'material':lod.materials[s.material_index].material_name if s.material_index>=0 else s.mat_name,
      'texture':lod.textures[s.texture_index] if s.texture_index>=0 else '',
      'material_index':s.material_index,'texture_index':s.texture_index,'special':s.special,
      'face_lower':s.face_lower,'face_upper':s.face_upper,'short_indices':s.short_indices}

def lod_arrays(lod):
    vertices=np.array([vector(p) for p in lod.vertices],dtype='<f8').reshape(-1,3)
    need(np.isfinite(vertices).all(),'VERTEX_FINITE');n=np.array([len(f.vertex_indices) for f in lod.faces],dtype='u1')
    need(np.isin(n,[3,4]).all(),'FACE_ARITY');faces=np.full((len(n),4),-1,dtype='<i4')
    for i,f in enumerate(lod.faces):
        ids=np.array(f.vertex_indices);need(((ids>=0)&(ids<len(vertices))).all(),'VERTEX_INDEX');faces[i,:len(ids)]=ids
    sections=np.full(len(n),-1,dtype='<i4');metadata=[]
    for si,s in enumerate(lod.sections):
        ids=np.array(s.get_face_indices(lod.faces),dtype=int)
        need(((ids>=0)&(ids<len(n))).all() and len(set(ids.tolist()))==len(ids),'SECTION_INDICES')
        need((sections[ids]==-1).all(),'SECTION_OVERLAP');sections[ids]=si;metadata.append(material_record(s,lod))
    need((sections>=0).all(),'SECTION_MISSING')
    return {'vertices':vertices,'faces':faces,'n':n,'sections':sections},metadata

def closure(models):
    by_name={m['name']:m for m in models};need(len(by_name)==len(models),'DUP_MODELS')
    def visit(name,stack):
        need(name in by_name,'PROXY_MISSING:'+name);need(name not in stack,'PROXY_CYCLE');need(len(stack)<16,'PROXY_DEPTH')
        for lod in by_name[name]['lods']:
            for p in lod['proxies']:visit(p['model'],stack+(name,))
    for m in models:
        if m['role']=='root':visit(m['name'],())

def produce(snapshot,out):
    out.mkdir(parents=True,exist_ok=False);start=time.monotonic();manifest=json.loads((snapshot/'manifest.json').read_bytes())
    need(len(manifest['models'])<=256 and sum(v['role']=='root' for v in manifest['models'])==88,'ROOT_SCOPE')
    ODOL=reader(snapshot);models=[];total=0
    for row in manifest['models']:
        obj=load_payload(snapshot,row,ODOL);center=vector(obj.model_info.bounding_center);need(np.isfinite(center).all(),'CENTER')
        model={k:row[k] for k in ('export_id','name','root_index','role','group','sha256','old_sha256','matches_old_payload')}
        model.update(version=obj.version,parse_mode=obj.parse_mode,center=center,frame='RAW_UNCERTIFIED',lods=[])
        for index,kind in chosen_lods(obj):
            lod=obj.lods[index];arrays,sections=lod_arrays(lod);name=f"meshes/{row['export_id']}-{index}.npz";p=out/name;p.parent.mkdir(exist_ok=True)
            with p.open('xb') as f:np.savez_compressed(f,**arrays)
            size=p.stat().st_size;total+=size;need(size<=MAX_NPZ and total<=512*1024**2,'OUTPUT_CAP')
            v=arrays['vertices'];model['lods'].append({'index':index,'kind':kind,'resolution':lod.resolution,
              'vertices':len(v),'faces':len(arrays['n']),'file':name,'bytes':size,'sha256':digest(p),
              'bounds':[v.min(axis=0).tolist(),v.max(axis=0).tolist()] if len(v) else None,
              'sections':sections,'proxies':[proxy_record(p) for p in lod.proxies]})
        models.append(model)
    closure(models)
    result={'schema':1,'status':'STATIC_VISUAL_GEOMETRY_EXPORTED','epoch':manifest['epoch'],
      'snapshot_sha256':digest(snapshot/'manifest.json'),'models':models,'seconds':time.monotonic()-start,
      'bytes':total,'claims':{'decoder_relative_export':True,'native_acceptance':False,'world_pose_verified':False,'visibility_verified':False}}
    save_json(out/'geometry.json',result);print(json.dumps({k:result[k] for k in ('status','seconds','bytes')}))

if __name__=='__main__':produce(Path(sys.argv[1]),Path(sys.argv[2]))
