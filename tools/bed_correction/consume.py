from pathlib import Path
from fractions import Fraction as F
from types import SimpleNamespace
import gc,io,json,math,sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from domain import Inputs,need,sha,dump,pin,geom,check,profiles,gridmax,MARGIN,STEP,DEPTH,PY3D,loadmodule,norm,BED_TEX,BED_MAT,BED_ROAD
from codec import parse

def expected_moves(source):
    demands={};moves={}
    for site,value in source.products.items():
        edges,joints=source.boundaries(site,True);byid={e['id']:e for e in value['edges']};need(len(edges)==len(byid),'OLD_EDGE_CENSUS');rows=[]
        for e in edges:
            grid=check.grid_expected(e,source.h,source.fp);geom.exact_compare(grid,byid[e['id']]['grid'],'OLD_PROFILE')
            high=max(F(q[0],q[1]) for part in grid for q in part['b_minus_h'])
            if high<=0:continue
            q=(high+F(3,100))*512;steps=(q.numerator+q.denominator-1)//q.denominator
            rows.append({'edge':e['id'],'max_before':[high.numerator,high.denominator],'drop_steps':steps})
            for endpoint in (e['a'],e['b']):
                key=tuple(endpoint);moves[key]=max(moves.get(key,0),steps)
        demands[site]=rows
    return moves,demands

def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def unit(a):
    n=math.sqrt(sum(x*x for x in a));need(n>0,'NORMAL_ZERO');return tuple(x/n for x in a)
def normal_expected(lod,ids,road):
    sums={i:[0.,0.,0.] for i in ids}
    for face in lod.faces:
        indices=[v.normal_index for v in face.vertices]
        if not set(indices)&ids:continue
        p=[v.point.coords for v in face.vertices];n=unit(cross(sub(p[1],p[0]),sub(p[2],p[0])))
        if road:n=tuple(-v for v in n)
        for i in indices:
            if i in sums:
                for j in range(3):sums[i][j]+=n[j]
    return {i:unit(v) for i,v in sums.items()}
def normal_lineage(original,expected,candidate):
    # At most one adjacent float32 value around the independently rounded
    # original rule; a representational bound, not a geometric epsilon.
    worst=0.;exact=0
    for old,calculated,new in zip(original,expected,candidate):
        q=np.float32(calculated);neighbors={float(q),float(np.nextafter(q,np.float32(-np.inf))),float(np.nextafter(q,np.float32(np.inf)))}
        need(float(old) in neighbors,'ORIGINAL_NORMAL_CONVENTION')
        worst=max(worst,abs(float(old)-calculated));exact+=float(old)==float(q)
    need(sum(float(x)*float(y) for x,y in zip(original,candidate))>0,'NORMAL_HEMISPHERE')
    return worst,exact

def positional_protection(source,moves):
    xz={(q[0],q[2]):q for q in moves};need(len(xz)==len(moves),'MOVED_XZ_AMBIGUOUS')
    collisions=[];other_heights=[];tjoints=[];counts={}
    for identity,record in source.records.items():
        data=record['target']['data'];count=0
        for kind in ('water','unknown','road_water','road_unknown'):
            for face,n in zip(data[kind],data[kind+'_n']):
                for point in face[:int(n)]:
                    count+=1
                    if (point[0],point[2]) in xz:collisions.append([identity,kind,point.tolist()])
        counts[str(identity)]=count
        bed=data['bed'][:,:3]
        for point in bed.reshape(-1,3):
            q=xz.get((point[0],point[2]))
            if q is not None and point[1]!=q[1]:other_heights.append([identity,point.tolist(),list(q)])
        # Existing exact point-on-edge joints also need protection, beyond
        # the vertex equality census. Test interiors, no epsilon welding.
        a=bed.reshape(-1,3);b=bed[:,[1,2,0]].reshape(-1,3)
        low=np.minimum(a,b);high=np.maximum(a,b)
        for q in moves:
            rows=np.flatnonzero((low[:,0]<=q[0])&(high[:,0]>=q[0])&(low[:,2]<=q[2])&(high[:,2]>=q[2]))
            for i in rows:
                if tuple(a[i])==q or tuple(b[i])==q:continue
                u,v=tuple(F(float(x)) for x in a[i]),tuple(F(float(x)) for x in b[i]);point=tuple(F(x) for x in q)
                axis=0 if u[0]!=v[0] else 2
                if u[axis]==v[axis]:continue
                t=(point[axis]-u[axis])/(v[axis]-u[axis])
                if 0<t<1 and all(u[k]+t*(v[k]-u[k])==point[k] for k in range(3)):tjoints.append([identity,int(i),list(q)])
    need(not collisions,'NONBED_XZ_CONTACT');need(not other_heights,'BED_XZ_HEIGHT_CONTACT');need(not tjoints,'UNHANDLED_T_JOINT')
    return {'models':len(source.records),'nonbed_vertex_occurrences':counts,'nonbed_same_xz':0,'bed_same_xz_other_y':0,'exact_bed_t_joints':0,
            'scope':'35 source-bound pilot Visual/Roadway NPZ; not other world models, approximate seams or water volumes.'}
