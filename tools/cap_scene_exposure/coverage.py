"""Continuous vertical coverage; GEOS boolean operations vs rational subtraction."""
import math
from fractions import Fraction as F
from functools import lru_cache
import numpy as np
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
from inputs import need,geom

class NoField:
    def __getitem__(self,key):return np.full(4,np.nan)

def positive_parts(cap,h,exact=False):
    expected={tuple(r['key']):r for r in cap['product']['records']};seen=set();parts=[]
    for face,q in zip(cap['face_ids'],cap['vertices']):
        b=geom.plane(q,exact);b.source_triangle=q
        for key,poly,hp,wp in geom.face_parts(q,h,NoField(),exact):
            k=(int(face),*key);need(k in expected and k not in seen,'PART_DOMAIN');seen.add(k)
            size=geom.area(poly) if exact else poly.area;need(abs(float(size)-expected[k]['area'])<=1e-7,'PRIOR_AREA')
            coords=poly if exact else list(poly.exterior.coords)[:-1];diff=lambda p:b(p)-hp(p)
            if max(diff(p) for p in coords)<=0:
                need(expected[k]['after'][2]<=1e-7,'PRIOR_POSITIVE');continue
            clipped=geom.clip(poly,diff) if exact else geom.geos_positive(poly,diff)
            a=geom.area(clipped) if exact else clipped.area;need(abs(float(a)-expected[k]['after'][2])<=1e-7,'PRIOR_POSITIVE')
            if a:parts.append((k,clipped,b))
    need(seen==set(expected),'FULL_CAP_DOMAIN');return parts

def subtract(subject,cutter):
    if not geom.area(cutter):return [subject]
    sign=1 if sum(geom.cross(a,b) for a,b in zip(cutter,cutter[1:]+cutter[:1]))>0 else -1
    result=[];left=subject
    for a,b in zip(cutter,cutter[1:]+cutter[:1]):
        if a==b:continue
        inside=lambda p,a=a,b=b:sign*geom.cross(geom.sub(b,a),geom.sub(p,a))
        out=geom.clip(left,lambda p:-inside(p))
        if geom.area(out):result.append(out)
        left=geom.clip(left,inside)
        if not geom.area(left):break
    return result

def all_free(poly,cutters,exact=False):
    if not exact:return poly.difference(unary_union(cutters)) if cutters else poly
    pieces=[poly]
    for cut in cutters:pieces=[fragment for p in pieces for fragment in subtract(p,cut)]
    return pieces

def broad_candidates(pool,poly,exact=False):
    if exact:
        xs=[p[0] for p in poly];zs=[p[1] for p in poly];lo=[float(min(xs)),float(min(zs))];hi=[float(max(xs)),float(max(zs))]
        # nextafter enlarges a rational-to-double bound by one ULP, never shrinks.
        lo=np.nextafter(lo,-np.inf);hi=np.nextafter(hi,np.inf)
        v=pool['tri'];hit=np.ones(len(v),bool)
        # Derive endpoint bounds directly from vertices; do not trust the
        # producer's cached min/max arrays or spatial candidate list.
        for axis,dim in ((0,0),(2,1)):
            hit &= ((v[:,0,axis]>=lo[dim])|(v[:,1,axis]>=lo[dim])|(v[:,2,axis]>=lo[dim]))
            hit &= ((v[:,0,axis]<=hi[dim])|(v[:,1,axis]<=hi[dim])|(v[:,2,axis]<=hi[dim]))
        return np.flatnonzero(hit).tolist()
    x0,z0,x1,z1=poly.bounds
    return np.flatnonzero((pool['hi'][:,0]>=x0)&(pool['lo'][:,0]<=x1)&(pool['hi'][:,1]>=z0)&(pool['lo'][:,1]<=z1)).tolist()

def exclude_self(cap,key,pool,i):
    other=pool['key'][i]
    return pool['kind'][i]==0 and other[:3]==[cap['id'],cap['lod'],key[0]]

