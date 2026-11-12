from pathlib import Path
from types import SimpleNamespace
import gc,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
from geometry import recipe,face_measure

def compare_arrays(before,after,moves):
    need(set(before)==set(after),'ARRAY_KEYS')
    for name,a in before.items():
        b=after[name];need(a.shape==b.shape and a.dtype==b.dtype,'ARRAY_SCHEMA')
        if name in ('bed','road_bed','source_grid'):
            expected=a.copy();flat=expected.reshape(-1,3)
            for i,p in enumerate(a.reshape(-1,3)):
                steps=moves.get(tuple(float(v) for v in p),0)
                flat[i,1]=p[1]-steps/512
            need(np.array_equal(expected,b),'ARRAY_DELTA')
        else:need(a.tobytes()==b.tobytes(),'PROTECTED_ARRAY:'+name)

def no_t_joints(source,moves):
    # An existing vertex inside an unsplit neighbour edge would need propagation.
    for r in source.records.values():
        bed=r['target']['data']['bed'][:,:3];a=bed.reshape(-1,3);b=bed[:,[1,2,0]].reshape(-1,3);lo=np.minimum(a,b);hi=np.maximum(a,b)
        for point in moves:
            hits=np.flatnonzero((lo[:,0]<=point[0])&(hi[:,0]>=point[0])&(lo[:,2]<=point[2])&(hi[:,2]>=point[2]))
            for i in hits:
                if tuple(a[i])==point or tuple(b[i])==point:continue
                u,v=tuple(F(float(x)) for x in a[i]),tuple(F(float(x)) for x in b[i]);q=tuple(F(x) for x in point);axis=0 if u[0]!=v[0] else 2
                if u[axis]==v[axis]:continue
                t=(q[axis]-u[axis])/(v[axis]-u[axis]);need(not (0<t<1 and all(u[k]+t*(v[k]-u[k])==q[k] for k in range(3))),'UNHANDLED_T_JOINT')

def run(out,dest):
    start=time.monotonic();out=Path(out);source=Inputs();source.check_backup(out);product=read(out/'candidate.json')
    need(product['status']=='FOUR_CAP_SURFACES_PRODUCED_NOT_CONSUMED' and product['inputs']==list(source.pins.values()),'INPUT_BINDING')
    need(product['margin_m']==[3,100] and product['terrain']=='lower envelope of both diagonals','RECIPE_HEADER')
    moves,caps=recipe(source.caps,source.h,True)
    need(caps==product['caps'] and product['moves']==[{'before':list(p),'steps':s} for p,s in sorted(moves.items())],'RECIPE_MISMATCH')
    no_t_joints(source,moves)
    expected={i for i,r in source.records.items() if any(tuple(float(v) for v in p) in moves for p in r['target']['data']['bed'][:,:3].reshape(-1,3))}
    models={r['id']:r for r in product['models']};need(len(models)==len(product['models']) and set(models)==expected,'MODEL_DOMAIN')
    need({p.name for p in (out/'models').iterdir()}=={Path(r['path']).name for r in models.values()},'EXTRA_MODEL')
    need({p.name for p in (out/'arrays').iterdir()}=={Path(r['npz']['path']).name for r in models.values()},'EXTRA_ARRAY')
    before_boundaries={site:source.boundaries(site) for site in source.targets};py3d=source.domain.loadmodule('surface_py3d',source.domain.PY3D);reports=[]
    for identity,row in sorted(models.items()):
        r=source.records[identity];p=out/'models'/Path(r['name']).name;npz=out/'arrays'/Path(r['npz']).name
        need(row['source']==r['mlod'] and row['before_sha256']==r['sha256'] and row['origin']==r['origin'] and row['name']==r['name'],'MODEL_IDENTITY')
        need(row['path']==str(p) and row['sha256']==sha(p) and row['bytes']==p.stat().st_size and row['npz']==pin(npz),'OUTPUT_PIN')
        actual,checked=source.consumer.verify_model(Path(r['mlod']).read_bytes(),p.read_bytes(),r,moves,py3d)
        arrays=loadz(npz);compare_arrays(r['target']['data'],arrays,moves);need(np.array_equal(actual,arrays['bed'][:,:3]),'MLOD_NPZ_PARITY')
        r['target']['data']=arrays;reports.append({'id':identity,**checked});gc.collect()
    final_caps=[]
    for cap,old in zip(source.caps,caps):
        data=source.records[cap['id']]['target']['data'];rows=[]
        for f in old['faces']:
            tri=data['bed'][f['row'],:3];high,size,parts,cells=face_measure(tri,source.h,True)
            need(high<=0,'CAP_PROTRUDES');need(not f['steps'] or high<=-MARGIN,'CAP_TARGET_MARGIN');need(packed(size)==f['area'],'CAP_AREA_CHANGED')
            rows.append({'face':f['face'],'max_after':packed(high),'target':f['steps']>0})
        final_caps.append({'id':cap['id'],'faces':len(rows),'target_faces':sum(r['target'] for r in rows),'max_after_m':float(max(F(*r['max_after']) for r in rows)),'max_target_after_m':float(max(F(*r['max_after']) for r in rows if r['target'])),'records':rows})
    sites={}
    for site in source.targets:
        before,joints0=before_boundaries[site];after,joints1=source.boundaries(site)
        need({e['id'] for e in before}=={e['id'] for e in after} and len(before)==len(after),'BOUNDARY_CENSUS')
        j0={tuple(tuple(x) for x in j['owners']):j for j in joints0};j1={tuple(tuple(x) for x in j['owners']):j for j in joints1};need(set(j0)==set(j1) and len(j0)==len(joints0)==len(joints1),'JOINT_CENSUS')
        for key,old in j0.items():
            wanted=sorted(tuple(source.consumer.lower(old[k],[0,0,0],moves)) for k in ('a','b'));got=sorted(tuple(j1[key][k]) for k in ('a','b'));need(wanted==got,'JOINT_CONTINUITY')
        maximum=None
        for edge in after:
            grid=source.domain.check.grid_expected(edge,source.h,source.fp);high=source.domain.gridmax(grid);need(high<=0,'BOUNDARY_PROTRUDES');maximum=high if maximum is None else max(maximum,high)
        sites[site]={'edges':len(after),'joints':len(joints1),'max_boundary_m':float(maximum)}
    source.verify();result={'status':'FOUR_CAP_SURFACES_MLOD_VERIFIED','candidate_sha256':sha(out/'candidate.json'),'caps':final_caps,'sites':sites,'world_vertices':len(moves),'maximum_drop_m':max(moves.values())/512,'models':reports,'seconds':time.monotonic()-start,'limits':['Full SOURCE cap surfaces against both terrain diagonals; not native render or physical navigation.','All 35 pilot pieces included for shared vertices, exact joints and T-joints; no global approximate welding.','Water/terrain/materials/UV/topology/mass unchanged; lowering bed cannot reduce pointwise water clearance.','Independent polygon intersection and MLOD reader; input binding and scalar constants shared.']}
    dump(dest,result);print(json.dumps({k:v for k,v in result.items() if k not in ('models','caps')}|{'models':len(reports),'caps':[{k:v for k,v in c.items() if k!='records'} for c in final_caps]}),flush=True)
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
