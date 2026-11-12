"""GEOS producer versus exact rational half-plane consumer, complete cap area."""
from fractions import Fraction as F
import math
import numpy as np
from shapely.geometry import Polygon,box
from core import need

def frac(x):return F.from_float(float(x))
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def sub(a,b):return (a[0]-b[0],a[1]-b[1])
def area(p):return abs(sum(cross(a,b) for a,b in zip(p,p[1:]+p[:1])))/2 if len(p)>=3 else 0

def clip(p,fn):
    """Exact when p/fn are rational; retains closed boundaries, zero area excluded."""
    out=[]
    if not p:return out
    a=p[-1];da=fn(a)
    for b in p:
        db=fn(b)
        if (da<0)!=(db<0):
            t=da/(da-db);out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
        if db>=0:out.append(b)
        a,da=b,db
    return out

def clip_triangle(p,tri):
    orientation=1 if cross(sub(tri[1],tri[0]),sub(tri[2],tri[0]))>0 else -1
    for a,b in zip(tri,tri[1:]+tri[:1]):p=clip(p,lambda v,a=a,b=b:orientation*cross(sub(b,a),sub(v,a)))
    return p

def plane(q,exact=False):
    if exact:
        q=[[frac(v) for v in p] for p in q];a,b,c=[(p[0],p[2]) for p in q];den=cross(sub(b,a),sub(c,a));need(den!=0,'DEGENERATE')
        def at(p):
            u=cross(sub(p,a),sub(c,a))/den;v=cross(sub(b,a),sub(p,a))/den
            return q[0][1]+u*(q[1][1]-q[0][1])+v*(q[2][1]-q[0][1])
        return at
    a=np.asarray(q[0],float);g=np.linalg.solve(np.asarray(q[1:])[:,[0,2]]-a[[0,2]],np.asarray(q[1:])[:,1]-a[1])
    return lambda p:float(a[1]+g[0]*(p[0]-a[0])+g[1]*(p[1]-a[2]))

def terrain_triangle(h,r,c,half):
    x=c*6;z=12282-r*6;pts=[(x,h[r,c],z),(x+6,h[r,c+1],z),(x+6,h[r+1,c+1],z-6),(x,h[r+1,c],z-6)]
    return [pts[i] for i in ((0,1,2) if half==0 else (0,2,3))]

def field_triangle(field,r,c,half):
    a=field[r,c];need(np.isfinite(a).all() or np.isnan(a).all(),'PARTIAL_FIELD')
    if np.isnan(a).all():return None
    x=c*6;z=12282-r*6;v=[(x,a[0],z),(x+6,a[1],z),(x+6,a[3],z-6),(x,a[2],z-6)]
    return [v[i] for i in ((0,1,2) if half==0 else (0,2,3))]

def geos_positive(poly,fn):
    if poly.is_empty or poly.area==0:return Polygon()
    x0,z0,x1,z1=poly.bounds
    # Construct the half-plane within a containing rectangle, then let GEOS
    # perform the intersection. The consumer never calls this path.
    q=clip([(x0-1,z0-1),(x1+1,z0-1),(x1+1,z1+1),(x0-1,z1+1)],fn)
    return poly.intersection(Polygon(q)) if len(q)>=3 else Polygon()

def metrics(poly,b,h,w,exact=False):
    coords=poly if exact else list(poly.exterior.coords)[:-1]
    if exact:
        positive=lambda p,fn:clip(p,fn);size=area;vertices=lambda p:p
    else:
        positive=geos_positive;size=lambda p:p.area;vertices=lambda p:list(p.exterior.coords)[:-1]
    dh=lambda p:b(p)-h(p)
    hs=[dh(p) for p in coords];hp=positive(poly,dh)
    sea=F(3,4) if exact else .75
    branches=[(poly,lambda p:b(p)-sea)]
    if w is not None:
        high=positive(poly,lambda p:w(p)-sea);low=positive(poly,lambda p:sea-w(p))
        # If water equals sea throughout, one branch only (avoid double area).
        if all(w(p)==sea for p in coords):branches=[(poly,lambda p:b(p)-sea)]
        else:branches=[(high,lambda p:b(p)-w(p)),(low,lambda p:b(p)-sea)]
    ws=[];wp=F(0) if exact else 0.
    for p,fn in branches:
        if size(p)==0:continue
        ws.extend(fn(v) for v in vertices(p));wp+=size(positive(p,fn))
    need(ws,'WATER_DOMAIN')
    # Equality-only facets have zero strictly-positive area.
    ha=(size(hp) if max(hs)>0 else 0)
    if max(ws)<=0:wp=0
    return [min(hs),max(hs),ha,min(ws),max(ws),wp]