def intersections(cap,key,poly,b,pool,exact=False):
    out=[]
    for i in broad_candidates(pool,poly,exact):
        if exclude_self(cap,key,pool,i):continue
        q=pool['tri'][i];xz=[(geom.frac(p[0]),geom.frac(p[2])) for p in q] if exact else q[:,[0,2]]
        hit=geom.clip_triangle(poly,xz) if exact else poly.intersection(Polygon(xz))
        a=geom.area(hit) if exact else hit.area
        if not a:continue
        op=geom.plane(q,exact);coords=hit if exact else list(hit.exterior.coords)[:-1];d=lambda p:op(p)-b(p);values=[d(p) for p in coords]
        rational_op=geom.plane(q,True)
        coplanar=all(rational_op((geom.frac(p[0]),geom.frac(p[2])))==geom.frac(p[1]) for p in b.source_triangle)
        above=hit if coplanar else (geom.clip(hit,d) if exact else geom.geos_positive(hit,d))
        size=F(geom.area(above)) if exact else above.area
        row={'key':[int(pool['kind'][i]),*pool['key'][i]],'role':int(pool['role'][i]),'area_overlap':a,'other_minus_b':[min(values),max(values)],'possible_cover_area':size,'coplanar':coplanar}
        out.append((row,above))
    return out

def measures(cap,key,poly,b,pool,exact=False):
    pairs=intersections(cap,key,poly,b,pool,exact);cuts=[p for r,p in pairs if r['key'][0]==0 and r['possible_cover_area']>0]
    free=all_free(poly,cuts,exact);size=sum((geom.area(p) for p in free),F(0)) if exact else free.area
    groups={}
    for role in (0,1,2):
        remaining=all_free(poly,[p for r,p in pairs if r['key'][0]==0 and r['role']==role and r['possible_cover_area']>0],exact)
        whole=geom.area(poly) if exact else poly.area;rest=sum(geom.area(p) for p in remaining) if exact else remaining.area;groups[str(role)]=whole-rest
    return {'key':list(key),'positive_area':geom.area(poly) if exact else poly.area,'visual_free_area':size,'covered_by_role':groups,'surfaces':[r for r,p in pairs]},free

def float_doc(value):
    if isinstance(value,F):return float(value)
    if isinstance(value,dict):return {k:float_doc(v) for k,v in value.items()}
    if isinstance(value,list):return [float_doc(v) for v in value]
    return value

def compare(a,b,path='root'):
    if isinstance(b,F) or type(b) is float:need(type(a) in (int,float) and math.isfinite(a) and abs(a-float(b))<=1e-7,'NUMBER:'+path)
    elif isinstance(b,dict):
        need(isinstance(a,dict) and set(a)==set(b),'FIELDS:'+path)
        for k in b:compare(a[k],b[k],path+'.'+k)
    elif isinstance(b,list):
        need(isinstance(a,list) and len(a)==len(b),'LENGTH:'+path)
        for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'.'+str(i))
    else:need(type(a)==type(b) and a==b,'IDENTITY:'+path)

def reconcile_zero_area(saved,expected,cap,key,poly,pool):
    """Retain a float artifact only when exact geometry proves zero area.

    This is not an epsilon contact predicate: any omitted exact positive
    contact still fails, even below the comparison tolerance.
    """
    records=saved['surfaces'];actual={tuple(r['key']):r for r in records};wanted={tuple(r['key']):r for r in expected['surfaces']}
    need(len(actual)==len(records) and len(wanted)==len(expected['surfaces']),'DUPLICATE_CONTACT')
    need(not wanted.keys()-actual.keys(),'EXACT_POSITIVE_CONTACT_OMITTED');zeros=[]
    for k in actual.keys()-wanted.keys():
        indices=[i for i,pk in enumerate(pool['key']) if (int(pool['kind'][i]),*pk)==k];need(len(indices)==1,'ZERO_CONTACT_ID')
        i=indices[0];need(not exclude_self(cap,key,pool,i),'SELF_CONTACT');q=pool['tri'][i];hit=geom.clip_triangle(poly,[(geom.frac(p[0]),geom.frac(p[2])) for p in q]);need(geom.area(hit)==0,'EXTRA_CONTACT_HAS_EXACT_AREA')
        row=actual[k];need(set(row)=={'key','role','area_overlap','other_minus_b','possible_cover_area','coplanar'} and row['role']==int(pool['role'][i]) and type(row['coplanar']) is bool,'ZERO_CONTACT_FIELDS')
        need(all(type(row[n]) in (float,int) and math.isfinite(row[n]) and 0<=row[n]<=1e-7 for n in ('area_overlap','possible_cover_area')),'ZERO_CONTACT_COMPARISON_BOUND')
        need(len(row['other_minus_b'])==2 and all(type(v) in (int,float) and math.isfinite(v) for v in row['other_minus_b']),'ZERO_CONTACT_HEIGHT')
        zeros.append({'surface_key':list(k),'float_area':row['area_overlap'],'exact_area':0})
    normalized={**saved,'surfaces':[r for r in records if tuple(r['key']) in wanted]};compare(normalized,expected)
    return sorted(zeros,key=lambda r:r['surface_key'])

