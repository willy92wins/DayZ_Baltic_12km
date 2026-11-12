"""Supplement existing product: rational witnesses; never rewrite its GEOS graph."""
from pathlib import Path
from fractions import Fraction as F
import json,math,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import load,unchanged,sha,dump,need
from consume import reconstruct_catalog,xy,ring_state,sub
from geometry import wet_polygon,OFF,TRI

# Numerical witness guard, not a hydrologic/physical tolerance or graph filter.
MIN_RADIUS=F(1,1000000)

def ring_distance_squared(p,ring):
    values=[]
    for aa,bb in zip(ring,ring[1:]):
        a,b=xy(aa),xy(bb);d=sub(b,a);q=sub(p,a);length=d[0]**2+d[1]**2
        t=max(F(0),min(F(1),(q[0]*d[0]+q[1]*d[1])/length)) if length else F(0)
        values.append((q[0]-t*d[0])**2+(q[1]-t*d[1])**2)
    return min(values)

def interior_witness(point,rings):
    p=xy(point);strict=ring_state(p,rings[0])==1 and all(ring_state(p,h)==-1 for h in rings[1:])
    radius2=min(ring_distance_squared(p,r) for r in rings)
    return {'strict_inside_exact':strict,'boundary_distance_m':math.sqrt(float(radius2)),
      'robust':bool(strict and radius2>=MIN_RADIUS**2)}

def source_witness(point,fid,data):
    r,c,t=map(int,fid.split(':'));x,z=xy(point);u=(x-6*c)/6;v=(12282-6*r-z)/6
    coeff=([1-u,u-v,F(0),v] if t==0 else [1-v,F(0),v-u,u])
    active=TRI[t];strict=all(coeff[i]>0 for i in active)
    water=data['footprint']['field'][r,c] if np.isfinite(data['footprint']['plane'][r,c]) else [.75]*4
    h=data['terrain']['heights'];delta=sum(coeff[i]*(F(float(water[i]))-F(float(h[r+dr,c+dc]))) for i,(dr,dc) in enumerate(OFF))
    rings=[[[6*(c+OFF[i][1]),12282-6*(r+OFF[i][0])] for i in active]];rings[0].append(rings[0][0])
    radius2=ring_distance_squared((x,z),rings[0])
    return {'strict_triangle_exact':strict,'water_above_terrain_m':float(delta),'triangle_boundary_distance_m':math.sqrt(float(radius2)),
      'robust':bool(strict and radius2>=MIN_RADIUS**2 and delta>=MIN_RADIUS)}

def profile_accounting(data):
    owners={};missing=[]
    for src in ('bodies','streams'):
        for i,f in enumerate(data[src]['features']):
            p=f['properties']
            if p['class'] not in ('river','stream'):continue
            ident=f'{src}:{i}';selected=src!='streams' or p['tier_m']>=2500
            key=p.get('id')
            if key in data['profiles']:owners.setdefault(key,[]).append({'feature':ident,'selected':selected})
            elif selected:missing.append({'feature':ident,'name':p.get('name'),'id':key,'osm_id':p.get('osm_id'),'body':p.get('body'),
              'width_m':p.get('width_m'),'length_m':p.get('length_m'),'property_keys':sorted(p)})
    orphan=sorted(set(data['profiles'])-set(owners));duplicate={k:v for k,v in owners.items() if len(v)!=1}
    need(not orphan and not duplicate,'PROFILE_KEYS_UNACCOUNTED')
    need(all(x['id'] is None and x['osm_id'] is None and x['body'] is None and x['width_m']=='polygon' and x['length_m'] is None for x in missing),'UNEXPLAINED_MISSING_PROFILE')
    return {'keys_in_file':len(data['profiles']),'bindings':owners,'selected_bindings':sum(v[0]['selected'] for v in owners.values()),
      'excluded_tier_bindings':sum(not v[0]['selected'] for v in owners.values()),'unaccounted_keys':orphan,'duplicate_bindings':duplicate,
      'polygon_rivers_without_explicit_profile_id':missing,
      'meaning':'Explicit property.id contract only; no inferred own profile from spatial proximity or alternate key.'}

