from fractions import Fraction as F
import numpy as np
from inputs import need

def pack(x):return [x.numerator,x.denominator]
def unpack(x):return F(*x)
def point(p):return tuple(F(float(x)) for x in p)
def minus(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def normal(tri,sign):
    a,b,c=map(point,tri);u,v=minus(b,a),minus(c,a)
    return tuple(sign*x for x in (u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]))

def select(chunk,origin):
    v=chunk['vertices'];points=v[np.arange(4)<chunk['n'][:,None]];normals=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);length=np.linalg.norm(normals,axis=1)
    best=None;o=np.asarray(list(map(float,origin)))
    for start in range(0,len(v),64):
        for sign in (-1,1):
            n=sign*normals[start:start+64];denom=length[start:start+64]
            margin=np.where(denom>0,(n@o-(n@points.T).max(1))/np.maximum(denom,1e-300),-np.inf)
            j=int(np.argmax(margin));candidate=(float(margin[j]),start+j,sign)
            if best is None or candidate>best:best=candidate
    need(best is not None and np.isfinite(best[0]),'NO_NORMAL_CANDIDATE')
    return best[1],best[2]

def prove(vertices,origin,tri,face,sign):
    need(sign in (-1,1),'SIGN');n=normal(tri,sign);norm2=dot(n,n);need(norm2>0,'ZERO_NORMAL')
    ids=[tuple(v['id']) for v in vertices];need(len(ids)==len(set(ids)),'DUPLICATE_VERTEX')
    values=[dot(n,point(v['point'])) for v in vertices];bound=max(values);at_origin=dot(n,origin);gap=at_origin-bound
    separated=gap>0 and gap*gap>norm2*F(1,10**16)
    return {'face':face,'sign':sign,'normal':[pack(x) for x in n],'norm2':pack(norm2),'support':pack(bound),
      'support_vertices':[v['id'] for v,x in zip(vertices,values) if x==bound],'origin_projection':pack(at_origin),
      'gap':pack(gap),'squared_distance':pack(gap*gap/norm2),'numerical_guard_m':[1,100000000],
      'separated':separated,'vertex_ids':[v['id'] for v in vertices]}
