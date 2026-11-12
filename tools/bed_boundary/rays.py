"""Conservative SOURCE segment test. Convex quads may overblock, never certify rendering."""
from fractions import Fraction as F
import itertools
import numpy as np
from profiles import point,unpack_point,unpacked,packed,grid_profile,surface_overlap

def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def add(a,b,t):return tuple(x+t*y for x,y in zip(a,b))

def keep_interval(interval,value,slope):
    lo,hi=interval
    if slope>0:lo=max(lo,-value/slope)
    elif slope<0:hi=min(hi,-value/slope)
    elif value<0:return None
    return (lo,hi) if lo<=hi else None

def triangle_interval(o,d,tri):
    a,b,c=tri;n=cross(sub(b,a),sub(c,a))
    if not any(n):return None
    offset=dot(n,sub(o,a));den=dot(n,d)
    if den:
        t=-offset/den
        if not 0<=t<=1:return None
        q=add(o,d,t)
        return (t,t) if all(dot(cross(sub(y,x),sub(q,x)),n)>=0 for x,y in ((a,b),(b,c),(c,a))) else None
    if offset:return None
    interval=(F(0),F(1))
    for x,y in ((a,b),(b,c),(c,a)):
        normal=cross(n,sub(y,x));interval=keep_interval(interval,dot(normal,sub(o,x)),dot(normal,d))
        if interval is None:return None
    return interval

def hull_interval(o,target,vertices):
    vertices=list(dict.fromkeys(map(point,vertices)));d=sub(target,o)
    if len(vertices)<3:return 'DEGENERATE_POTENTIAL',None
    if len(vertices)==3:
        if not any(cross(sub(vertices[1],vertices[0]),sub(vertices[2],vertices[0]))):return 'DEGENERATE_POTENTIAL',None
        interval=triangle_interval(o,d,vertices)
        return ('TRIANGLE',interval) if interval is not None else (None,None)
    a,b,c,e=vertices;volume=dot(cross(sub(b,a),sub(c,a)),sub(e,a))
    if volume:
        interval=(F(0),F(1))
        for opposite in range(4):
            i,j,k=[q for q in range(4) if q!=opposite];x,y,z=vertices[i],vertices[j],vertices[k]
            n=cross(sub(y,x),sub(z,x));sign=1 if dot(n,sub(vertices[opposite],x))>0 else -1
            interval=keep_interval(interval,sign*dot(n,sub(o,x)),sign*dot(n,d))
            if interval is None:return None,None
        return 'QUAD_CONVEX_HULL',interval
    hits=[];nondegenerate=False
    for indices in itertools.combinations(range(4),3):
        tri=[vertices[i] for i in indices]
        if any(cross(sub(tri[1],tri[0]),sub(tri[2],tri[0]))):nondegenerate=True
        hit=triangle_interval(o,d,tri)
        if hit is not None:hits.append(hit)
    if not nondegenerate:return 'DEGENERATE_POTENTIAL',None
    return ('PLANAR_QUAD_CONVEX_HULL',(min(x[0] for x in hits),max(x[1] for x in hits))) if hits else (None,None)

def separated_with_margin(o,target,vertices,margin=F(1,100000000)):
    """SAT certificate against convex hull; >1e-8 m bounds placement rounding."""
    vertices=list(map(point,vertices));d=sub(target,o);axes=[]
    for i,j,k in itertools.combinations(range(len(vertices)),3):axes.append(cross(sub(vertices[j],vertices[i]),sub(vertices[k],vertices[i])))
    normals=axes.copy()
    for n in normals:
        for a,b in itertools.combinations(vertices,2):axes.append(cross(n,sub(b,a)))
    for a,b in itertools.combinations(vertices,2):axes.append(cross(d,sub(b,a)))
    for axis in axes:
        norm2=dot(axis,axis)
        if not norm2:continue
        q=[dot(axis,v) for v in vertices];p=[dot(axis,o),dot(axis,target)]
        gap=max(min(p)-max(q),min(q)-max(p))
        if gap>0 and gap*gap>margin*margin*norm2:return True
    return False

def geometry_bounds(chunk):
    v=chunk['vertices'];n=chunk['n'];lo=v[:,:3].min(1);hi=v[:,:3].max(1);quads=n==4
    lo[quads]=np.minimum(lo[quads],v[quads,3]);hi[quads]=np.maximum(hi[quads],v[quads,3]);return lo,hi

def prepare(chunks):
    return [(chunk,*geometry_bounds(chunk)) for chunk in chunks]

def inspect(probe,edge,prepared,target_row,h,fp,hit_function=hull_interval):
    o=unpack_point(probe['origin']);target=unpack_point(probe['target']);lo=np.minimum(list(map(float,o)),list(map(float,target)))-1e-8;hi=np.maximum(list(map(float,o)),list(map(float,target)))+1e-8
    hits=[];origin_boxes=[];water=[]
    for chunk,low,high in prepared:
        # Enclosing model boxes only restrict the conservative witness claim.
        if np.any(chunk['role']!=2) and np.all(np.array(list(map(float,o)))>=low.min(0)-1e-8) and np.all(np.array(list(map(float,o)))<=high.max(0)+1e-8):origin_boxes.append(chunk['id'])
        candidates=np.flatnonzero(np.all(high>=lo,axis=1)&np.all(low<=hi,axis=1))
        for i in candidates:
            face=int(chunk['face'][i])
            if chunk['row']==target_row and face==edge['face']:continue
            kind,interval=hit_function(o,target,chunk['vertices'][i,:int(chunk['n'][i])])
            if kind is None and not separated_with_margin(o,target,chunk['vertices'][i,:int(chunk['n'][i])]):kind='NUMERIC_CONTACT_POTENTIAL'
            if kind:hits.append({'instance':chunk['id'],'model':chunk['model'],'face':face,'kind':kind,
              'interval':None if interval is None else [packed(x) for x in interval]})
        p=np.array([float(target[0]),float(target[2])]);indices=np.flatnonzero((chunk['role']==2)&np.all(high[:,[0,2]]>=p-1e-8,axis=1)&np.all(low[:,[0,2]]<=p+1e-8,axis=1))
        for i in indices:
            row=surface_overlap({'a':target,'b':target},chunk['vertices'][i,:3])
            if row is not None:water.append({'instance':chunk['id'],'face':int(chunk['face'][i]),'target_minus_water':row['b_minus_surface'][0]})
    ground=grid_profile({'a':o,'b':target},h,fp)
    terrain_blocked=any(unpacked(v)<=0 for part in ground for v in part['b_minus_h'])
    nominal_blocked=any(min(at_y-water_y for at_y,water_y in zip(
      [o[1]+unpacked(t)*(target[1]-o[1]) for t in part['t']],
      [unpacked(x) for x in s['water']]))<=0 for part in ground for s in part['nominal_water'])
    water_at_or_above=any(unpacked(w['target_minus_water'])<=0 for w in water)
    free=not hits and not origin_boxes and not terrain_blocked and not nominal_blocked and not water_at_or_above
    return {'hits':hits,'origin_inside_conservative_model_boxes':sorted(set(origin_boxes)),'water_at_target':water,
      'source_terrain_blocks':terrain_blocked,'source_nominal_water_blocks':nominal_blocked,'visual_water_at_or_above_target':water_at_or_above,
      'status':'CONSERVATIVE_SOURCE_SEGMENT_FREE' if free else 'BLOCKED_OR_INCONCLUSIVE_SOURCE_SEGMENT',
      'render_visibility_certified':False,'native_water_volume_certified':False}
