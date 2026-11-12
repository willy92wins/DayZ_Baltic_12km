from pathlib import Path
import collections,gc,hashlib,io,json,struct,sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import ROOT,BASE,ASSEMBLY,need,sha,pin,dump,inputs,readers,canonical,directory_command,native_resources,check_trace,RECOVERED_ODOL,RECOVERED_TRACE,safe

def xyz(v):return tuple(float(x) for x in (v.x,v.y,v.z))
def oriented(points):
    row=tuple(tuple(float(x) for x in p) for p in points);need(len(row) in (3,4),'FACE_ARITY')
    need(all(np.isfinite(v) for p in row for v in p),'NONFINITE_FACE')
    return min(row[i:]+row[:i] for i in range(len(row)))
def compare_faces(source,compiled):
    a=collections.Counter(source);b=collections.Counter(compiled)
    need(a==b,'FACE_PARITY:'+str((sum((a-b).values()),sum((b-a).values()))))
    return hashlib.sha256(repr(sorted(a.items())).encode()).hexdigest()
def sections(lod):
    assignment=[None]*len(lod.faces)
    for si,s in enumerate(lod.sections):
        need(-1<=s.texture_index<len(lod.textures) and -1<=s.material_index<len(lod.materials),'SECTION_INDEX')
        texture='' if s.texture_index==-1 else lod.textures[s.texture_index]
        material=s.mat_name if s.material_index==-1 else lod.materials[s.material_index].material_name
        for fi in s.get_face_indices(lod.faces):
            need(0<=fi<len(assignment) and assignment[fi] is None,'SECTION_OVERLAP');assignment[fi]=(canonical(texture),canonical(material))
    need(all(v is not None for v in assignment),'SECTION_COVERAGE');return assignment
def derive_pose(origin,center,stored):
    pos=(np.asarray(origin)+np.asarray(center)).astype('<f4').astype(float)
    need(np.isfinite(pos).all() and np.array_equal(stored[:9],np.eye(3).ravel()),'POSE_ROTATION')
    return pos,{'unchanged':bool(np.array_equal(pos,stored[9:])),'before':stored[9:].tolist(),'after':pos.tolist()}

def checked_output_files(folder,expected):
    files=set()
    for p in folder.rglob('*'):
        safe(p)
        if p.is_file():files.add(p.relative_to(folder).as_posix())
    need(files==set(expected),'OUTPUT_FILES')
