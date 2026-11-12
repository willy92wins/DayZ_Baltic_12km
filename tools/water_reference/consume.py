from pathlib import Path
from fractions import Fraction as F
import json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import load,unchanged,need,same,sha,dump
from shapely.geometry import shape,Polygon,LineString,box

def xy(p):return tuple(F(float(x)) for x in p)
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def sub(a,b):return (a[0]-b[0],a[1]-b[1])

def ring_state(p,ring):
    """-1 outside, 0 boundary, 1 inside; exact binary-input arithmetic."""
    inside=False
    for aa,bb in zip(ring,ring[1:]):
        a,b=xy(aa),xy(bb);d=sub(b,a);v=sub(p,a)
        if cross(d,v)==0 and min(a[0],b[0])<=p[0]<=max(a[0],b[0]) and min(a[1],b[1])<=p[1]<=max(a[1],b[1]):return 0
        if (a[1]>p[1])!=(b[1]>p[1]):
            at=a[0]+(p[1]-a[1])*d[0]/d[1]
            if at>p[0]:inside=not inside
    return 1 if inside else -1

def covered(p,rings):return ring_state(p,rings[0])>=0 and not any(ring_state(p,h)>0 for h in rings[1:])

def rational_intervals(rings,edge):
    a,b=map(xy,edge);d=sub(b,a);cuts={F(0),F(1)}
    for ring in rings:
        for cc,ee in zip(ring,ring[1:]):
            c,e=xy(cc),xy(ee);v=sub(e,c);ca=sub(c,a);den=cross(d,v)
            if den:
                t=cross(ca,v)/den;u=cross(ca,d)/den
                if 0<=t<=1 and 0<=u<=1:cuts.add(t)
            elif cross(ca,d)==0:
                axis=0 if d[0] else 1
                for q in (c,e):
                    t=(q[axis]-a[axis])/d[axis]
                    if 0<=t<=1:cuts.add(t)
    cuts=sorted(cuts);out=[]
    for l,r in zip(cuts,cuts[1:]):
        t=(l+r)/2;p=(a[0]+t*d[0],a[1]+t*d[1])
        if covered(p,rings):
            if out and out[-1][1]==l:out[-1][1]=r
            else:out.append([l,r])
    return [[float(x),float(y)] for x,y in out]

def partition(ids,edges):
    parent={k:k for k in ids}
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for a,b in edges:parent[root(a)]=root(b)
    groups={}
    for i in ids:groups.setdefault(root(i),[]).append(i)
    return sorted(sorted(g) for g in groups.values())

def reconstruct_catalog(data):
    rows=[];parts=[]
    for source in ('lakes','bodies','streams'):
        for i,f in enumerate(data[source]['features']):
            p=f['properties']
            if source=='lakes' and not p['body'].startswith('lake'):continue
            if source=='streams' and p['tier_m']<2500:continue
            fid=f'{source}:{i}';g=shape(f['geometry']);polys=f['geometry']['coordinates']
            if f['geometry']['type']=='Polygon':polys=[polys]
            else:need(f['geometry']['type']=='MultiPolygon','TYPE')
            prow=data['profiles'].get(p.get('id'));details=[]
            for j,rings in enumerate(polys):
                pg=Polygon(rings[0],rings[1:]);pid=f'{fid}/part:{j}'
                details.append({'id':pid,'bounds':list(pg.bounds),'area_m2':pg.area,'holes':len(rings)-1})
                parts.append((pid,pg,fid,rings))
            rows.append({'id':fid,'source_index':i,'source':source,'class':'lake' if source=='lakes' else p['class'],
              'semantic_id':p.get('body',p.get('id',p.get('osm_id'))),'properties':p,'bounds':list(g.bounds),
              'area_m2':g.area,'parts':details,'profile':None if prow is None else {'id':p['id'],'samples':len(prow),'first':prow[0].tolist(),'last':prow[-1].tolist()}})
    return rows,parts

def graph(parts):
    edges=[];points=[]
    for i,(aid,a,_,_) in enumerate(parts):
        ax,ay,bx,by=a.bounds
        for bid,b,_,_ in parts[i+1:]:
            cx,cy,dx,dy=b.bounds
            if dx<ax or cx>bx or dy<ay or cy>by:continue
            hit=a.intersection(b)
            if hit.is_empty:continue
            kind='area' if hit.area>0 else 'line' if hit.length>0 else 'point'
            (points if kind=='point' else edges).append({'a':aid,'b':bid,'kind':kind})
    return {'contacts':edges,'point_contacts':points,'components':partition([p[0] for p in parts],[(e['a'],e['b']) for e in edges])}