def lower(v,origin,moves):
    w=tuple(float(x+y) for x,y in zip(v,origin));steps=moves.get(w,0)
    return (float(v[0]),float(v[1])-steps/512,float(v[2]))
def fk(points):return frozenset(tuple(float(x) for x in p) for p in points)
def signed_volume(lod,faces,center):
    total=F(0);center=tuple(F(float(x)) for x in center)
    for face in faces:
        v=[sub(tuple(F(float(x)) for x in q.point.coords),center) for q in face.vertices]
        n=cross(v[1],v[2]);total+=sum(a*b for a,b in zip(v[0],n))/6
    return total

def verify_model(before,after,record,moves,py3d):
    # Different reader for geometry. Offset reader is shared only for byte masks;
    # its point/normal counts and values are cross-checked below against py3d.
    original=py3d.P3D(io.BytesIO(before));candidate=py3d.P3D(io.BytesIO(after));offsets=parse(before)
    need(len(original.lods)==len(candidate.lods)==4 and len(before)==len(after),'MODEL_DOMAIN')
    origin=record['origin'];bed=record['target']['data']['bed'][:,:3];allowed=[];changed_lods=[];actual=None;volumes=[]
    expected_bed=np.array([[[v[0],v[1]-moves.get(tuple(v),0)/512,v[2]] for v in face] for face in bed]);normal_error=0.;normal_components=0;exact_normal_components=0;min_dot=1.
    for li,(a,b,raw) in enumerate(zip(original.lods,candidate.lods,offsets)):
        ap=np.array([p.coords for p in a.points]);bp=np.array([p.coords for p in b.points])
        need(len(a.faces)==len(b.faces) and ap.shape==bp.shape and np.array_equal(ap,raw['points']),'READER_POINTS')
        need(np.array_equal(np.asarray(a.facenormals).reshape(-1,3),raw['normals']),'READER_NORMALS')
        desired=ap.copy()
        if li in (0,3):
            selected=[]
            for fi,face in enumerate(a.faces):
                if norm(face.texture)==(BED_TEX if li==0 else BED_ROAD) and (li==3 or norm(face.material)==BED_MAT):selected.append(fi)
            need(selected==list(range(len(bed))),'CONSUMER_BED_IDS')
            indices={v.point_index for fi in selected for v in a.faces[fi].vertices}
            protected={v.point_index for fi,f in enumerate(a.faces) if fi>=len(bed) for v in f.vertices}
            need(not indices&protected,'CONSUMER_SHARED_WATER')
            for i in indices:desired[i]=lower(ap[i],origin,moves)
            reordered=[]
            for fi in selected:
                old=np.array([v.point.coords for v in a.faces[fi].vertices])+origin
                new=np.array([v.point.coords for v in b.faces[fi].vertices])+origin
                need(fk(old)==fk(bed[fi]) and fk(new)==fk(expected_bed[fi]),'CONSUMER_BED_FACE')
                byxz={(q[0],q[2]):q for q in new};need(len(byxz)==3,'VERTICAL_FACE')
                reordered.append([byxz[(q[0],q[2])] for q in bed[fi]])
            if li==0:actual=np.array(reordered)
        elif li==1:
            need(len(ap)==6*len(bed) and len(a.faces)==8*len(bed),'CONSUMER_PRISMS')
            need(set(a.selections)=={f'Component{i+1:04d}' for i in range(len(bed))},'COMPONENT_DOMAIN')
            for j in range(len(bed)):
                top=ap[j*6:j*6+3];bottom=ap[j*6+3:j*6+6]
                need(fk(top+origin)==fk(bed[j]) and np.array_equal(bottom,top-[0,DEPTH,0]),'CONSUMER_TOP_BOTTOM')
                for k in range(3):desired[j*6+k]=lower(top[k],origin,moves);desired[j*6+k+3]=desired[j*6+k]-[0,DEPTH,0]
                sel=a.selections[f'Component{j+1:04d}'];selb=b.selections[f'Component{j+1:04d}']
                need(set(sel.points)==set(a.points[j*6:j*6+6]) and set(sel.faces)==set(a.faces[j*8:j*8+8]),'COMPONENT_MEMBERS')
                need(set(selb.points)==set(b.points[j*6:j*6+6]) and set(selb.faces)==set(b.faces[j*8:j*8+8]),'NEW_COMPONENT_MEMBERS')
                if not np.array_equal(desired[j*6:j*6+6],ap[j*6:j*6+6]):
                    va=signed_volume(a,a.faces[j*8:j*8+8],top[0]);vb=signed_volume(b,b.faces[j*8:j*8+8],bp[j*6])
                    need(va==vb and va<0,'PRISM_VOLUME_WINDING');volumes.append([j,profiles.packed(va)])
        else:
            need(len(ap)==2 and not a.faces,'MEMORY_DOMAIN')
            local=expected_bed.reshape(-1,3)-origin;desired=np.stack([local.min(0),local.max(0)])
            oldlocal=bed.reshape(-1,3)-origin;need(np.array_equal(ap,np.stack([oldlocal.min(0),oldlocal.max(0)])),'OLD_MEMORY_BBOX')
        need(np.array_equal(bp,desired),'POINT_DELTA')
        changed=set(np.flatnonzero(np.any(ap!=desired,axis=1)).tolist());nis=set()
        for i in changed:allowed.append((raw['point_offset']+i*16+4,4))
        for face in a.faces:
            if changed.intersection(v.point_index for v in face.vertices):nis.update(v.normal_index for v in face.vertices)
        old_expected=normal_expected(a,nis,li==3)
        for ni,expected in normal_expected(b,nis,li==3).items():
            need(len(b.facenormals)==len(a.facenormals) and max(abs(x-y) for x,y in zip(b.facenormals[ni],expected))<=2e-6,'NORMAL_VALUE')
            error,exact=normal_lineage(a.facenormals[ni],old_expected[ni],b.facenormals[ni]);normal_error=max(normal_error,error);exact_normal_components+=exact;normal_components+=3
            min_dot=min(min_dot,sum(x*y for x,y in zip(a.facenormals[ni],b.facenormals[ni])))
            allowed.append((raw['normal_offset']+12*ni,12))
        changed_lods.append({'lod':li,'points':len(changed),'normals':len(nis)})
    cursor=0
    for lo,size in sorted(allowed):need(lo>=cursor and before[cursor:lo]==after[cursor:lo],'BINARY_COMPLEMENT');cursor=lo+size
    need(before[cursor:]==after[cursor:],'BINARY_TAIL')
    return actual,{'lods':changed_lods,'changed_prism_volumes':volumes,'allowed_spans':len(allowed),
       'original_normal_max_abs_error':normal_error,'original_normal_components':normal_components,'original_normal_exact_f32':exact_normal_components,'min_normal_dot_old_new':min_dot}