def verify_model(raw,compiled,origin,stored,odol,py3d):
    need(compiled[:8]==b'ODOL'+struct.pack('<I',56),'ODOL_FORMAT')
    binary=odol.ODOL.from_bytes(compiled,strict=True);source=py3d.P3D(io.BytesIO(raw))
    need(not binary.lod_errors and len(binary.lods)==len(source.lods)==binary.n_lods==4,'LOD_CENSUS')
    need(not binary.has_anims and binary.animations is None and not binary.model_info.skeleton.bones,'ANIMATION')
    need(max(l.declared_end for l in binary.lods)==len(compiled),'FILE_END')
    sm={l.resolution:l for l in source.lods};bm={l.resolution:l for l in binary.lods}
    need(len(sm)==len(bm)==4 and set(sm)==set(bm),'LOD_RESOLUTIONS')
    center=xyz(binary.model_info.bounding_center);position,pose=derive_pose(origin,center,stored)
    rows=[];total=0
    for resolution,a in sm.items():
        b=bm[resolution];need(b.lod_end_ok and b.parsed_end==b.declared_end and not b.proxies and not b.frames,'LOD_COMPLETE')
        need(not b.vbr_invalid['total'],'VBR_INVALID');odol.check_lod_relations(b,0)
        ap=np.asarray([p.coords for p in a.points],float)+origin;bp=np.asarray([xyz(v) for v in b.vertices],float)+position
        need(np.isfinite(ap).all() and np.isfinite(bp).all(),'VERTEX_FINITE')
        attrs=sections(b);af=[];bf=[]
        for face in a.faces:af.append((oriented([ap[v.point_index] for v in face.vertices]),canonical(face.texture),canonical(face.material)))
        # Fixed ODOL -> MLOD convention, not a per-face best-fit reversal.
        # Existing odol_to_mlod.py:167-168 reverses the stored polygon order.
        for fi,face in enumerate(b.faces):bf.append((oriented([bp[i] for i in reversed(face.vertex_indices)]),*attrs[fi]))
        digest=compare_faces(af,bf);total+=len(af)
        # Unreferenced points, particularly the Memory bbox, cannot disappear.
        need(collections.Counter(map(tuple,ap))==collections.Counter(map(tuple,bp)),'ALL_POINT_COVERAGE')
        need(dict(b.named_properties)==dict(a.properties) and len(dict(b.named_properties))==len(b.named_properties),'LOD_PROPERTIES')
        byname={ns.name.casefold():ns for ns in b.named_selections}
        need(len(byname)==len(b.named_selections) and set(byname)=={k.casefold() for k in a.selections},'SELECTION_CENSUS')
        source_faces=collections.Counter();source_points=collections.Counter();compiled_faces=collections.Counter();compiled_points=collections.Counter()
        face_ids={id(f):i for i,f in enumerate(a.faces)};point_ids={id(p):i for i,p in enumerate(a.points)}
        for name,selection in a.selections.items():
            ns=byname[name.casefold()];fi=set(ns.selected_faces)
            if ns.is_sectional:
                for si in ns.sections:fi.update(b.sections[si].get_face_indices(b.faces))
            expected=collections.Counter((oriented([ap[v.point_index] for v in f.vertices]),canonical(f.texture),canonical(f.material)) for f,w in selection.faces.items() if w)
            need(expected==collections.Counter(bf[i] for i in fi),'SELECTION_FACES')
            expected_points={tuple(np.asarray(p.coords)+origin) for p,w in selection.points.items() if w}
            need(expected_points=={tuple(bp[i]) for i in ns.selected_vertices},'SELECTION_VERTICES')
            source_faces.update(face_ids[id(f)] for f,w in selection.faces.items() if w)
            source_points.update(point_ids[id(p)] for p,w in selection.points.items() if w)
            compiled_faces.update(fi);compiled_points.update(ns.selected_vertices)
        if 9e12<resolution<1.1e13:
            need(source_faces==collections.Counter(range(len(af))) and compiled_faces==collections.Counter(range(len(bf))),'COMPONENT_FACE_COVERAGE')
            need(source_points==collections.Counter(range(len(ap))) and compiled_points==collections.Counter(range(len(bp))),'COMPONENT_POINT_COVERAGE')
        rows.append({'resolution':resolution,'source_points':len(ap),'compiled_vertices':len(bp),'faces':len(af),'selections':len(byname),
                     'source_selection_faces':sum(source_faces.values()),'selection_faces':sum(compiled_faces.values()),
                     'source_selection_vertices':sum(source_points.values()),'selection_vertices':sum(compiled_points.values()),'canonical_faces_sha256':digest})
    geometry=next(l for l in source.lods if 9e12<l.resolution<1.1e13)
    mass=sum(p.mass for p in geometry.points if p.mass is not None)
    need(binary.model_info.mass==mass,'TOTAL_MASS')
    return {'center':list(center),'position':position.tolist(),'pose':pose,'lods':rows,'faces':total,'mass':mass}

