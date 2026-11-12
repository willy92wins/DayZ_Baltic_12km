"""SOURCE projection only; GEOS is shared with the consumer for area predicates."""
import numpy as np
from shapely.geometry import Polygon,LineString,box

TRI=((0,1,3),(0,2,3));OFF=((0,0),(0,1),(1,0),(1,1))

def wet_polygon(xz,d):
    """Clip affine W-H>0; boundaries retained as closure, zero area discarded."""
    out=[]
    for i in range(3):
        a=np.asarray(xz[i],float);b=np.asarray(xz[(i+1)%3],float)
        u=float(d[i]);v=float(d[(i+1)%3])
        if u>0:out.append(a)
        if (u>0)!=(v>0):out.append(a+(b-a)*u/(u-v))
    if len(out)<3:return Polygon()
    p=Polygon(out)
    return p if p.area>0 else Polygon()

def window_faces(s,h,plane,field):
    rr=[x[0] for x in s['vertices']];cc=[x[1] for x in s['vertices']]
    r0=max(0,min(rr)-6);r1=min(2047,max(rr)+6)
    c0=max(0,min(cc)-6);c1=min(2047,max(cc)+6)
    faces=[]
    for r in range(r0,r1):
        for c in range(c0,c1):
            xz=np.array([[6*(c+dc),12282-6*(r+dr)] for dr,dc in OFF],float)
            heights=np.array([h[r+dr,c+dc] for dr,dc in OFF])
            water=field[r,c] if np.isfinite(plane[r,c]) else np.full(4,.75)
            if not np.isfinite(water).all():raise ValueError('WATER_FINITE')
            for t,idx in enumerate(TRI):
                g=wet_polygon(xz[list(idx)],(water-heights)[list(idx)])
                if not g.is_empty:faces.append((f'{r}:{c}:{t}',g))
    return [6*c0,12282-6*r1,6*c1,12282-6*r0],faces

def face_edge_contacts(ids,h,plane,field):
    """Topological adjacency from shared source edges, without geometric welding."""
    keys={};contacts=[]
    for fid in ids:
        r,c,t=map(int,fid.split(':'));corners=TRI[t]
        water=field[r,c] if np.isfinite(plane[r,c]) else np.full(4,.75)
        for a,b in zip(corners,corners[1:]+corners[:1]):
            va=(r+OFF[a][0],c+OFF[a][1]);vb=(r+OFF[b][0],c+OFF[b][1])
            da=float(water[a]-h[va]);db=float(water[b]-h[vb])
            if va>vb:va,vb,da,db=vb,va,db,da
            if max(da,db)<=0:continue
            interval=(0.,1.) if min(da,db)>=0 else ((0.,da/(da-db)) if da>0 else (da/(da-db),1.))
            key=(va,vb)
            if key in keys:
                other,old=keys[key]
                if min(old[1],interval[1])>max(old[0],interval[0]):contacts.append(sorted([other,fid]))
            else:keys[key]=(fid,interval)
    return sorted(contacts)

def intervals_on_edge(g,edge):
    """Nonzero projected intervals, orientation independent; a point is separate."""
    hit=g.intersection(edge);parts=list(hit.geoms) if hasattr(hit,'geoms') else [hit];out=[]
    for p in parts:
        if p.geom_type=='LineString' and p.length>0:
            a=edge.project(p.boundary.geoms[0])/edge.length;b=edge.project(p.boundary.geoms[-1])/edge.length
            out.append([min(a,b),max(a,b)])
    return sorted(out)

def touch_kind(a,b):
    x=a.intersection(b)
    if x.is_empty:return None
    if x.area>0:return 'area'
    if x.length>0:return 'line'
    return 'point'

def bfs_partition(ids,edges):
    adj={i:set() for i in ids}
    for a,b in edges:adj[a].add(b);adj[b].add(a)
    out=[]
    while adj:
        todo=[min(adj)];part=set()
        while todo:
            x=todo.pop()
            if x in part:continue
            part.add(x);todo.extend(adj[x]-part)
        out.append(sorted(part))
        for x in part:del adj[x]
    return sorted(out)
