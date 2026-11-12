from fractions import Fraction as F
import math
import numpy as np
from common import need

def point(p):return tuple(x if isinstance(x,F) else F(float(x)) for x in p)
def packed(x):return [x.numerator,x.denominator]
def unpacked(x):return F(*x)
def packed_point(p):return [packed(x) for x in p]
def unpack_point(p):return tuple(unpacked(x) for x in p)
def at(a,b,t):return tuple(x+t*(y-x) for x,y in zip(a,b))

def boundary(data):
    edges={}
    for i,triangle in enumerate(data['bed'][:,:3]):
        for slot in range(3):
            a,b=tuple(triangle[slot]),tuple(triangle[(slot+1)%3]);need(a!=b,'ZERO_EDGE')
            key=tuple(sorted((a,b)));edges.setdefault(key,[]).append((i,slot))
    need(all(len(v)<=2 for v in edges.values()),'NONMANIFOLD_BED')
    out=[]
    for (a,b),hits in sorted(edges.items()):
        if len(hits)!=1:continue
        i,slot=hits[0];face=int(data['bed_source_ids'][i,0]);category=str(data['source_category'][i])
        out.append({'id':f'{face}:{slot}','array_face':i,'face':face,'slot':slot,'category':category,'a':list(a),'b':list(b)})
    need(len({e['id'] for e in out})==len(out),'BOUNDARY_IDS')
    return out

def cuts(a,b):
    result={F(0),F(1)}
    for x,y in ((a[0],b[0]),(a[2],b[2]),(a[0]+a[2],b[0]+b[2])):
        if x==y:continue
        for k in range(math.ceil(min(x,y)/6),math.floor(max(x,y)/6)+1):
            t=(6*k-x)/(y-x)
            if 0<t<1:result.add(t)
    return sorted(result)

def grid_faces(p,n=2048):
    r=F(n-1)-p[2]/6;c=p[0]/6
    rs=[math.floor(r)];cs=[math.floor(c)]
    if r.denominator==1:rs.append(int(r)-1)
    if c.denominator==1:cs.append(int(c)-1)
    faces=[]
    for row in sorted(rs):
        for col in sorted(cs):
            if not (0<=row<n-1 and 0<=col<n-1):continue
            u=c-col;v=r-row
            if u>=v:faces.append((row,col,0))
            if u<=v:faces.append((row,col,1))
    need(bool(faces),'OUTSIDE_GRID');return faces

def weights(p,row,col,t,n=2048):
    u=p[0]/6-col;v=F(n-1)-p[2]/6-row
    return ([1-u,u-v,v],[(0,0,0),(0,1,1),(1,1,3)]) if t==0 else ([1-v,v-u,u],[(0,0,0),(1,0,2),(1,1,3)])

def grid_value(p,face,h,fp):
    row,col,t=face;w,off=weights(p,row,col,t,len(h));pond=bool(np.isfinite(fp['plane'][row,col]))
    height=sum(q*F(float(h[row+dr,col+dc])) for q,(dr,dc,k) in zip(w,off))
    water=sum(q*(F(float(fp['field'][row,col,k])) if pond else F(3,4)) for q,(dr,dc,k) in zip(w,off))
    return height,water,pond

def grid_profile(edge,h,fp):
    a,b=point(edge['a']),point(edge['b']);ts=cuts(a,b);out=[]
    for left,right in zip(ts,ts[1:]):
        faces=grid_faces(at(a,b,(left+right)/2),len(h));surfaces=[];heights=[]
        for face in faces:
            start=grid_value(at(a,b,left),face,h,fp);end=grid_value(at(a,b,right),face,h,fp)
            heights.append([start[0],end[0]])
            surfaces.append({'cell':list(face),'pond':start[2],'water':[packed(start[1]),packed(end[1])]})
        need(all(v==heights[0] for v in heights),'TERRAIN_DISCONTINUITY')
        bh=[at(a,b,left)[1]-heights[0][0],at(a,b,right)[1]-heights[0][1]]
        out.append({'t':[packed(left),packed(right)],'terrain':[packed(x) for x in heights[0]],'b_minus_h':[packed(x) for x in bh],'nominal_water':surfaces})
    return out

