"""Saved kit118 source only: GEOS intersections checked by rational half-planes."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,io,json,math,sys,time,zipfile
import numpy as np
from shapely.geometry import LineString,Polygon

BASE=Path('E:/DayZ-Baltic-Build')
PINS={
 'bed.npz':(BASE/'shape-repair-20261025/pilot-visible-surface-extraction-20261028/models/cs_kit_118_0000.npz',54539,'dcfc5504acfa35ec804d92cc10e9550e3412732eb10b7623d8105f8013fb37ab'),
 'heights.npz':(BASE/'shape-repair-20261025/q03c2a-height-view-20261029/heights-view.npz',12276275,'16873c39505aff39533584d329256f6bf7625e27d2ab73da6dbd567c8c929911'),
 'bindings.json':(BASE/'baltic-resume-20261111/q05-edge-bindings-20261112/product-r0/bindings.json',1048576,'790075fbb0ffa4d47fb651f783099677cb1118dc3e6a87dd253f3c67a6cab345')}
LIMITS=['SOURCE frame ALREADY_WORLD_UNCERTIFIED; NW-SE source triangulation assumed.',
        'Assumed source convention: row0=north at Z=(n-1)*6; cell6m; kit(X,Z)=map(X,Y), no flip.',
        'Axes only, no road width/footprint, exposure, native geometry or human defect acceptance.',
        'Coverage is informational; gaps are not interpreted as road defects.']

def need(ok,why):
    if not ok:raise ValueError(why)

def read_pin(path,cap,digest):
    before=path.stat();need(before.st_size<=cap<=32*1024*1024,'SIZE')
    with path.open('rb') as f:raw=f.read(before.st_size+1)
    after=path.stat();need((before.st_ino,before.st_size,before.st_mtime_ns)==(after.st_ino,after.st_size,after.st_mtime_ns),'CHANGED')
    need(len(raw)==before.st_size and hashlib.sha256(raw).hexdigest()==digest,'PIN');return raw

def load_inputs():
    raw={k:read_pin(*pin) for k,pin in PINS.items()}
    with zipfile.ZipFile(io.BytesIO(raw['bed.npz'])) as z:
        need(z.getinfo('bed.npy').file_size==146048 and z.getinfo('bed_n.npy').file_size==1648 and z.getinfo('source_category.npy').file_size==54848,'BED_MEMBERS')
    with np.load(io.BytesIO(raw['bed.npz']),allow_pickle=False) as d:
        need(d['bed'].shape==(1520,4,3) and np.all(d['bed_n']==3),'BED_SHAPE');bed=d['bed'][:,:3,:].copy();cats=d['source_category'].tolist()
    with zipfile.ZipFile(io.BytesIO(raw['heights.npz'])) as z:need(z.namelist()==['heights.npy'] and z.getinfo('heights.npy').file_size==16777344,'HEIGHT_MEMBER')
    with np.load(io.BytesIO(raw['heights.npz']),allow_pickle=False) as d:heights=d['heights'].astype('float64')
    need(heights.shape==(2048,2048),'HEIGHT_SHAPE')
    rows=[r for r in json.loads(raw['bindings.json'])['rows'] if r['chain_index']==76]
    need(len(rows)==6,'SELECTED_ROWS');edges={}
    for row in rows:
        for r in [row,*row['neighbors']]:
            item={'id':r['global_edge_index'],'xy':r['xy'],'nodes':r['nodes']}
            if item['id'] in edges:need(edges[item['id']]==item,'EDGE_DUPLICATE')
            edges[item['id']]=item
    need(sorted(edges)==list(range(20541,20549)),'EDGE_SCOPE')
    return raw,bed,cats,heights,[edges[k] for k in sorted(edges)]

def check_data(bed,cats,h,edges):
    need(bed.ndim==3 and bed.shape[1:]==(3,3) and len(bed)==len(cats) and np.isfinite(bed).all(),'BED_DATA')
    need(h.ndim==2 and h.shape[0]==h.shape[1] and len(h)>=2 and np.isfinite(h).all(),'HEIGHT_DATA')
    need(all(c in ('BODY','CAP_START') for c in cats),'CATEGORY')
    need(len({e['id'] for e in edges})==len(edges) and all(type(e['id']) is int for e in edges),'EDGE_IDS')
    for e in edges:
        a=np.asarray(e['xy'],dtype=float);need(a.shape==(2,2) and np.isfinite(a).all() and (a>=0).all() and (a<=(len(h)-1)*6).all() and np.any(a[0]!=a[1]),'AXIS')
    for q in bed:
        v=q[:,[0,2]];need(np.linalg.det(np.array([v[1]-v[0],v[2]-v[0]]))!=0,'DEGENERATE')

def float_cuts(a,b,lo,hi):
    points={lo,hi}
    for x,y in [(a[0],b[0]),(a[1],b[1]),(sum(a),sum(b))]:
        if x==y:continue
        for k in range(math.ceil(min(x,y)/6),math.floor(max(x,y)/6)+1):
            t=(k*6-x)/(y-x)
            if lo<t<hi:points.add(float(t))
    v=sorted(points);return list(zip(v,v[1:])) if lo!=hi else [(lo,hi)]

def terrain_float(h,mid,point):
    n=len(h);top=(n-1)*6
    col=min(n-2,max(0,math.floor(mid[0]/6)));row=min(n-2,max(0,math.floor((top-mid[1])/6)))
    u,v=mid[0]/6-col,(top-mid[1])/6-row;tri=0 if u>=v else 1
    u,v=point[0]/6-col,(top-point[1])/6-row
    if tri==0:value=(1-u)*h[row,col]+(u-v)*h[row,col+1]+v*h[row+1,col+1]
    else:value=(1-v)*h[row,col]+(v-u)*h[row+1,col]+u*h[row+1,col+1]
    return float(value),[row,col,tri]

def produce(bed,cats,h,edges):
    check_data(bed,cats,h,edges);records=[]
    for edge in edges:
        a,b=np.array(edge['xy']);d=b-a;line=LineString([a,b])
        for fi,q in enumerate(bed):
            shape=Polygon(q[:,[0,2]]);hit=line.intersection(shape)
            if hit.is_empty:continue
            need(hit.geom_type in ('LineString','Point'),'GEOMETRY_TYPE')
            ts=[min(1.,max(0.,float(np.dot(np.array(p)-a,d)/np.dot(d,d)))) for p in hit.coords]
            lo,hi=min(ts),max(ts)
            plane=np.linalg.solve(np.array([q[1,[0,2]]-q[0,[0,2]],q[2,[0,2]]-q[0,[0,2]]]),q[1:,1]-q[0,1])
            for part,(t0,t1) in enumerate(float_cuts(a,b,lo,hi)):
                mid=a+(t0+t1)/2*d;bp=[];hp=[]
                for t in (t0,t1):
                    p=a+t*d;bp.append(float(q[0,1]+np.dot(plane,p-q[0,[0,2]])));y,cell=terrain_float(h,mid,p);hp.append(y)
                records.append({'edge':edge['id'],'face':fi,'part':part,'category':cats[fi],'interval':[t0,t1],
                                'bed':bp,'terrain':hp,'difference':[x-y for x,y in zip(bp,hp)],'cell':cell})
    return {'schema':'baltic-source-axis-clearance-v1','status':'PRODUCED_NOT_CONSUMED','limits':LIMITS,'records':records}

def ff(x):return F.from_float(float(x))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return a[0]*b[1]-a[1]*b[0]

def rational_clip(a,b,q):
    v=[(x[0],x[2]) for x in q];area=cross(sub(v[1],v[0]),sub(v[2],v[0]));need(area!=0,'DEGENERATE')
    direction=1 if area>0 else -1;delta=sub(b,a);lo,hi=F(0),F(1)
    for first,last in zip(v,v[1:]+v[:1]):
        edge=sub(last,first);c0=direction*cross(edge,sub(a,first));c1=direction*cross(edge,delta)
        if c1==0:
            if c0<0:return None
        elif c1>0:lo=max(lo,-c0/c1)
        else:hi=min(hi,-c0/c1)
        if lo>hi:return None
    return lo,hi

def rational_parts(a,b,interval):
    lo,hi=interval;points={lo,hi}
    for first,last in ((a[0],b[0]),(a[1],b[1]),(sum(a),sum(b))):
        if first==last:continue
        for k in range(math.ceil(min(first,last)/6),math.floor(max(first,last)/6)+1):
            t=(k*6-first)/(last-first)
            if lo<t<hi:points.add(t)
    v=sorted(points);return list(zip(v,v[1:])) if lo!=hi else [(lo,hi)]

def rational_terrain(h,mid,p):
    n=len(h);top=(n-1)*6;c=min(n-2,max(0,int(mid[0]//6)));r=min(n-2,max(0,int((top-mid[1])//6)))
    tri=0 if mid[0]/6-c >= (top-mid[1])/6-r else 1
    u,v=p[0]/6-c,(top-p[1])/6-r
    # Independent containment gate: both endpoints must lie in the chosen
    # closed convex triangle. This rejects a missing grid/diagonal partition
    # even when both cut generators contain the same omission. No epsilon.
    need(0<=u<=1 and 0<=v<=1 and (u>=v if tri==0 else v>=u),'TERRAIN_TRIANGLE_SPAN')
    if tri==0:y=(1-u)*ff(h[r,c])+(u-v)*ff(h[r,c+1])+v*ff(h[r+1,c+1])
    else:y=(1-v)*ff(h[r,c])+(v-u)*ff(h[r+1,c])+u*ff(h[r+1,c+1])
    return y,[r,c,tri]

def near(actual,expected,tol):
    return type(actual) in (float,int) and math.isfinite(actual) and abs(actual-float(expected))<=tol

def consume(bed,cats,h,edges,doc):
    check_data(bed,cats,h,edges)
    need(doc['schema']=='baltic-source-axis-clearance-v1' and doc['status']=='PRODUCED_NOT_CONSUMED' and doc['limits']==LIMITS,'DOCUMENT')
    records=doc['records'];expected=[];ranges={};coverage={}
    qbed=[tuple(tuple(ff(x) for x in v) for v in q) for q in bed]
    for edge in edges:
        a,b=[tuple(ff(x) for x in p) for p in edge['xy']];delta=sub(b,a);intervals=[]
        for fi,q in enumerate(qbed):
            hit=rational_clip(a,b,q)
            if hit is None:continue
            intervals.append(hit);v=[(p[0],p[2]) for p in q];den=cross(sub(v[1],v[0]),sub(v[2],v[0]))
            for part,(lo,hi) in enumerate(rational_parts(a,b,hit)):
                mid=tuple(x+(lo+hi)/2*d for x,d in zip(a,delta));bs=[];hs=[]
                for t in (lo,hi):
                    p=tuple(x+t*d for x,d in zip(a,delta));u=cross(sub(p,v[0]),sub(v[2],v[0]))/den;vv=cross(sub(v[1],v[0]),sub(p,v[0]))/den
                    bs.append((1-u-vv)*q[0][1]+u*q[1][1]+vv*q[2][1]);y,cell=rational_terrain(h,mid,p);hs.append(y)
                ds=[x-y for x,y in zip(bs,hs)];ranges.setdefault(cats[fi],[]).extend(ds)
                expected.append({'edge':edge['id'],'face':fi,'part':part,'category':cats[fi],'interval':[lo,hi],'bed':bs,'terrain':hs,'difference':ds,'cell':cell})
        merged=[]
        for lo,hi in sorted(intervals):
            if merged and lo<=merged[-1][1]:merged[-1][1]=max(merged[-1][1],hi)
            else:merged.append([lo,hi])
        coverage[str(edge['id'])]=[[float(x),float(y)] for x,y in merged]
    need(len(records)==len(expected),'RECORD_COUNT')
    for actual,wanted in zip(records,expected):
        need(set(actual)==set(wanted),'FIELDS')
        for k in ('edge','face','part'):need(type(actual[k]) is int and actual[k]==wanted[k],'IDENTITY')
        need(actual['category']==wanted['category'] and actual['cell']==wanted['cell'],'DOMAIN')
        for k in ('interval','bed','terrain','difference'):
            need(isinstance(actual[k],list) and len(actual[k])==2 and all(near(a,b,1e-9 if k=='interval' else 1e-7) for a,b in zip(actual[k],wanted[k])),'VALUE_'+k)
    need(expected,'EMPTY_MEASUREMENT')
    return {'status':'SOURCE_AXIS_CLEARANCE_MEASURED','edges':len(edges),'records':len(records),'category_difference_m':{k:[float(min(v)),float(max(v))] for k,v in ranges.items()},'axis_parameter_coverage':coverage,'limits':LIMITS}

def dump(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)

def main(out):
    start=time.monotonic();need(not out.exists(),'OUTPUT_EXISTS');raw,bed,cats,h,edges=load_inputs();out.mkdir(parents=True);backup=out/'source-backup';backup.mkdir()
    for name,data in raw.items():(backup/name).write_bytes(data);need((backup/name).read_bytes()==data,'BACKUP')
    dump(out/'inputs.json',{k:{'path':str(v[0]),'sha256':v[2],'bytes':len(raw[k])} for k,v in PINS.items()})
    doc=produce(bed,cats,h,edges);dump(out/'produced.json',doc);production=time.monotonic()-start
    result=consume(bed,cats,h,edges,json.loads((out/'produced.json').read_bytes()))
    for pin in PINS.values():read_pin(*pin)
    result.update(producer_seconds=production,total_seconds=time.monotonic()-start);dump(out/'consumed.json',result);print(json.dumps(result))

if __name__=='__main__':main(Path(sys.argv[1]))