def independent_window(s,data,parts):
    rr,cc=zip(*s['vertices']);lo_r=max(0,min(rr)-6);hi_r=min(2047,max(rr)+6);lo_c=max(0,min(cc)-6);hi_c=min(2047,max(cc)+6)
    bounds=[6*lo_c,12282-6*hi_r,6*hi_c,12282-6*lo_r];faces=[];incidence={}
    h=data['terrain']['heights'];planes=data['footprint']['plane'];fields=data['footprint']['field']
    for r in range(lo_r,hi_r):
        for c in range(lo_c,hi_c):
            ids=[(r,c),(r,c+1),(r+1,c),(r+1,c+1)]
            w=fields[r,c] if np.isfinite(planes[r,c]) else [.75]*4
            d=[F(float(w[i]))-F(float(h[v])) for i,v in enumerate(ids)]
            for t,idx in enumerate(((0,1,3),(0,2,3))):
                if max(d[k] for k in idx)<=0:continue
                vertices=[]
                # Collect wet original vertices and exact zero crossings, then convex hull.
                for k in idx:
                    if d[k]>0:vertices.append((F(6*ids[k][1]),F(12282-6*ids[k][0])))
                fid=f'{r}:{c}:{t}'
                for k,l in ((idx[0],idx[1]),(idx[1],idx[2]),(idx[2],idx[0])):
                    if (d[k]>0)!=(d[l]>0):
                        q=d[k]/(d[k]-d[l]);a=(6*ids[k][1],12282-6*ids[k][0]);b=(6*ids[l][1],12282-6*ids[l][0])
                        vertices.append((F(a[0])+q*(b[0]-a[0]),F(a[1])+q*(b[1]-a[1])))
                    va,vb=ids[k],ids[l];u,v=d[k],d[l]
                    if va>vb:va,vb,u,v=vb,va,v,u
                    if max(u,v)<=0:continue
                    left,right=F(0),F(1)
                    if u<0:left=u/(u-v)
                    if v<0:right=u/(u-v)
                    if left<right:incidence.setdefault((va,vb),[]).append((fid,left,right))
                # Order around the centroid; hull is independent from producer clipping order.
                pts=np.array([[float(x),float(y)] for x,y in set(vertices)])
                if len(pts)<3:continue
                center=pts.mean(axis=0);pts=pts[np.argsort(np.arctan2(pts[:,1]-center[1],pts[:,0]-center[0]))]
                g=Polygon(pts);need(g.area>0,'WET_FACE');faces.append((fid,g))
    edges=[]
    for hits in incidence.values():
        need(len(hits)<=2,'NONMANIFOLD_GRID')
        if len(hits)==2:
            a,l,r=hits[0];b,m,n=hits[1]
            if max(l,m)<min(r,n):edges.append(sorted([a,b]))
    edges.sort();groups=partition([f[0] for f in faces],edges);mapping={};bbox=box(*bounds)
    for pid,p,_,_ in parts:
        if not p.intersects(bbox):continue
        links=[fid for fid,g in faces if g.intersection(p).area>0]
        if links:mapping[pid]=links
    comps=[{'faces':g,'reference_parts':sorted(pid for pid,links in mapping.items() if any(f in set(g) for f in links))} for g in groups]
    return {'bounds':bounds,'wet_faces':len(faces),'contacts':edges,'reference_face_links':mapping,'components':comps}

def verify(value,data,pins=None):
    rows,parts=reconstruct_catalog(data);same(value['catalog'],rows,'CATALOG');same(value['reference_graph_before_border'],graph(parts),'GRAPH')
    need([x['id'] for x in value['sites']]==[x['id'] for x in data['anomalies']['shores']],'SITE_IDS')
    for got,s in zip(value['sites'],data['anomalies']['shores']):
        exz=[[6*c,12282-6*r] for r,c in s['vertices']];edge=LineString(exz);context=[]
        for pid,g,fid,rings in parts:
            distance=g.distance(edge)
            if distance>12:continue
            intervals=rational_intervals(rings,exz);l,r=s['visual_common_wet_interval']
            context.append({'part':pid,'feature':fid,'edge_distance_m':distance,'edge_intervals':intervals,
              'shore_points_covered':[covered(xy(p),rings) for p in s['points']],
              'common_wet_supported_length_m':sum(max(0,min(b,r)-max(a,l)) for a,b in intervals)*edge.length})
        same(got,{'id':s['id'],'edge_xz':exz,'source_common_wet_interval':s['visual_common_wet_interval'],'context_radius_m':12,
          'reference_context':context,'window':independent_window(s,data,parts)},'SITE')
    same(value['profile_keys_in_file'],sorted(data['profiles']),'PROFILES')
    need(value['scope']=='RAW_V10_DESIGN_BEFORE_BORDER_AND_LATER_DELTAS; LOCAL_SOURCE_PROJECTION_ONLY','SCOPE')
    for key in ('receptors_assigned','native_acceptance','global_current_topology_complete','map_repaired'):need(value[key] is False,'FALSE_ACCEPTANCE')
    if pins is not None:same(value['inputs'],pins,'PINS')
    return {'features':len(rows),'parts':len(parts),'reference_components_before_border':len(value['reference_graph_before_border']['components']),
      'sites':len(value['sites']),'explicit_id_profile_features':sum(r['profile'] is not None for r in rows),
      'river_features_without_explicit_profile_id':[r['id'] for r in rows if r['class']=='river' and r['profile'] is None]}

if __name__=='__main__':
    product=Path(sys.argv[1]);p=product/'reference.json';need(p.stat().st_size<32*1024**2,'OUTPUT_CAP')
    value=json.loads(p.read_bytes());pins,data=load();counts=verify(value,data,pins)
    for name,row in pins.items():need(sha(product/'backup'/(name+Path(row['path']).suffix))==row['sha256'],'BACKUP')
    unchanged(pins);receipt={'status':'WATER_REFERENCE_BASE_AND_LOCAL_PROJECTION_VERIFIED','reference_sha256':sha(p),**counts,
      'native_acceptance':False,'global_current_topology_complete':False,'map_repaired':False,
      'independence_limits':['Pins/NPZ loading shared','Reference graph contact classification and reference-to-SOURCE area links use shared GEOS predicates; only graph traversal is independent',
        'Edge intervals exact rational; SOURCE clipping and shared-edge adjacency independently implemented; see separate rational contact witnesses']}
    dump(Path(sys.argv[2]),receipt);print(json.dumps(receipt))
