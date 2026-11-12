"""Exact full-face maximum; clipping producer and edge-intersection consumer."""
from fractions import Fraction as F
from functools import cmp_to_key
import math
from core import need,MARGIN,packed

def sub(a,b):return (a[0]-b[0],a[1]-b[1])
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def polygon(tri):return [(F(float(p[0])),F(float(p[2]))) for p in tri]
def area(p):return abs(sum(cross(a,b) for a,b in zip(p,p[1:]+p[:1])))/2 if len(p)>2 else F(0)
def inside(p,tri):
    v=[cross(sub(b,a),sub(p,a)) for a,b in zip(tri,tri[1:]+tri[:1])]
    return min(v)>=0 or max(v)<=0
def clipping(a,b):
    sign=1 if cross(sub(b[1],b[0]),sub(b[2],b[0]))>0 else -1
    for u,v in zip(b,b[1:]+b[:1]):
        out=[]
        if not a:return out
        p=a[-1];d=sign*cross(sub(v,u),sub(p,u))
        for q in a:
            e=sign*cross(sub(v,u),sub(q,u))
            if (d<0)!=(e<0):
                t=d/(d-e);out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
            if e>=0:out.append(q)
            p,d=q,e
        a=out
    return a
def intersections(a,b):
    points={p for p in a if inside(p,b)}|{p for p in b if inside(p,a)}
    for p,q in zip(a,a[1:]+a[:1]):
        for r,s in zip(b,b[1:]+b[:1]):
            u,v,w=sub(q,p),sub(s,r),sub(r,p);den=cross(u,v)
            if not den:continue
            t=cross(w,v)/den;k=cross(w,u)/den
            if 0<=t<=1 and 0<=k<=1:points.add((p[0]+t*u[0],p[1]+t*u[1]))
    if len(points)<3:return []
    center=(sum(p[0] for p in points)/len(points),sum(p[1] for p in points)/len(points))
    def compare(a,b):
        u,v=sub(a,center),sub(b,center)
        h=lambda p:0 if (p[1]>0 or p[1]==0 and p[0]>=0) else 1
        if h(u)!=h(v):return h(u)-h(v)
        x=cross(u,v)
        return -1 if x>0 else 1 if x<0 else 0
    return sorted(points,key=cmp_to_key(compare))
def plane(tri,independent=False):
    a,b,c=[tuple(F(float(v)) for v in p) for p in tri]
    if independent:
        ux,uy,uz=[b[i]-a[i] for i in range(3)];vx,vy,vz=[c[i]-a[i] for i in range(3)]
        nx,ny,nz=uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx;need(ny!=0,'VERTICAL_FACE')
        return lambda p:a[1]-(nx*(p[0]-a[0])+nz*(p[1]-a[2]))/ny
    u=(b[0]-a[0],b[2]-a[2]);v=(c[0]-a[0],c[2]-a[2]);den=cross(u,v);need(den!=0,'VERTICAL_FACE')
    def at(p):
        w=(p[0]-a[0],p[1]-a[2]);return a[1]+cross(w,v)/den*(b[1]-a[1])+cross(u,w)/den*(c[1]-a[1])
    return at
def triangles(h,r,c):
    x=c*6;z=12282-r*6;p=[(x,h[r,c],z),(x+6,h[r,c+1],z),(x+6,h[r+1,c+1],z-6),(x,h[r+1,c],z-6)]
    return [[p[i] for i in t] for t in ((0,1,2),(0,2,3),(0,1,3),(1,2,3))]
def face_measure(tri,h,independent=False):
    p=polygon(tri);expected=area(p);need(expected>0,'DEGENERATE_FACE');bp=plane(tri,independent);totals=[F(0),F(0)];high=None;parts=0;cells=set()
    xs=[v[0] for v in p];zs=[v[1] for v in p]
    need(min(xs)>=0 and max(xs)<=6*(h.shape[1]-1) and max(zs)<=12282 and min(zs)>=12282-6*(h.shape[0]-1),'CELL_RANGE')
    for r in range(math.floor((12282-max(zs))/6),min(h.shape[0]-2,math.floor((12282-min(zs))/6))+1):
        for c in range(math.floor(min(xs)/6),min(h.shape[1]-2,math.floor(max(xs)/6))+1):
            need(0<=r<h.shape[0]-1 and 0<=c<h.shape[1]-1,'CELL_RANGE')
            for i,t in enumerate(triangles(h,r,c)):
                hit=(intersections if independent else clipping)(p,polygon(t));size=area(hit)
                if not size:continue
                hp=plane(t,independent);v=max(bp(q)-hp(q) for q in hit);high=v if high is None else max(v,high);totals[i//2]+=size;parts+=1;cells.add((r,c))
    need(totals==[expected,expected] and high is not None,'FULL_AREA_COVERAGE')
    return high,expected,parts,cells
def recipe(caps,h,independent=False):
    moves={};records=[]
    for cap in caps:
        faces=[]
        for row,fi,tri in zip(cap['rows'],cap['face_ids'],cap['faces']):
            high,size,count,cells=face_measure(tri,h,independent);steps=0
            if high>0:
                x=(high+MARGIN)*512;steps=(x.numerator+x.denominator-1)//x.denominator
                for p in tri:
                    key=tuple(float(v) for v in p);moves[key]=max(moves.get(key,0),steps)
            faces.append({'row':int(row),'face':int(fi),'before_max':packed(high),'area':packed(size),'parts':count,'cells':[list(c) for c in sorted(cells)],'steps':steps})
        records.append({'id':cap['id'],'category':cap['category'],'faces':faces})
    return moves,records