def face_parts(q,h,field,exact=False):
    xs=q[:,0];zs=q[:,2];qpoly=[(frac(x),frac(z)) for x,z in zip(xs,zs)] if exact else Polygon(q[:,[0,2]])
    need((area(qpoly) if exact else qpoly.area)>0,'DEGENERATE')
    for z in range(math.floor(min(zs)),math.ceil(max(zs))):
        for x in range(math.floor(min(xs)),math.ceil(max(xs))):
            if exact:
                hit=qpoly
                for fn in (lambda p:p[0]-x,lambda p:x+1-p[0],lambda p:p[1]-z,lambda p:z+1-p[1]):hit=clip(hit,fn)
                if area(hit)==0:continue
            else:
                hit=qpoly.intersection(box(x,z,x+1,z+1))
                if hit.area==0:continue
            c=x//6;r=(12281-z)//6
            need(0<=r<h.shape[0]-1 and 0<=c<h.shape[1]-1,'TERRAIN_RANGE')
            for half in (0,1):
                tq=terrain_triangle(h,r,c,half);v=[(F(p[0]),F(p[2])) for p in tq]
                part=clip_triangle(hit,v) if exact else hit.intersection(Polygon(v))
                if (area(part) if exact else part.area)==0:continue
                wq=field_triangle(field,r,c,half)
                yield (x,z,r,c,half),part,plane(tq,exact),plane(wq,exact) if wq else None

def produce(cap,h,field,paint):
    classes={(r[0],r[1]):r[-1] for r in paint['pixels']};rows=[]
    for fi,(old,new) in enumerate(zip(cap['before'],cap['after'])):
        b0,b1=plane(old),plane(new)
        for key,part,hp,wp in face_parts(old,h,field):
            rows.append({'key':[int(cap['face_ids'][fi]),*key],'class':classes[key[:2]],'area':part.area,'before':metrics(part,b0,hp,wp),'after':metrics(part,b1,hp,wp)})
    return {'id':cap['id'],'category':cap['category'],'metric_columns':['min_B_minus_H','max_B_minus_H','area_B_gt_H','min_B_minus_W','max_B_minus_W','area_B_gt_W'],'records':rows}

def close(a,b,why):need(type(a) in (float,int) and math.isfinite(a) and abs(a-float(b))<=1e-7,why)

def consume(cap,h,field,paint,product,overlay=None):
    need(product['id']==cap['id'] and product['category']==cap['category'],'CAP_IDENTITY')
    need(product['metric_columns']==['min_B_minus_H','max_B_minus_H','area_B_gt_H','min_B_minus_W','max_B_minus_W','area_B_gt_W'],'METRICS')
    classes={(r[0],r[1]):r[-1] for r in paint['pixels']};records=iter(product['records']);count=0;total=F(0);summary={}
    for fi,(old,new) in enumerate(zip(cap['before'],cap['after'])):
        b0,b1=plane(old,True),plane(new,True);covered=F(0)
        for key,part,hp,wp in face_parts(old,h,field,True):
            wanted=[int(cap['face_ids'][fi]),*key];a=next(records,None);need(a is not None and set(a)=={'key','class','area','before','after'} and a['key']==wanted and all(type(x) is int for x in a['key']),'PART_IDENTITY')
            cl=classes[key[:2]];need(type(a['class']) is int and a['class']==cl,'PAINT_CLASS');size=area(part);close(a['area'],size,'AREA');covered+=size;total+=size;count+=1
            group=summary.setdefault(str(overlay[key[:2]] if overlay is not None else cl),{'area':F(0),'before':None,'after':None});group['area']+=size
            for arm,b in (('before',b0),('after',b1)):
                values=metrics(part,b,hp,wp,True);need(len(a[arm])==6,'METRIC_LENGTH')
                for got,want in zip(a[arm],values):close(got,want,'VALUE_'+arm)
                if group[arm] is None:group[arm]=values.copy()
                else:
                    g=group[arm]
                    for ix in (0,3):g[ix]=min(g[ix],values[ix])
                    for ix in (1,4):g[ix]=max(g[ix],values[ix])
                    for ix in (2,5):g[ix]+=values[ix]
        need(covered==area([(frac(p[0]),frac(p[2])) for p in old]),'FULL_FACE_COVERAGE')
    need(next(records,None) is None,'EXTRA_PART')
    # Area is the complete face measure, not the union of a possibly folded cap.
    return {'id':cap['id'],'category':cap['category'],'faces':len(cap['before']),'parts':count,'face_area_m2':float(total),'by_paint_class':{k:{'area_m2':float(v['area']),'before':[float(x) for x in v['before']],'after':[float(x) for x in v['after']]} for k,v in summary.items()}}
