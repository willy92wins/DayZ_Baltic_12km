from pathlib import Path
from fractions import Fraction as F
import sys,math,collections,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

def frac(v):return F(float(v))
def near(a,b,tol=TOL):
    need(np.shape(a)==np.shape(b) and np.isfinite(a).all() and np.isfinite(b).all() and np.max(abs(np.asarray(a,float)-np.asarray(b,float)),initial=0)<=tol,'NUMERIC_MISMATCH')
def keyed(rows,expected):
    result={r['id']:r for r in rows};need(len(result)==len(rows) and set(result)==set(expected),'IDENTITIES');return result
def interval(constraints):
    lo,hi=F(0),F(1)
    for d0,d1 in constraints:
        slope=d1-d0
        if slope==0:
            if d0<=0:return None
        elif slope>0:lo=max(lo,-d0/slope)
        else:hi=min(hi,-d0/slope)
    return (lo,hi) if hi>lo else None
def interval_match(actual,expected):
    if expected is None:need(actual is None,'INTERVAL_EMPTY')
    else:near(actual,list(map(float,expected)),1e-12)
def at(point,cell,triangle,h,p,f):
    r,c=cell;need(triangle in (0,1) and 0<=r<len(p) and 0<=c<len(p),'FACE_DOMAIN')
    x=point[0]/6-c;z=len(h)-1-point[1]/6-r
    weights=[1-x,x-z,z] if triangle==0 else [1-z,z-x,x]
    corners=[(0,0,0),(0,1,1),(1,1,3)] if triangle==0 else [(0,0,0),(1,0,2),(1,1,3)]
    need(min(weights)>=-frac(TOL),'INCIDENCE');pond=bool(np.isfinite(p[r,c]))
    height=sum(w*frac(h[r+dr,c+dc]) for w,(dr,dc,k) in zip(weights,corners))
    water=sum(w*(frac(f[r,c,k]) if pond else F(3,4)) for w,(dr,dc,k) in zip(weights,corners))
    return height,water,pond
def trace_expected(vertex,h,p,f):
    r,c=vertex;cells=[(r-1,c-1),(r-1,c),(r,c-1),(r,c)];levels=[None if not np.isfinite(p[q]) else frac(p[q]) for q in cells]
    edges=[]
    for a,b,other in [(0,1,(r-1,c)),(0,2,(r,c-1)),(1,3,(r,c+1)),(2,3,(r+1,c))]:
        if levels[a] is None or levels[b] is None:continue
        water=min(levels[a],levels[b]);hh=[frac(h[r,c]),frac(h[other])]
        if abs(hh[1]-hh[0])<=frac(1e-12):linked=water>min(hh)
        else:
            wet=interval([(water-hh[0],water-hh[1])]);linked=wet is not None and wet[1]-wet[0]>frac(1e-8)
        if linked:edges.append([a,b])
    components=[];prediction=[];actual=[]
    for i in range(4):
        reached=set() if levels[i] is None else {i};todo=list(reached)
        while todo:
            q=todo.pop()
            for a,b in edges:
                if q not in (a,b):continue
                other=b if q==a else a
                if other not in reached:reached.add(other);todo.append(other)
        components.append(sorted(reached))
        if not reached:prediction.append(None);actual.append(None);continue
        heights=[levels[j] for j in sorted(reached)];highest=max(heights);target=sum(heights)/len(heights)
        if highest>frac(h[r,c]):target=max(target,min(frac(h[r,c])+frac(.02),highest))
        prediction.append(target);actual.append(frac(f[cells[i]][3-i]))
    return cells,levels,edges,components,prediction,actual