def run(arm,report):
    started=time.monotonic();need(arm in ('control','candidate'),'ARM');product=inputs();root=ROOT/'run-r1'/arm;runtime=root/'runtime-r3';native=json.loads((runtime/'native.json').read_bytes())
    need(native['status']=='COMPILED_OUTPUTS_AVAILABLE' and len(native['outputs'])==8,'NATIVE_GATE')
    odol,py3d=readers();poses={};pose_pins={}
    for site,h in (('cont65','c1bf490b41b62c89c21462a4640b887a75d5ae411aebdc67d838d23fbddcfa52'),('kit118','672fdc166e211f0bdcbec1fbe9d30237958d5ce37742a86f5205fb3aec5d4c16')):
        apath=ASSEMBLY/(site+'-r0')/'assembly.json';need(sha(apath)==h,'ASSEMBLY_PIN')
        assembly=json.loads(apath.read_bytes());byid={t['id']:t for t in assembly['targets']}
        for name in ('ids','model','matrix'):
            row=assembly['inputs']['poses/'+name+'.npy'];need(sha(row['path'])==row['sha256'],'POSE_PIN');pose_pins[row['path']]=row['sha256']
        arrays={name:np.load(assembly['inputs']['poses/'+name+'.npy']['path'],mmap_mode='r',allow_pickle=False) for name in ('ids','model','matrix')}
        for identity,t in byid.items():
            row=t['row'];need(int(arrays['ids'][row])==identity and int(arrays['model'][row])==t['model'],'POSE_ID');poses[identity]=np.asarray(arrays['matrix'][row],float)
    outputs={r['id']:r for r in native['outputs']};need(len(outputs)==8 and set(outputs)=={r['id'] for r in product['models']},'OUTPUT_CENSUS')
    checked_output_files(runtime/'output',{Path(r['path']).name for r in outputs.values() if not r.get('recovered')})
    results=[]
    for row in product['models']:
        source=root/'project'/row['name'];expected=row['before_sha256'] if arm=='control' else row['sha256']
        raw=source.read_bytes();need(hashlib.sha256(raw).hexdigest()==expected,'SOURCE_MLOD_PIN');output=outputs[row['id']];q=Path(output['path'])
        recovered=bool(output.get('recovered'));model_runtime=root/'runtime-r2' if recovered else runtime
        need(not recovered or (arm=='control' and row['id']==19394389 and output['sha256']==RECOVERED_ODOL),'RECOVERY_ID')
        compiled=q.read_bytes();need(q==model_runtime/'output'/Path(row['name']).name and hashlib.sha256(compiled).hexdigest()==output['sha256'],'ODOL_PIN')
        trace=output['process_receipt'];need(sha(trace['path'])==trace['sha256'],'TRACE_PIN');done=json.loads(Path(trace['path']).read_bytes())
        if recovered:need(trace['sha256']==RECOVERED_TRACE,'RECOVERY_TRACE')
        check_trace(done,directory_command(root/'project',model_runtime,source),root/'project',native_resources(root/'project',root,source,model_runtime),recovered)
        result=verify_model(raw,compiled,row['origin'],poses[row['id']],odol,py3d)
        results.append({'id':row['id'],'name':row['name'],'source':{'path':str(source),'bytes':len(raw),'sha256':expected},
                        'compiled':{'path':str(q),'bytes':len(compiled),'sha256':output['sha256']},
                        'native_disposition':'resource_export_interrupted_geometry_recovered' if recovered else 'completed',**result});gc.collect()
    inputs()
    for p,h in pose_pins.items():need(sha(p)==h,'POSE_CHANGED')
    result={'status':'COMPILED_BED_GEOMETRY_AND_POSE_VERIFIED','arm':arm,'native_sha256':sha(runtime/'native.json'),'models':results,'pose_inputs':pose_pins,
            'native_incomplete':[r['id'] for r in results if r['native_disposition']!='completed'],
            'seconds':time.monotonic()-started,'pose_changes':[r['id'] for r in results if not r['pose']['unchanged']],
            'limits':['SOURCE compiled geometry/face/material-reference/selection parity only; no native frame or gameplay acceptance.',
                      'LOD0/Roadway UV and normals compression, embedded shader semantics and per-point mass distribution are not validated here.',
                      'Pose derived from origin+compiler centre; no WRP emitted or deployed.',
                      'Fixed ODOL->MLOD reversed winding from existing converter, not an independent native winding observation.',
                      'Exact geometry/mass contract for these 1/512-grid models with integer masses only.']}
    if result['pose_changes']:result['status']='COMPILED_BED_GEOMETRY_POSE_DELTA_REQUIRED'
    dump(report,result);print(json.dumps({'status':result['status'],'arm':arm,'models':len(results),'faces':sum(r['faces'] for r in results),'pose_changes':result['pose_changes'],'seconds':result['seconds']}))
    need(not result['pose_changes'],'POSE_DELTA_REQUIRED')
if __name__=='__main__':run(*sys.argv[1:])