def supplement(value,data):
    rows,parts=reconstruct_catalog(data);by={p[0]:p for p in parts}
    a='bodies:216/part:0';b='bodies:217/part:0';pa,pb=by[a],by[b]
    overlap=pa[1].intersection(pb[1]);need(not overlap.is_empty,'NO_REFERENCE_CONTACT')
    point=list(overlap.representative_point().coords[0]);aw=interior_witness(point,pa[3]);bw=interior_witness(point,pb[3])
    contact={'a':a,'b':b,'area_m2':overlap.area,'intersection_length_m':overlap.length,'witness_xz':point,'a_witness':aw,'b_witness':bw}
    site=next(s for s in value['sites'] if s['id']=='shore:11079701253831')
    groups=[g for g in site['window']['components'] if a in g['reference_parts'] and b in g['reference_parts']]
    need(len(groups)==1,'SOURCE_COMPONENT');group=groups[0];links=[]
    for pid in (a,b):
        poly=by[pid][1];candidates=[]
        for fid in group['faces']:
            r,c,t=map(int,fid.split(':'));water=data['footprint']['field'][r,c] if np.isfinite(data['footprint']['plane'][r,c]) else np.full(4,.75)
            d=water-np.array([data['terrain']['heights'][r+dr,c+dc] for dr,dc in OFF]);xz=np.array([[6*(c+dc),12282-6*(r+dr)] for dr,dc in OFF])
            g=wet_polygon(xz[list(TRI[t])],d[list(TRI[t])]);hit=poly.intersection(g)
            if hit.area>0:candidates.append((hit.area,fid,hit))
        need(bool(candidates),'NO_SOURCE_LINK');area,fid,hit=max(candidates,key=lambda x:x[0]);point=list(hit.representative_point().coords[0])
        links.append({'part':pid,'positive_links':len(candidates),'minimum_positive_area_m2':min(x[0] for x in candidates),
          'maximum_area_m2':area,'face':fid,'witness_xz':point,'reference_witness':interior_witness(point,by[pid][3]),'source_witness':source_witness(point,fid,data)})
    robust=aw['robust'] and bw['robust'] and all(x['reference_witness']['robust'] and x['source_witness']['robust'] for x in links)
    return {'status':'REFERENCE_CONTACT_AND_LOCAL_LINKS_WITH_RATIONAL_WITNESSES' if robust else 'INCONCLUSIVE_CONTACT_WITNESS',
      'numerical_witness_radius_m':float(MIN_RADIUS),'reference_contact':contact,'source_component_faces':group['faces'],'source_links':links,
      'profiles':profile_accounting(data),'limits':['668 reference components remain conditional on shared GEOS contact predicates',
      'Rational witnesses prove this one reference pair and two SOURCE links only; not every graph edge',
      'A connection also present in the base does not prove current topology correct elsewhere or its entire connecting path preserved'],
      'native_acceptance':False,'map_repaired':False}

if __name__=='__main__':
    product=Path(sys.argv[1]);p=product/'reference.json';need(sha(p)=='e8bd526765849729e047b15316f31d63c0dfb1bd147f3041d9daf7449c94d1e0','PRODUCT_PIN')
    pins,data=load();value=json.loads(p.read_bytes());result=supplement(value,data);result['reference_sha256']=sha(p);unchanged(pins)
    dump(Path(sys.argv[2]),result);print(json.dumps({'status':result['status'],'reference_area_m2':result['reference_contact']['area_m2'],'source_link_maximum_areas_m2':[x['maximum_area_m2'] for x in result['source_links']],
      'profiles':{k:v for k,v in result['profiles'].items() if k not in ('bindings','polygon_rivers_without_explicit_profile_id')}}))
    sys.exit(0 if result['status']=='REFERENCE_CONTACT_AND_LOCAL_LINKS_WITH_RATIONAL_WITNESSES' else 2)