def check_trace(trace,vertex,h,p,f):
    need(trace['vertex']==list(vertex),'TRACE_VERTEX');cells,levels,edges,components,pred,actual=trace_expected(vertex,h,p,f)
    need(trace['cells']==[list(c) for c in cells] and trace['links']==edges and trace['components']==components,'TRACE_GRAPH')
    errors=[]
    for i in range(4):
        if levels[i] is None:need(trace['levels'][i] is None and trace['field'][i] is None and trace['predicted'][i] is None,'TRACE_ABSENT')
        else:
            near([trace['levels'][i],trace['field'][i],trace['predicted'][i]],[float(levels[i]),float(actual[i]),float(pred[i])],1e-12);errors.append(abs(actual[i]-pred[i]))
    error=max(errors,default=F(0));near(trace['max_error_m'],float(error),1e-12)
    need(trace['local_formula_reproduced']==(error<=frac(1e-12)),'TRACE_VERDICT')
def selection(s,h,p,f):
    groups=collections.defaultdict(list)
    for i,keys in enumerate(s['key']):
        for slot,key in enumerate(keys):groups[int(key)].append(i*2+slot)
    points=s['p'].reshape(-1,2);gaps={}
    for key,ends in groups.items():
        first=points[ends[0]]
        if any(sum((frac(v)-frac(w))**2 for v,w in zip(points[e],first))>frac(TOL)**2 for e in ends[1:]):gaps[key]=ends
    equal=[];zero=[]
    for i,(r,c) in enumerate(s['cell']):
        corners=[(0,0,0),(0,1,1),(1,1,3)] if s['tri'][i]==0 else [(0,0,0),(1,0,2),(1,1,3)]
        if any(float(h[r+dr,c+dc])==(float(f[r,c,k]) if np.isfinite(p[r,c]) else .75) for dr,dc,k in corners):equal.append(i)
        if math.dist(s['p'][i,0],s['p'][i,1])<1e-8:zero.append(i)
    return gaps,equal,zero
