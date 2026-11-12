"""Additional consumers closing the independent Claude findings, no regeneration."""
from pathlib import Path
import collections,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
NATIVE_SHA='b3f33344f4ab132183f69387e378fdd87f96a70db269d319668907cabcce58bc'
EXEC_SHA='2328f0c7e2689a215343ddcbae5f218cf682c2ea6d4222d3074e478b1f6a0c93'
QUERY_SHA='490dd868da5b168055422c0ab625f419bc118228237f0eab5129dddd3e4b37ac'
SEAM_TOL=F(1,1024) # Half of the authored 1/512m coordinate quantum; diagnostic only.

def compiled_provenance():
    p=ROOT/'compiled';need(sha(p/'native.json')==NATIVE_SHA and sha(p/'execution-r0.json')==EXEC_SHA,'COMPILE_RECEIPTS')
    r=read(p/'execution-r0.json');need(r['status']=='INCONCLUSIVE' and r['error']=='PHASE:candidate-check' and r['postchecks']=='UNCHANGED' and not r['source_changes'],'RECOVERY_CAUSE')
    err=(p/'candidate-check-process/stderr').read_text();need(err.count('Traceback (most recent call last):')==1 and err.rstrip().endswith('ValueError: POSE_REQUIRES_EXPLICIT_WRP_DELTA') and err.count('ValueError:')==1,'EXACT_POSE_FAILURE')
    n=read(p/'native.json');proof=read(p/'consumed-r1.json');need(n['status']=='FOUR_CAP_NATIVE_COMPILE_FINISHED' and {x['id'] for x in n['outputs']}==set(CAPS) and len(n['outputs'])==4,'NATIVE_DOMAIN');byid={m['id']:m for m in proof['models']};rows=[]
    for row in n['outputs']:
        q=Path(row['path']);need(pin(q)=={k:v for k,v in row.items() if k not in ('id','trace')} and sha(q)==byid[row['id']]['compiled_sha256'],'OUTPUT_TRACE_BINDING')
        trace=Path(row['trace']['path']);need(pin(trace)==row['trace'],'TRACE_PIN');t=read(trace)
        need(t['rc']==0 and not t['reason'] and t['all_exited'] and len(t['processes'])==15 and all(v['exit_code']==0 for v in t['processes']),'NATIVE_COMPLETION')
        need(sha(p/'process'/str(row['id'])/'completion.json')==row['trace']['sha256'],'TRACE_PATH');rows.append({'id':row['id'],'output':pin(q),'trace':pin(trace)})
    return {'native_receipt':pin(p/'native.json'),'execution_receipt':pin(p/'execution-r0.json'),'outputs':rows,'failure':'POSE_REQUIRES_EXPLICIT_WRP_DELTA'}

def seam_guard(triangles,moves):
    points=np.unique(np.asarray(triangles).reshape(-1,3),axis=0);moved=np.asarray(sorted(moves));edges=set()
    for tri in triangles:
        for a,b in zip(tri,tri[[1,2,0]]):edges.add(tuple(sorted((tuple(float(x) for x in a),tuple(float(x) for x in b)))))
    hits=[];affected=0
    for a,b in sorted(edges):
        changing=a in moves or b in moves;affected+=changing;pool=points if changing else moved
        if not len(pool):continue
        mask=(pool[:,0]>=min(a[0],b[0])-float(SEAM_TOL))&(pool[:,0]<=max(a[0],b[0])+float(SEAM_TOL))&(pool[:,2]>=min(a[2],b[2])-float(SEAM_TOL))&(pool[:,2]<=max(a[2],b[2])+float(SEAM_TOL))
        u=[F(x) for x in a];v=[F(x) for x in b];dx=v[0]-u[0];dz=v[2]-u[2];den=dx*dx+dz*dz
        need(den>0,'VERTICAL_EDGE')
        for raw in pool[mask]:
            q=tuple(float(x) for x in raw)
            if q in (a,b):continue
            w=[F(x) for x in q];t=((w[0]-u[0])*dx+(w[2]-u[2])*dz)/den
            if not 0<t<1:continue
            distance=(w[0]-u[0]-t*dx)**2+(w[2]-u[2]-t*dz)**2;gap=w[1]-u[1]-t*(v[1]-u[1])
            if distance>SEAM_TOL**2 or abs(gap)>SEAM_TOL:continue
            newgap=gap-F(moves.get(q,0),512)+(1-t)*F(moves.get(a,0),512)+t*F(moves.get(b,0),512)
            need(abs(newgap)<=abs(gap),'SEAM_GAP_INCREASE')
            hits.append({'a':list(a),'b':list(b),'point':list(q),'before_gap':packed(gap),'after_gap':packed(newgap),'distance_xz_squared':packed(distance)})
    return {'unique_vertices':len(points),'unique_edges':len(edges),'affected_edges':affected,'contacts':hits,'near_tolerance_m':float(SEAM_TOL),'scope':'35 bed meshes, both directions; exact or within half authored coordinate quantum; no propagation, welding or global-world claim'}

