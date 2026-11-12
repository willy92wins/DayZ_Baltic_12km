"""Consume exported geometry against frozen ODOL; decoder is explicitly shared."""
from pathlib import Path
import hashlib,io,json,sys,time,zipfile
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from capture import need,digest,norm,save_json
from extract import reader,load_payload

def saved_arrays(path,lod):
    need(path.stat().st_size==lod['bytes']<=128*1024**2,'NPZ_SIZE')
    raw=path.read_bytes();need(hashlib.sha256(raw).hexdigest()==lod['sha256'],'NPZ_PIN')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(set(z.namelist())=={'vertices.npy','faces.npy','n.npy','sections.npy'} and len(z.infolist())==4,'NPZ_MEMBERS')
        need(sum(v.file_size for v in z.infolist())<=128*1024**2,'NPZ_EXPANSION')
    with np.load(io.BytesIO(raw),allow_pickle=False) as z:arrays={k:z[k].copy() for k in z.files}
    return arrays

def expected_selection(obj):
    resolutions=[v.resolution for v in obj.lods]
    need(all(np.isfinite(v) for v in resolutions),'RESOLUTION')
    low=min(v for v in resolutions if 0<=v<1000)
    need(resolutions.count(low)==1,'VISUAL_AMBIGUOUS')
    chosen={resolutions.index(low):'Visual'}
    for value,kind in ((3000000028082176.0,'Roadway'),(9999999827968.0,'Geometry')):
        need(resolutions.count(value)<=1,'LOD_AMBIGUOUS')
        if value in resolutions:chosen[resolutions.index(value)]=kind
    return chosen

def check_lod(lod,saved,arrays):
    vertices=arrays['vertices'];faces=arrays['faces'];n=arrays['n'];assignment=arrays['sections']
    need(vertices.dtype==np.dtype('<f8') and vertices.shape==(len(lod.vertices),3),'VERTEX_SCHEMA')
    need(faces.dtype==np.dtype('<i4') and faces.shape==(len(lod.faces),4),'FACE_SCHEMA')
    need(n.dtype==np.dtype('u1') and n.shape==(len(lod.faces),),'ARITY_SCHEMA')
    need(assignment.dtype==np.dtype('<i4') and assignment.shape==n.shape,'SECTION_SCHEMA')
    need(saved['vertices']==len(lod.vertices) and saved['faces']==len(lod.faces),'COUNTS')
    expected_vertices=np.asarray([(v.x,v.y,v.z) for v in lod.vertices],dtype=float).reshape(-1,3)
    need(np.isfinite(vertices).all() and np.array_equal(vertices,expected_vertices),'VERTEX_CONTENT')
    bounds=[expected_vertices.min(0).tolist(),expected_vertices.max(0).tolist()] if len(expected_vertices) else None
    need(saved['bounds']==bounds,'BOUNDS')
    for i,face in enumerate(lod.faces):
        indices=face.vertex_indices
        need(len(indices) in (3,4) and int(n[i])==len(indices),'FACE_ARITY')
        need(all(0<=v<len(vertices) for v in indices),'VERTEX_INDEX')
        need(faces[i,:len(indices)].tolist()==indices and np.all(faces[i,len(indices):]==-1),'FACE_CONTENT')
    # Independent section membership: each packed interval must align to face
    # boundaries and cover each complete face once, including quads and empties.
    need(len(saved['sections'])==len(lod.sections),'SECTION_COUNT')
    expected=np.full(len(n),-1,dtype=int)
    for si,s in enumerate(lod.sections):
        increments=[(8 if s.short_indices else 16)+(2 if s.short_indices else 4)*(len(f.vertex_indices)==4) for f in lod.faces]
        offsets=np.cumsum([0,*increments])
        need(s.face_lower in offsets and s.face_upper in offsets and s.face_lower<=s.face_upper,'SECTION_BOUNDARY')
        for fi in range(len(n)):
            if s.face_lower<=offsets[fi] and offsets[fi+1]<=s.face_upper:
                need(expected[fi]==-1,'SECTION_OVERLAP');expected[fi]=si
        need(-1<=s.material_index<len(lod.materials) and -1<=s.texture_index<len(lod.textures),'MATERIAL_INDEX')
        material=lod.materials[s.material_index].material_name if s.material_index>=0 else s.mat_name
        texture=lod.textures[s.texture_index] if s.texture_index>=0 else ''
        expected_metadata={'material':material,'texture':texture,'material_index':s.material_index,'texture_index':s.texture_index,
          'special':s.special,'face_lower':s.face_lower,'face_upper':s.face_upper,'short_indices':s.short_indices}
        need(saved['sections'][si]==expected_metadata,'SECTION_METADATA')
    need(np.all(expected>=0) and np.array_equal(assignment,expected),'SECTION_MEMBERSHIP')
    need(len(saved['proxies'])==len(lod.proxies),'PROXY_COUNT')
    for actual,p in zip(saved['proxies'],lod.proxies):
        t=p.transformation;vectors=[t.orientation.aside,t.orientation.up,t.orientation.dir,t.position]
        matrix=[float(c) for v in vectors for c in (v.x,v.y,v.z)];name=p.model.replace('\\','/').strip('/').lower()
        if not name.endswith('.p3d'):name+='.p3d'
        need(np.isfinite(matrix).all(),'PROXY_FINITE')
        want={'model':name,'matrix':matrix,'sequence_id':p.sequence_id,'bone_index':p.bone_index,
          'section_index':p.section_index,'named_selection_index':p.named_selection_index}
        need(actual==want,'PROXY_CONTENT')