def validate(data,s,h,p,f,contacts):
    expected={f"road:{c['chain']}:{c['edge']}:{i}":(c,step) for c in contacts for i,step in enumerate(c['steps'])}
    roads=keyed(data['roads'],expected);minimum=math.inf
    for ident,(contact,step) in expected.items():
        row=roads[ident];point=[frac(a)+(frac(b)-frac(a))*frac(step['t']) for a,b in zip(contact['a'],contact['b'])]
        near(row['xz'],list(map(float,point)));need(len(row['sides'])==2,'SIDES');truth=[]
        for i,side in enumerate(('left','right')):
            cell=step[side+'_cell'];tri=step[side+'_triangle'];item=row['sides'][i];need(item['cell']==cell and item['triangle']==tri,'ROAD_FACE')
            hv,wv,pond=at(point,cell,tri,h,p,f);d=hv-wv
            near([item['terrain'],item['water'],item['difference']],[float(hv),float(wv),float(d)])
            near([step['water'][i],step['difference'][i]],[float(wv),float(d)]);need(item['pond']==pond,'ROAD_PROVIDER');truth.append((d,pond));minimum=min(minimum,float(d))
        category='DRY_POND_SEA_MASK_TRANSITION_SOURCE' if all(t[0]>frac(TOL) for t in truth) and truth[0][1]!=truth[1][1] else 'UNRESOLVED_SOURCE_WATER_STEP'
        need(row['category']==category,'ROAD_CLASS')
    gaps,equal,zero=selection(s,h,p,f);shores=keyed(data['shores'],[f'shore:{k}' for k in gaps])
    for key,ends in gaps.items():
        row=shores[f'shore:{key}'];need(len(ends)==2 and row['key']==key and row['endpoints']==ends,'SHORE_IDENTITY')
        vertices=[divmod(key//len(h)**2,len(h)),divmod(key%len(h)**2,len(h))];cells=[tuple(s['cell'][e//2]) for e in ends]
        need(row['vertices']==[list(v) for v in vertices] and row['cells']==[list(c) for c in cells],'SHORE_CELLS')
        need(np.array_equal(row['points'],s['p'].reshape(-1,2)[ends]),'SHORE_POINTS')
        hh=[frac(h[v]) for v in vertices];pp=[frac(p[c]) for c in cells]
        ww=[[frac(f[r,c,(vc-c)+2*(vr-r)]) for vr,vc in vertices] for r,c in cells]
        near(row['terrain'],list(map(float,hh)));near(row['planes'],list(map(float,pp)));near(row['fields'],[[float(x) for x in w] for w in ww])
        base=interval([(level-hh[0],level-hh[1]) for level in pp]);wet=interval([(w[0]-hh[0],w[1]-hh[1]) for w in ww])
        interval_match(row['base_wet_interval'],base);interval_match(row['visual_common_wet_interval'],wet)
        delta=[ww[0][i]-ww[1][i] for i in (0,1)];jump=F(0) if wet is None else max(abs(delta[0]+t*(delta[1]-delta[0])) for t in wet)
        near(row['max_step_on_common_wet_m'],float(jump),1e-12)
        category='VISUAL_FIELD_OPENS_BASE_DRY_DIVIDE_WITH_SEAM' if base is None and wet is not None and jump>frac(TOL) else 'OTHER_SOURCE_SEAM'
        need(row['category']==category and len(row['vertex_traces'])==2,'SEAM_CLASS')
        for trace,v in zip(row['vertex_traces'],vertices):check_trace(trace,v,h,p,f)
    wanted={f'{kind}:{i}':(kind,i) for kind,ids in [('LEVEL_VERTEX',equal),('ZERO_SEGMENT',zero)] for i in ids};ties=keyed(data['ties'],wanted)
    for ident,(kind,i) in wanted.items():
        row=ties[ident];need(row['category']==kind and row['segment']==i and row['cell']==s['cell'][i].tolist() and row['triangle']==int(s['tri'][i]),'TIE_IDENTITY')
        need(np.array_equal(row['points'],s['p'][i]) and row['zero_exact']==bool(np.array_equal(s['p'][i,0],s['p'][i,1])),'TIE_GEOMETRY')
    return {'roads':len(roads),'shores':len(shores),'equal_faces':len(equal),'zero_segments':len(zero),
      'zero_exact_count':sum(bool(np.array_equal(s['p'][i,0],s['p'][i,1])) for i in zero),
      'road_categories':dict(collections.Counter(r['category'] for r in roads.values())),
      'shore_categories':dict(collections.Counter(r['category'] for r in shores.values())),
      'formula_reproduced_endpoints':sum(t['local_formula_reproduced'] for r in shores.values() for t in r['vertex_traces']),
      'minimum_road_terrain_above_both_sides_water_m':minimum}
def main(out,receipt):
    start=time.monotonic();data=json.loads((out/'anomalies.json').read_bytes());pins,s,h,p,f,c=inputs();need(data['inputs']==pins,'INPUT_BINDING')
    for name,row in pins.items():need(sha(out/'backup'/(name+Path(row['path']).suffix))==row['sha256'],'BACKUP')
    result=validate(data,s,h,p,f,c);need([result[k] for k in ('roads','shores','equal_faces','zero_segments')]==[65,5,4,2],'COUNTS')
    for flag in ('native_acceptance','global_reference_complete','map_repaired'):need(data[flag] is False,'OVERCLAIM')
    classified=(result['road_categories']=={'DRY_POND_SEA_MASK_TRANSITION_SOURCE':65} and result['shore_categories']=={'VISUAL_FIELD_OPENS_BASE_DRY_DIVIDE_WITH_SEAM':5}
      and result['zero_exact_count']==2 and result['formula_reproduced_endpoints']==10)
    after(pins);result.update(status='WATER_ANOMALIES_SOURCE_ADJUDICATED' if classified else 'INCONCLUSIVE_SOURCE_CLASSIFICATION',anomalies_sha256=sha(out/'anomalies.json'),native_acceptance=False,global_reference_complete=False,map_repaired=False,seconds=time.monotonic()-start)
    dump(receipt,result);print(json.dumps(result))
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