def slopes(source,product):
    caps={c['id']:{f['row']:bool(f['steps']) for f in c['faces']} for c in product['caps']};rows=[];maximum=0.
    for model in product['models']:
        old=source.records[model['id']]['target']['data']['bed'][:,:3];new=loadz(model['npz']['path'])['bed'][:,:3]
        na=np.cross(old[:,1]-old[:,0],old[:,2]-old[:,0]);nb=np.cross(new[:,1]-new[:,0],new[:,2]-new[:,0]);la=np.linalg.norm(na,axis=1);lb=np.linalg.norm(nb,axis=1);dots=(na*nb).sum(1)/(la*lb)
        for i in np.flatnonzero(dots<.95):
            slope=math.degrees(math.atan2(np.linalg.norm(nb[i,[0,2]]),abs(nb[i,1])));angle=math.degrees(math.acos(float(np.clip(dots[i],-1,1))));maximum=max(maximum,slope)
            rows.append({'id':model['id'],'row':int(i),'lods':['Visual','Roadway'],'cap_target':caps[model['id']].get(int(i),False),'is_cap':int(i) in caps[model['id']],'normal_dot':float(dots[i]),'normal_turn_degrees':angle,'slope_after_degrees':slope,'area_xz_m2':float(abs(nb[i,1])/2),'area_3d_m2':float(lb[i]/2)})
    return {'dot_below_095_count':len(rows),'max_slope_degrees_in_flagged_faces':maximum,'area_xz_m2':sum(r['area_xz_m2'] for r in rows),'rows':rows,'acceptance':'Diagnostic, no new slope acceptance threshold; Q15 and human review remain open.'}

def queries():
    p=ROOT/'package/scene';need(sha(p/'queries.json')==sha(SCENE/'queries.json')==QUERY_SHA,'QUERY_PIN');qs=read(p/'queries.json');a=np.load(SCENE/'bounds.npy',mmap_mode='r');b=np.load(p/'bounds.npy',mmap_mode='r');need(np.array_equal(a[:,:,[0,2]],b[:,:,[0,2]]),'XZ_BOUNDS');out=[]
    for q in qs:
        region=np.asarray(q['region']);need(region[:,1].tolist()==[-1e9,1e9] and q['purpose']=='CONTEXT_NOT_ROAD_WIDTH','QUERY_DOMAIN');mask=np.ones(len(b),bool)
        for axis in range(3):mask&=(b[:,0,axis]<=math.ceil(region[1,axis]))&(b[:,1,axis]>=math.floor(region[0,axis]))
        ids=np.flatnonzero(mask).tolist();need(ids==q['rows'] and len(ids)==q['count'],'QUERY_STALE');out.append({'chain':q['chain'],'count':len(ids)})
    return {'pin':pin(p/'queries.json'),'contexts':out,'basis':'Infinite-Y XZ context queries; XZ bounds unchanged, selected rows independently recomputed.'}

def cap_coverage(expected,product):
    need(len(expected)==len(product) and {r['id'] for r in expected}=={r['id'] for r in product},'CAP_SET')
    byid={r['id']:r for r in product}
    for e in expected:
        rows=byid[e['id']]['faces'];need([r['face'] for r in rows]==list(e['face_ids']) and [r['row'] for r in rows]==list(e['rows']),'CAP_FACE_CENSUS')

def run():
    start=time.monotonic();source=Inputs();p=read(ROOT/'product-r0/candidate.json');need(sha(ROOT/'product-r0/candidate.json')=='ee5a2cbd853de84f141a2e5fdd38378185d819734c107dbb7840fde6cb854829','PRODUCT_PIN');moves={tuple(r['before']):r['steps'] for r in p['moves']};tri=np.concatenate([r['target']['data']['bed'][:,:3] for r in source.records.values()])
    cap_coverage(source.caps,p['caps'])
    proof={'status':'FOUR_CAP_REVIEW_GUARDS_VERIFIED','compiled':compiled_provenance(),'seams':seam_guard(tri,moves),'slopes':slopes(source,p),'queries':queries(),'limits':['B-H proof is against sealed heights.npz (16873c39), both diagonals, not a complete native terrain measurement.','Native probe enumerates ODOL-defined vertex indices, not independent engine topology.','Flagged slope changes require later human/native navigation acceptance.']};source.verify();proof['seconds']=time.monotonic()-start;dump(ROOT/'integration/guards.json',proof);print(json.dumps({'status':proof['status'],'seconds':proof['seconds'],'near_seams':len(proof['seams']['contacts']),'slopes':{k:v for k,v in proof['slopes'].items() if k!='rows'},'queries':proof['queries']['contexts']}))
if __name__=='__main__':run()