def check_closure(models):
    graph={m['name']:[p['model'] for l in m['lods'] for p in l['proxies']] for m in models}
    need(len(graph)==len(models),'DUP_MODEL')
    for name in graph:
        pending=[(name,frozenset())]
        while pending:
            current,ancestors=pending.pop();need(current in graph,'PROXY_MISSING')
            need(current not in ancestors and len(ancestors)<16,'PROXY_CYCLE_DEPTH')
            pending.extend((child,ancestors|{current}) for child in graph[current])

def historical_comparison(snapshot,product,models):
    p=snapshot/'backup/old-surfaces.npz';manifest=json.loads((snapshot/'manifest.json').read_bytes())
    need(digest(p)==manifest['anchors']['old-surfaces.npz']['sha256'],'HISTORICAL_SURFACE_PIN')
    with np.load(p,allow_pickle=False) as z:meta=z['meta'];old_vertices=z['vertices']
    result=[]
    for model in models:
        root=model['root_index']
        if root is None:continue
        for lod in model['lods']:
            if lod['kind']!='Roadway':continue
            mask=(meta['model']==root)&(meta['source_model']==root)&(meta['kind']==0)&(meta['proxy']==-1)
            old=meta[mask];points=old_vertices[mask];current=saved_arrays(product/lod['file'],lod)
            # This compares stored faces by their source ordinal; no pose or
            # material equivalence is inferred from a numeric match.
            same_count=len(old)==len(current['n']);indices=old['face'].tolist()
            comparable=model['matches_old_payload'] and same_count and sorted(indices)==list(range(len(old)))
            equal=None;maximum=None
            current_polygons=[current['vertices'][f[:int(n)]] for f,n in zip(current['faces'],current['n'])]
            previous_polygons=[p[:int(n)] for p,n in zip(points,old['vertices'])]
            polygon_equal=sorted(polygon_key(v) for v in current_polygons)==sorted(polygon_key(v) for v in previous_polygons)
            if comparable:
                diffs=[];same_arity=True
                for i,row in enumerate(old):
                    fi=int(row['face']);arity=int(current['n'][fi]);same_arity &= arity==int(row['vertices'])
                    if arity==int(row['vertices']):diffs.append(np.max(np.abs(points[i,:arity]-current['vertices'][current['faces'][fi,:arity]])))
                maximum=float(max(diffs)) if diffs else 0.;equal=bool(same_arity and maximum==0.)
            result.append({'name':model['name'],'old_faces':len(old),'current_faces':len(current['n']),
              'face_ordinal_comparable':bool(comparable),'raw_positions_exact':equal,'max_vertex_delta_m':maximum,
              'oriented_local_polygons_exact_ignoring_face_order':polygon_equal,
              'payload_exact':model['matches_old_payload'],'materials_compared':False,'world_pose_verified':False})
    return result

def polygon_key(points):
    """Ignore cyclic start vertex and face ordinal, preserve winding and arity."""
    points=tuple(tuple(v) for v in points.tolist())
    return min(points[i:]+points[:i] for i in range(len(points)))

def check_lod_coverage(saved,chosen):
    need([l['index'] for l in saved]==sorted(chosen),'LOD_COVERAGE')

def consume(snapshot,product,receipt=None):
    start=time.monotonic();manifest=json.loads((snapshot/'manifest.json').read_bytes());data=json.loads((product/'geometry.json').read_bytes())
    need(data['snapshot_sha256']==digest(snapshot/'manifest.json'),'SNAPSHOT_PIN')
    need(len(data['models'])==len(manifest['models']) and manifest['roots']==88,'MODEL_COUNT')
    ODOL=reader(snapshot);total_faces=0;visual_faces=0
    for row,model in zip(manifest['models'],data['models']):
        for key in ('export_id','name','root_index','role','group','sha256','old_sha256','matches_old_payload'):need(model[key]==row[key],'MODEL_IDENTITY')
        obj=load_payload(snapshot,row,ODOL);chosen=expected_selection(obj)
        check_lod_coverage(model['lods'],chosen)
        center=obj.model_info.bounding_center
        need(model['center']==[center.x,center.y,center.z] and model['version']==obj.version and model['parse_mode']==obj.parse_mode,'MODEL_METADATA')
        for saved in model['lods']:
            lod=obj.lods[saved['index']];need(saved['kind']==chosen[saved['index']] and saved['resolution']==lod.resolution,'LOD_IDENTITY')
            check_lod(lod,saved,saved_arrays(product/saved['file'],saved));total_faces+=len(lod.faces)
            if saved['kind']=='Visual':visual_faces+=len(lod.faces)
    check_closure(data['models']);comparison=historical_comparison(snapshot,product,data['models'])
    for item in manifest['packages']:need(digest(item['path'])==item['sha256'],'PACKAGE_CHANGED')
    result={'status':'DECODER_RELATIVE_GEOMETRY_CONSUMED','roots':88,'models':len(data['models']),
      'faces':total_faces,'principal_visual_faces':visual_faces,'seconds':time.monotonic()-start,
      'geometry_sha256':digest(product/'geometry.json'),'snapshot_sha256':digest(snapshot/'manifest.json'),
      'historical_roadway_comparison':comparison,'native_acceptance':False,
      'historical_kind0_anchor':'original tools/quality/deployed_surface_inventory_ev112.py:154 if li == road: kinds.append(0)',
      'short_indices_all':all(s['short_indices'] for m in data['models'] for l in m['lods'] for s in l['sections']),
      'limits':['Shared pinned ODOL decoder; no independent format proof.','Static local mesh, no world pose, alpha visibility, wind, far LOD or physical acceptance.']}
    save_json(receipt or product/'consumed.json',result);print(json.dumps({k:v for k,v in result.items() if k not in ('historical_roadway_comparison','limits')}))

if __name__=='__main__':consume(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]) if len(sys.argv)>3 else None)