def triangle_plane(tri):
    a,b,c=map(point,tri);dx1,dz1=b[0]-a[0],b[2]-a[2];dx2,dz2=c[0]-a[0],c[2]-a[2]
    det=dx1*dz2-dx2*dz1
    if not det:return None
    px=((b[1]-a[1])*dz2-(c[1]-a[1])*dz1)/det
    pz=(dx1*(c[1]-a[1])-dx2*(b[1]-a[1]))/det
    return px,pz,a[1]-px*a[0]-pz*a[2]

def surface_overlap(edge,tri):
    a,b=point(edge['a']),point(edge['b']);t=tuple(map(point,tri));plane=triangle_plane(tri)
    if plane is None:return None
    orient=(t[1][0]-t[0][0])*(t[2][2]-t[0][2])-(t[1][2]-t[0][2])*(t[2][0]-t[0][0]);sign=1 if orient>0 else -1
    lo,hi=F(0),F(1)
    for p,q in zip(t,t[1:]+t[:1]):
        def side(x):return sign*((q[0]-p[0])*(x[2]-p[2])-(q[2]-p[2])*(x[0]-p[0]))
        u,v=side(a),side(b);delta=v-u
        if not delta:
            if u<0:return None
        elif delta>0:lo=max(lo,-u/delta)
        else:hi=min(hi,-u/delta)
    if hi<lo:return None
    heights=[plane[0]*p[0]+plane[1]*p[2]+plane[2] for p in (at(a,b,lo),at(a,b,hi))]
    differences=[at(a,b,v)[1]-h for v,h in zip((lo,hi),heights)]
    return {'t':[packed(lo),packed(hi)],'surface_y':[packed(x) for x in heights],'b_minus_surface':[packed(x) for x in differences],
      'positive_length':hi>lo,'same_height_all_along':all(x==0 for x in differences) and hi>lo}

def other_profiles(edge,chunks,target_row):
    out=[];a=np.array(edge['a']);b=np.array(edge['b']);lo=np.minimum(a,b)[[0,2]];hi=np.maximum(a,b)[[0,2]]
    for chunk in chunks:
        roles=chunk['role'];allowed=(roles==2)|((roles==1)&(chunk['row']!=target_row))
        indices=np.flatnonzero(allowed)
        if not len(indices):continue
        v=chunk['vertices'][indices];need(np.all(chunk['n'][indices]==3),'NONTRI_WATER_BED')
        p=v[:,:3][:,:,[0,2]];mask=np.all(p.max(1)>=lo,axis=1)&np.all(p.min(1)<=hi,axis=1)
        for i in indices[mask]:
            hit=surface_overlap(edge,chunk['vertices'][i,:3])
            if hit is not None:out.append({'instance':chunk['id'],'model':chunk['model'],'kind':chunk['kind'],'face':int(chunk['face'][i]),'role':'water' if roles[i]==2 else 'other_bed',**hit})
    return out

def proposed_probe(edge,profile,data,h,fp):
    candidates=[]
    for part in profile:
        gap=sum(unpacked(x) for x in part['b_minus_h'])/2
        if gap>0:candidates.append((gap,sum(unpacked(x) for x in part['t'])/2))
    if not candidates:return None
    gap,t=max(candidates);a,b=point(edge['a']),point(edge['b']);tri=tuple(map(point,data['bed'][edge['array_face'],:3]));mid=at(a,b,t)
    center=tuple(sum(p[k] for p in tri)/3 for k in range(3));target=tuple(F(19,20)*mid[k]+F(1,20)*center[k] for k in range(3))
    dx,dz=b[0]-a[0],b[2]-a[2];normal=np.array([float(dz),-float(dx)]);normal/=np.linalg.norm(normal)
    if normal @ np.array([float(center[0]-mid[0]),float(center[2]-mid[2])])>0:normal=-normal
    origin=(target[0]+F(float(2*normal[0])),target[1]+F(1,2),target[2]+F(float(2*normal[1])))
    terrain=grid_value(target,grid_faces(target,len(h))[0],h,fp)[0];observer_h=grid_value(origin,grid_faces(origin,len(h))[0],h,fp)[0]
    waters=[grid_value(target,face,h,fp)[1] for face in grid_faces(target,len(h))]
    return {'t':packed(t),'target':packed_point(target),'origin':packed_point(origin),'target_above_source_terrain':packed(target[1]-terrain),
      'observer_above_source_terrain':packed(origin[1]-observer_h),'target_minus_nominal_water':[packed(target[1]-w) for w in waters]}
