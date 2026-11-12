from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

def positive(d):
    d=np.asarray(d,float);need(d.shape==(2,) and np.isfinite(d).all(),'LINE')
    if np.max(d)<=0:return None
    if np.min(d)>=0:return [0.,1.]
    t=float(-d[0]/(d[1]-d[0]));return [t,1.] if d[0]<0 else [0.,t]
def overlap(a,b):
    if a is None or b is None:return None
    lo=max(a[0],b[0]);hi=min(a[1],b[1]);return [lo,hi] if hi>lo else None
def seam(h,planes,fields):
    h=np.asarray(h,float);fields=np.asarray(fields,float);planes=np.asarray(planes,float)
    need(h.shape==(2,) and planes.shape==(2,) and fields.shape==(2,2) and np.isfinite([*h,*planes,*fields.ravel()]).all(),'SEAM')
    base=positive(np.min(planes)-h);wet=overlap(*(positive(w-h) for w in fields))
    delta=fields[0]-fields[1];jump=0. if wet is None else max(abs(delta[0]+(delta[1]-delta[0])*t) for t in wet)
    category='VISUAL_FIELD_OPENS_BASE_DRY_DIVIDE_WITH_SEAM' if base is None and wet is not None and jump>TOL else 'OTHER_SOURCE_SEAM'
    return {'base_wet_interval':base,'visual_common_wet_interval':wet,'max_step_on_common_wet_m':float(jump),'category':category}
def values(point,cell,tri,h,p,f):
    r,c=cell;corners=TRI[tri];v=OFF[corners]+[r,c];xz=np.column_stack((6*v[:,1],6*(len(h)-1-v[:,0])))
    weights=np.linalg.solve(np.vstack((xz.T,np.ones(3))),np.r_[point,1.])
    need(weights.min()>=-1e-9,'POINT_OUTSIDE_FACE')
    pond=bool(np.isfinite(p[r,c]));water=f[r,c,corners] if pond else np.full(3,.75)
    return float(weights@h[v[:,0],v[:,1]]),float(weights@water),pond
def vertex_trace(v,h,p,f):
    r,c=map(int,v);need(0<r<len(h)-1 and 0<c<len(h)-1,'INTERIOR_VERTEX')
    cells=np.array([[r-1,c-1],[r-1,c],[r,c-1],[r,c]]);levels=p[cells[:,0],cells[:,1]].astype(float)
    finite=np.isfinite(levels);reach=np.diag(finite);links=[]
    for a,b,n in [(0,1,(r-1,c)),(0,2,(r,c-1)),(1,3,(r,c+1)),(2,3,(r+1,c))]:
        height=[float(h[r,c]),float(h[n])];level=min(levels[a],levels[b]);low,high=sorted(height)
        portion=float(np.clip((level-low)/max(high-low,1e-12),0,1)) if high-low>1e-12 else float(level>low)
        linked=bool(finite[a] and finite[b] and portion>1e-8);reach[a,b]=reach[b,a]=linked
        if linked:links.append([a,b])
    for k in range(4):reach|=reach[:,k,None]&reach[k,None,:]
    targets=[];actual=[];components=[]
    for i in range(4):
        component=np.flatnonzero(reach[i]);components.append(component.tolist())
        if not finite[i]:targets.append(None);actual.append(None);continue
        lv=levels[component];target=float(np.mean(lv));high=float(lv.max())
        if high>h[r,c]:target=max(target,min(float(h[r,c])+.02,high))
        targets.append(target);actual.append(float(f[tuple(cells[i])][3-i]))
    error=max((abs(a-b) for a,b in zip(actual,targets) if a is not None),default=0.)
    return {'vertex':[r,c],'cells':cells.tolist(),'levels':[float(x) if np.isfinite(x) else None for x in levels],
      'links':links,'components':components,'field':actual,'predicted':targets,'max_error_m':error,'local_formula_reproduced':bool(error<=1e-12)}
