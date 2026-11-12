from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import *
from coverage import positive_parts,measures,compare,boundaries,profile,float_doc,reconcile_zero_area

def main(out,dest):
    start=time.monotonic();s=Inputs();s.backup_ok(out);doc=read(out/'coverage.json')
    need(doc['schema']=='baltic-cap-coverage-v1' and doc['status']=='PRODUCED_NOT_CONSUMED' and doc['limits']==LIMITS and doc['source_pins']==list(s.pins.values()) and len(doc['caps'])==4,'DOCUMENT');results=[]
    for cap,got in zip(s.caps,doc['caps']):
        need(got['id']==cap['id'] and got['category']==cap['category'] and set(got['frames'])==set(FRAMES),'CAP_FRAMES');parts=positive_parts(cap,s.h,True);edges=boundaries(cap);need(got['positive_parts']==len(parts),'POSITIVE_DOMAIN');frames={};free_all={key:[p] for key,p,b in parts}
        for frame in FRAMES:
            pool=s.placed(cap,frame,True);g=got['frames'][frame];need(g['triangles']==pool['float_triangles'] and g['vertical_variants']==pool['float_vertical'] and g['quad_faces']==pool['quads'] and len(g['parts'])==len(parts) and len(g['profiles'])==len(edges),'FRAME_DOMAIN');values=[]
            # Keep the saved decimal counts as historical data. All contact
            # and profile checks below use the exact census, including any
            # nonzero face omitted by the old float determinant. A changed
            # positive contact still rejects the saved coverage.
            zeros=[]
            for (key,p,b),value in zip(parts,g['parts']):
                expected,free=measures(cap,key,p,b,pool,True)
                try:extra=reconcile_zero_area(value,expected,cap,key,p,pool)
                except ValueError as e:
                    dump(dest.with_suffix('.failure.json'),{'cap':cap['id'],'frame':frame,'key':list(key),'error':str(e),'saved':value,'rational':float_doc(expected)});raise
                zeros.extend({'part_key':list(key),**r} for r in extra);values.append(expected)
                # Intersection of free sets across four frames, by convex pair
                # clipping. Rational, not a min of four unrelated scalar areas.
                keep=[]
                for a in free_all[key]:
                    for q in free:
                        hit=a;sign=1 if sum(geom.cross(u,v) for u,v in zip(q,q[1:]+q[:1]))>0 else -1
                        for u,v in zip(q,q[1:]+q[:1]):hit=geom.clip(hit,lambda p,u=u,v=v:sign*geom.cross(geom.sub(v,u),geom.sub(p,u)))
                        if geom.area(hit):keep.append(hit)
                free_all[key]=keep
            for edge,value in zip(edges,g['profiles']):
                wanted=profile(edge,pool,True)
                try:compare(value,wanted,'profile')
                except ValueError as e:
                    dump(dest.with_suffix('.failure.json'),{'cap':cap['id'],'frame':frame,'edge':edge,'error':str(e),'saved':value,'rational':float_doc(wanted)});raise
            frames[frame]={'positive_area_m2':float(sum(v['positive_area'] for v in values)),'visual_free_area_m2':float(sum(v['visual_free_area'] for v in values)),'covered_by_role_m2':{k:float(sum(v['covered_by_role'][k] for v in values)) for k in ('0','1','2')},'surface_contacts':sum(len(v['surfaces']) for v in values),'boundary_edges':len(edges),'boundary_surface_intervals':sum(len(r['surfaces']) for r in g['profiles']),'float_zero_area_artifacts':zeros}
            frames[frame]['exact_triangles']=len(pool['tri']);frames[frame]['exact_vertical_variants']=pool['vertical'];frames[frame]['classification_disagreements']=pool['classification_disagreements']
            print(json.dumps({'cap':cap['id'],'frame':frame,'positive_area_m2':frames[frame]['positive_area_m2'],'visual_free_area_m2':frames[frame]['visual_free_area_m2'],'classification_disagreements':len(pool['classification_disagreements'])}),flush=True)
        survivors=[{'key':list(key),'free_area_m2':float(sum(geom.area(p) for p in polys)),'polygons':[[[float(x),float(z)] for x,z in p] for p in polys]} for key,polys in free_all.items() if polys]
        results.append({'id':cap['id'],'positive_parts':len(parts),'frames':frames,'free_in_all_frames_area_m2':sum(v['free_area_m2'] for v in survivors),'free_in_all_frames_fragments':survivors})
    s.verify();result={'status':'SOURCE_CAP_VERTICAL_COVERAGE_MEASURED','coverage_sha256':sha(out/'coverage.json'),'caps':results,'limits':LIMITS,'seconds':time.monotonic()-start};dump(dest,result);print(json.dumps({'status':result['status'],'seconds':result['seconds']}),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