def boundaries(cap):
    edges={}
    for face,q in zip(cap['face_ids'],cap['vertices']):
        for i in range(3):
            a=tuple(map(float,q[i]));b=tuple(map(float,q[(i+1)%3]));key=tuple(sorted((a,b)));edges.setdefault(key,[]).append((int(face),a,b))
    need(all(len(v) in (1,2) for v in edges.values()),'CAP_MANIFOLD')
    return [v[0] for k,v in sorted(edges.items()) if len(v)==1]

def profile(edge,pool,exact=False):
    """Full boundary axis intervals against every surface, including vegetation."""
    face,a,b=edge;av=np.asarray(a);bv=np.asarray(b);xz0=av[[0,2]];xz1=bv[[0,2]];lo=np.minimum(xz0,xz1);hi=np.maximum(xz0,xz1)
    need(float(np.dot(xz1-xz0,xz1-xz0))>0,'VERTICAL_BOUNDARY_EDGE')
    indices=broad_candidates(pool,[(geom.frac(xz0[0]),geom.frac(xz0[1])),(geom.frac(xz1[0]),geom.frac(xz1[1]))],True) if exact else np.flatnonzero(np.all(pool['hi']>=lo,axis=1)&np.all(pool['lo']<=hi,axis=1));rows=[]
    aa=tuple(geom.frac(v) for v in a);bb=tuple(geom.frac(v) for v in b)
    for i in indices:
        q=pool['tri'][i]
        if not exact:
            line=LineString([xz0,xz1]);hit=line.intersection(Polygon(q[:,[0,2]]))
            if hit.is_empty:continue
            need(hit.geom_type in ('Point','LineString'),'PROFILE_GEOMETRY');delta=xz1-xz0
            ts=[float(np.dot(np.array(p)-xz0,delta)/np.dot(delta,delta)) for p in hit.coords];left,right=min(ts),max(ts);op=geom.plane(q)
            points=[av+t*(bv-av) for t in (left,right)];diff=[float(p[1]-op((p[0],p[2]))) for p in points]
            rows.append({'key':[int(pool['kind'][i]),*pool['key'][i]],'t':[left,right],'b_minus_surface':diff,'role':int(pool['role'][i])});continue
        tri=[(geom.frac(p[0]),geom.frac(p[2])) for p in q];sign=1 if geom.cross(geom.sub(tri[1],tri[0]),geom.sub(tri[2],tri[0]))>0 else -1;left,right=F(0),F(1)
        for u,v in zip(tri,tri[1:]+tri[:1]):
            side=lambda p:sign*geom.cross(geom.sub(v,u),geom.sub((p[0],p[2]),u));d0,d1=side(aa),side(bb);delta=d1-d0
            if delta>0:left=max(left,-d0/delta)
            elif delta<0:right=min(right,-d0/delta)
            elif d0<0:left,right=F(1),F(0)
        if right<left:continue
        op=geom.plane(q,True);points=[tuple(a+t*(b-a) for a,b in zip(aa,bb)) for t in (left,right)];diff=[p[1]-op((p[0],p[2])) for p in points]
        rows.append({'key':[int(pool['kind'][i]),*pool['key'][i]],'t':[left,right],'b_minus_surface':diff,'role':int(pool['role'][i])})
    return {'face':face,'a':list(a),'b':list(b),'surfaces':rows}