def selection(s,h,p,f):
    order=np.argsort(s['key'].ravel(),kind='stable');keys=s['key'].ravel()[order];cuts=np.r_[0,np.flatnonzero(np.diff(keys))+1,len(keys)]
    points=s['p'].reshape(-1,2);gaps=[]
    for a,b in zip(cuts[:-1],cuts[1:]):
        ids=order[a:b]
        if len(ids)>1 and np.max(np.linalg.norm(points[ids]-points[ids[0]],axis=1))>TOL:gaps.append((int(keys[a]),ids.tolist()))
    r,c=s['cell'].T;corners=TRI[s['tri']];rr=r[:,None]+OFF[corners,0];cc=c[:,None]+OFF[corners,1]
    water=np.where(np.isfinite(p[r,c])[:,None],f[r[:,None],c[:,None],corners],.75);diff=h[rr,cc]-water
    equal=np.flatnonzero((diff==0).any(1));zero=np.flatnonzero(np.linalg.norm(s['p'][:,1]-s['p'][:,0],axis=1)<1e-8)
    return gaps,equal,zero
def analyze(s,h,p,f,contacts):
    roads=[]
    for contact in contacts:
        for ordinal,step in enumerate(contact['steps']):
            point=np.array(contact['a'])+(np.array(contact['b'])-contact['a'])*step['t'];sides=[]
            for side in ('left','right'):
                cell=step[side+'_cell'];tri=step[side+'_triangle'];height,water,pond=values(point,cell,tri,h,p,f)
                sides.append({'cell':cell,'triangle':tri,'terrain':height,'water':water,'pond':pond,'difference':height-water})
            need(max(abs(sides[i]['water']-step['water'][i]) for i in (0,1))<=TOL and max(abs(sides[i]['difference']-step['difference'][i]) for i in (0,1))<=TOL,'SAVED_ROAD_VALUES')
            dry=all(s['difference']>TOL for s in sides);mask=sides[0]['pond']!=sides[1]['pond']
            roads.append({'id':f"road:{contact['chain']}:{contact['edge']}:{ordinal}",'xz':point.tolist(),'sides':sides,
              'category':'DRY_POND_SEA_MASK_TRANSITION_SOURCE' if dry and mask else 'UNRESOLVED_SOURCE_WATER_STEP'})
    gaps,equal,zero=selection(s,h,p,f);shores=[]
    for key,ends in gaps:
        need(len(ends)==2,'EDGE_MULTIPLICITY');vertices=[divmod(key//(len(h)**2),len(h)),divmod(key%(len(h)**2),len(h))]
        heights=np.array([h[v] for v in vertices],float);cells=s['cell'][np.array(ends)//2];planes=[];fields=[]
        for r,c in cells:
            corners=[(vc-c)+2*(vr-r) for vr,vc in vertices];need(all(0<=a<=3 for a in corners),'EDGE_CORNERS')
            planes.append(float(p[r,c]));fields.append(f[r,c,corners].tolist())
        shores.append({'id':f'shore:{key}','key':key,'endpoints':ends,'cells':cells.tolist(),'vertices':vertices,
          'points':s['p'].reshape(-1,2)[ends].tolist(),'terrain':heights.tolist(),'planes':planes,'fields':fields,
          **seam(heights,planes,fields),'vertex_traces':[vertex_trace(v,h,p,f) for v in vertices]})
    ties=[]
    for kind,ids in [('LEVEL_VERTEX',equal),('ZERO_SEGMENT',zero)]:
        for i in ids:
            ties.append({'id':f'{kind}:{i}','segment':int(i),'cell':s['cell'][i].tolist(),'triangle':int(s['tri'][i]),'points':s['p'][i].tolist(),
             'category':kind,'zero_exact':bool(np.array_equal(s['p'][i,0],s['p'][i,1]))})
    return {'roads':roads,'shores':shores,'ties':ties}
def main(out):
    start=time.monotonic();out.mkdir(exist_ok=False);(out/'backup').mkdir();pins,s,h,p,f,c=inputs(out/'backup');data=analyze(s,h,p,f,c)
    need(len(data['roads'])==65 and len(data['shores'])==5 and collections.Counter(t['category'] for t in data['ties'])=={'LEVEL_VERTEX':4,'ZERO_SEGMENT':2},'COVERAGE')
    result={'status':'SOURCE_ANOMALY_CLASSIFICATIONS_WRITTEN','inputs':pins,**data,'native_acceptance':False,'global_reference_complete':False,'map_repaired':False,'seconds':time.monotonic()-start}
    after(pins);dump(out/'anomalies.json',result);need((out/'anomalies.json').stat().st_size<=16*1024**2,'OUTPUT_CAP')
    print(json.dumps({'status':result['status'],'roads':dict(collections.Counter(r['category'] for r in data['roads'])),'shores':dict(collections.Counter(r['category'] for r in data['shores'])),'seconds':result['seconds']}))
if __name__=='__main__':main(Path(sys.argv[1]))
