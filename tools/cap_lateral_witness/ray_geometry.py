"""Two exact segment/triangle predicates on binary source coordinates."""
from fractions import Fraction as F
import itertools,math
import numpy as np

def need(ok,why):
    if not ok:raise ValueError(why)
def frac(x):return x if isinstance(x,F) else F.from_float(float(x))
def point(q):return tuple(frac(v) for v in q)
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def add(a,d,t):return tuple(x+t*y for x,y in zip(a,d))
def packed(x):return [x.numerator,x.denominator]
def unpacked(x):
    need(isinstance(x,list) and len(x)==2 and all(type(v) is int for v in x) and x[1]>0,'RATIONAL')
    r=F(*x);need(packed(r)==x,'NONCANONICAL_RATIONAL');return r
def pack_point(q):return [packed(v) for v in q]
def unpack_point(q):need(len(q)==3,'POINT');return tuple(unpacked(v) for v in q)

def plane_halfspaces(origin,target,tri):
    """Mechanism from bed_boundary/rays.py: plane then three edge halfspaces."""
    a,b,c=map(point,tri);d=sub(target,origin);n=cross(sub(b,a),sub(c,a))
    if not any(n):return 'DEGENERATE_POTENTIAL',None
    offset=dot(n,sub(origin,a));den=dot(n,d)
    if den:
        t=-offset/den
        if not 0<=t<=1:return None,None
        q=add(origin,d,t)
        hit=all(dot(cross(sub(y,x),sub(q,x)),n)>=0 for x,y in ((a,b),(b,c),(c,a)))
        return ('POINT',(t,t)) if hit else (None,None)
    if offset:return None,None
    lo,hi=F(0),F(1)
    for x,y in ((a,b),(b,c),(c,a)):
        normal=cross(n,sub(y,x));v=dot(normal,sub(origin,x));s=dot(normal,d)
        if s>0:lo=max(lo,-v/s)
        elif s<0:hi=min(hi,-v/s)
        elif v<0:return None,None
        if lo>hi:return None,None
    return 'COPLANAR',(lo,hi)

def barycentric_segment(origin,target,tri):
    """Independent Moller–Trumbore; coplanarity clipped in a dropped-axis plane."""
    a,b,c=map(point,tri);edge1=sub(b,a);edge2=sub(c,a);d=sub(target,origin);normal=cross(edge1,edge2)
    if not any(normal):return 'DEGENERATE_POTENTIAL',None
    p=cross(d,edge2);det=dot(edge1,p);s=sub(origin,a)
    if det:
        u=dot(s,p)/det;q=cross(s,edge1);v=dot(d,q)/det;t=dot(edge2,q)/det
        return ('POINT',(t,t)) if 0<=u and 0<=v and u+v<=1 and 0<=t<=1 else (None,None)
    if dot(normal,s):return None,None
    drop=max(range(3),key=lambda i:abs(normal[i]));axes=[i for i in range(3) if i!=drop]
    vertices=[tuple(v[i] for i in axes) for v in (a,b,c)];o=tuple(origin[i] for i in axes);end=tuple(target[i] for i in axes)
    area=sum(x[0]*y[1]-x[1]*y[0] for x,y in zip(vertices,vertices[1:]+vertices[:1]));sign=1 if area>0 else -1
    left,right=F(0),F(1)
    for x,y in zip(vertices,vertices[1:]+vertices[:1]):
        side=lambda v:sign*((y[0]-x[0])*(v[1]-x[1])-(y[1]-x[1])*(v[0]-x[0]))
        p0,p1=side(o),side(end)
        if p0<0 and p1<0:return None,None
        if p0<0:left=max(left,p0/(p0-p1))
        elif p1<0:right=min(right,p0/(p0-p1))
        if left>right:return None,None
    return 'COPLANAR',(left,right)

def candidate_faces(vertices,origin,target,independent=False):
    lo=np.nextafter(np.minimum(list(map(float,origin)),list(map(float,target))),-np.inf)
    hi=np.nextafter(np.maximum(list(map(float,origin)),list(map(float,target))),np.inf)
    if independent:
        mask=np.ones(len(vertices),bool)
        for axis in range(3):
            mask &= (vertices[:,0,axis]>=lo[axis])|(vertices[:,1,axis]>=lo[axis])|(vertices[:,2,axis]>=lo[axis])
            mask &= (vertices[:,0,axis]<=hi[axis])|(vertices[:,1,axis]<=hi[axis])|(vertices[:,2,axis]<=hi[axis])
    else:mask=np.all(vertices.max(1)>=lo,axis=1)&np.all(vertices.min(1)<=hi,axis=1)
    return np.flatnonzero(mask).tolist()

def terrain_cell(h,r,c):
    need(0<=r<h.shape[0]-1 and 0<=c<h.shape[1]-1,'TERRAIN_RANGE');x=c*6;z=12282-r*6
    return np.asarray([[x,h[r,c],z],[x+6,h[r,c+1],z],[x+6,h[r+1,c+1],z-6],[x,h[r+1,c],z-6]],float)
TRIANGLES=((0,1,2),(0,2,3),(0,1,3),(1,2,3))

def height_values(h,x,z):
    c=math.floor(x/6);r=math.floor((12282-z)/6);vertices=terrain_cell(h,r,c);values=[]
    for indices in TRIANGLES:
        a,b,d=[point(vertices[i]) for i in indices];ab=sub(b,a);ad=sub(d,a);px=x-a[0];pz=z-a[2];den=ab[0]*ad[2]-ab[2]*ad[0]
        u=(px*ad[2]-pz*ad[0])/den;v=(ab[0]*pz-ab[2]*px)/den
        if u>=0 and v>=0 and u+v<=1:values.append(a[1]+u*ab[1]+v*ad[1])
    need(len(values)>=2,'TERRAIN_DIAGONALS');return sorted(set(values))

def terrain_triangles(h,origin,target):
    xs=[origin[0],target[0]];zs=[origin[2],target[2]];out=[];keys=[]
    # Include neighbouring cells on exact grid-line boundaries.
    c0=max(0,math.floor(min(xs)/6)-1);c1=min(h.shape[1]-2,math.floor(max(xs)/6))
    r0=max(0,math.floor((12282-max(zs))/6)-1);r1=min(h.shape[0]-2,math.floor((12282-min(zs))/6))
    for r in range(r0,r1+1):
        for c in range(c0,c1+1):
            v=terrain_cell(h,r,c)
            for i,tri in enumerate(TRIANGLES):out.append(v[list(tri)]);keys.append([r,c,i])
    return np.asarray(out),keys

def inspect_mesh(origin,target,triangles,keys,target_identity=None,independent=False):
    need(triangles.ndim==3 and triangles.shape[1:]==(3,3) and len(keys)==len(triangles) and np.isfinite(triangles).all(),'MESH_INPUT')
    fn=barycentric_segment if independent else plane_halfspaces;hits=[];endpoint=[]
    for ix in candidate_faces(triangles,origin,target,independent):
        kind,interval=fn(origin,target,triangles[ix])
        if kind is None:continue
        key=keys[ix]
        # Only the exact destination endpoint of its own Visual face is exempt.
        row={'key':key,'kind':kind,'interval':None if interval is None else [packed(t) for t in interval]}
        if target_identity is not None and key[:4]==target_identity and interval==(F(1),F(1)):endpoint.append(row)
        else:hits.append(row)
    return {'hits':hits,'own_endpoint':endpoint}