def run(out,receipt):
    start=time.monotonic();out=Path(out);value=json.loads((out/'candidate.json').read_bytes());source=Inputs()
    recorded={r['path']:r for r in value['inputs']};need(set(recorded)==set(source.pins),'INPUT_COVERAGE')
    for path,r in source.pins.items():
        row=recorded[path];need(all(row[k]==r[k] for k in r) and sha(row['backup'])==r['sha256'],'BACKUP_PIN')
    moves,demands=expected_moves(source);need(demands==value['demands'],'DEMAND_COVERAGE');protection=positional_protection(source,moves)
    expected_rows=[{'before':list(q),'after':[q[0],q[1]-steps/512,q[2]],'drop_steps':steps} for q,steps in sorted(moves.items())]
    need(value['moves']==expected_rows,'MOVE_COVERAGE')
    selected={i for i,r in source.records.items() if any(tuple(v) in moves for v in r['target']['data']['bed'][:,:3].reshape(-1,3))}
    models={r['id']:r for r in value['models']};need(len(models)==len(value['models']) and set(models)==selected,'MODEL_COVERAGE')
    need({p.name for p in (out/'models').glob('*')}=={Path(r['path']).name for r in models.values()},'OUTPUT_COVERAGE')
    py3d=loadmodule('correction_py3d_consumer',PY3D);model_reports=[]
    for identity in sorted(models):
        row=models[identity];record=source.records[identity];path=out/'models'/Path(record['name']).name
        need(Path(row['path'])==path and row['sha256']==sha(path) and row['before_sha256']==record['sha256'],'MODEL_PIN')
        actual,report=verify_model(Path(record['mlod']).read_bytes(),path.read_bytes(),record,moves,py3d)
        # Reconstruct the original ODOL slot order using exact XZ correspondence.
        record['target']['data']['bed'][:,:3]=actual;record['target']['data']['road_bed'][:,:3]=actual
        model_reports.append({'id':identity,**report});gc.collect()
    site_reports={}
    for site,value0 in source.products.items():
        edges,joints=source.boundaries(site,True);old={e['id']:e for e in value0['edges']}
        need(set(e['id'] for e in edges)==set(old),'NEW_BOUNDARY_DOMAIN')
        oldj={tuple(tuple(v) for v in j['owners']):j for j in value0['joints']}
        need(len(joints)==len(oldj),'JOINT_CENSUS')
        for j in joints:
            previous=oldj[tuple(tuple(v) for v in j['owners'])]
            for k in ('a','b'):need(j[k]==list(lower(previous[k],[0,0,0],moves)),'JOINT_CONTINUITY')
        target_ids={d['edge'] for d in demands[site]};profiles_out=[]
        for edge in edges:
            grid=check.grid_expected(edge,source.h,source.fp);high=gridmax(grid)
            need(high<=0,'BOUNDARY_PROTRUDES')
            if edge['id'] in target_ids:need(high<=-MARGIN,'TARGET_MARGIN')
            profiles_out.append({'id':edge['id'],'max_b_minus_h':profiles.packed(high),'grid':grid})
        site_reports[site]={'edges':len(edges),'joints':len(joints),'target_edges':len(target_ids),
                            'max_b_minus_h':float(max(gridmax(e['grid']) for e in profiles_out)),'profiles':profiles_out}
    source.verify();result={'status':'BED_BOUNDARY_CORRECTION_MLOD_VERIFIED','candidate_sha256':sha(out/'candidate.json'),
      'world_vertices':len(moves),'models':model_reports,'sites':site_reports,'seconds':time.monotonic()-start,'positional_protection':protection,
      'backup_modes':{r['path']:('referenced_not_copied' if Path(r['path'])==Path(r['backup']) else 'copied_and_verified') for r in value['inputs']},
      'limits':['Full SOURCE boundary and finite original exposure witnesses, not full area/human/native acceptance.',
                'Original origin retained; future binarization/WRP must rebind changed model centres.',
                'py3d independent geometry reader; binary offsets and frozen input loader shared.',
                'Terrain model/diagonal are SOURCE assumptions; profile kernel is frozen and shared with the previous independent measurement consumer.',
                'Zero positional contacts tested for the 35 pilot models; not a global world seam or full water surface-intersection proof.',
                'Visual/Roadway/prism consistency is not an in-game collision, water or navigation test.'],
      'terrain_changed':False,'water_changed':False,'native_acceptance':False,'map_repaired':False}
    dump(receipt,result);print(json.dumps({k:v for k,v in result.items() if k not in ('models','sites') }|{'sites':{k:{x:y for x,y in v.items() if x!='profiles'} for k,v in site_reports.items()},'models':len(model_reports)}))
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
