from pathlib import Path
import gc,json,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from deps import FRAMES,boundary_check as check,rays,profiles,need,sha,dump
from data import Source
from geometry import boundary_expected,intervals_expected,probe,segment_region,prepare_surfaces,surfaces_expected,refine,validate_probe,report_summary,exact_compare

def candidates_expected(source,region,within=None):
    ids=np.arange(len(source.bounds)) if within is None else np.array(within);b=source.bounds[ids];q=np.array(region);ok=np.ones(len(ids),bool)
    for axis in range(3):ok&=(b[:,0,axis]<=np.ceil(q[1,axis]))&(b[:,1,axis]>=np.floor(q[0,axis]))
    return ids[ok]

def verify(value,s):
    need(value['site']==s.site and value['status']=='ASSEMBLED_BED_BOUNDARY_SOURCE_WRITTEN','SITE')
    check.compare(value['targets'],s.metadata(),'TARGETS');check.compare(value['region'],s.region,'REGION')
    selected=candidates_expected(s,s.region);check.compare(value['candidates'],[{'row':int(r),'id':int(s.poses['ids'][r]),'model':int(s.poses['model'][r])} for r in selected],'CANDIDATES')
    edges,joints=boundary_expected(s);need(len(edges)==s.spec['boundary'],'BOUNDARY_CENSUS');check.compare(value['joints'],joints,'JOINTS');need(len(value['edges'])==len(edges),'EDGE_COUNT')
    targets={t['id']:t['data'] for t in s.targets};all_probe_ids=set()
    for got,e in zip(value['edges'],edges):
        for k,v in e.items():exact_compare(got[k],v,'EDGE:'+k)
        grid=check.grid_expected(e,s.h,s.fp);exact_compare(got['grid'],grid,'GRID');parts=intervals_expected(grid);need(len(parts)==len(got['probes']),'POSITIVE_PART_COUNT')
        for pr,(i,lo,hi) in zip(got['probes'],parts):
            tri=targets[e['instance']]['bed'][e['array_face'],:3];want=probe(e,i,lo,hi,tri,s.h,s.fp,independent=True)
            for k,v in want.items():exact_compare(pr[k],v,'PROBE:'+k)
            validate_probe(pr,e,tri);need(pr['id'] not in all_probe_ids,'DUPLICATE_PROBE');all_probe_ids.add(pr['id']);need(set(pr['frames'])==set(FRAMES),'PROBE_FRAMES')
            rows=candidates_expected(s,segment_region(pr),selected);need(pr['candidate_rows']==rows.tolist() and pr['candidate_ids']==s.poses['ids'][rows].tolist(),'PROBE_CANDIDATES')
        need(set(got['frames'])==set(FRAMES),'EDGE_FRAMES')
    used=set();free={f:[] for f in FRAMES};gaps=[]
    for frame in FRAMES:
        visual=check.placed_other(s,frame,'Visual');road=check.placed_other(s,frame,'Roadway')
        for ch in visual+road:
            v=ch['vertices'][np.arange(4)<ch['n'][:,None]];b=s.bounds[ch['row']];need(np.all(v.min(0)>=b[0]) and np.all(v.max(0)<=b[1]),'INDEX_GEOMETRY')
        prepared={ch['row']:(ch,lo,hi) for ch,lo,hi in rays.prepare(visual)};need(len(prepared)==len(visual),'VISUAL_LOD_COUNT')
        surface_prepared=prepare_surfaces(visual+road)
        selected_ray=[];chunks=[]
        for got,e in zip(value['edges'],edges):
            exact_compare(got['frames'][frame]['other_surfaces'],surfaces_expected(e,surface_prepared),'SURFACES')
            for pr in got['probes']:
                selected_ray=[prepared[r] for r in pr['candidate_rows']];chunks=[ch for ch,_,_ in selected_ray]
                actual=rays.inspect(pr,e,selected_ray,e['row'],s.h,s.fp,check.independent_hull)
                # Independent grid and all-water checks on the conservative XZ subset.
                for k,v in check.segment_constraints(pr,chunks,s.h,s.fp).items():check.compare(actual[k],v,'SEGMENT:'+k)
                check.compare(pr['frames'][frame]['ray'],actual,'RAY')
                resolved=refine(pr,actual,chunks,s.spec['ids'],value['origin_certificates'],value['origin_vertex_census'],independent=True,used=used)
                check.compare(pr['frames'][frame]['refined'],resolved,'REFINED')
                if resolved['status']=='CONSERVATIVE_SOURCE_SEGMENT_FREE':free[frame].append(pr['id'])
        print(json.dumps({'consumed_site':s.site,'frame':frame,'free_segments':len(free[frame])}),flush=True)
        del visual,road,prepared,surface_prepared,selected_ray,chunks;gc.collect()
    need(used==set(value['origin_certificates']),'CERTIFICATE_COVERAGE')
    need(set(value['origin_vertex_census'])=={str(v['instance']) for v in value['origin_certificates'].values()},'CENSUS_COVERAGE')
    check.compare(value['inputs'],s.inputs,'INPUTS');check.compare(value['dependencies'],s.dependencies(),'DEPENDENCIES')
    check.compare(value['claims'],{'complete_site_boundary':True,'native_frame':False,'render_visibility':False,'water_volume':False,'human_defect_localized':False,'map_repaired':False},'CLAIMS')
    check.compare(value['summary'],report_summary(value['edges']),'SUMMARY')
    common=sorted(set.intersection(*(set(v) for v in free.values())))
    return {'status':'ASSEMBLED_BED_BOUNDARY_AND_SOURCE_SEGMENTS_VERIFIED','site':s.site,**value['summary'],'pieces':len(s.targets),'bed_faces':s.spec['faces'],
      'internal_piece_joints':len(joints),'candidates':len(value['candidates']),'origin_certificates':len(used),'free_source_segments':free,'free_in_all_frames':common,
      'index_contract':check.index_contract(s),
      'native_acceptance':False,'render_visibility':False,'water_volume':False,'human_defect_localized':False,'map_repaired':False,
      'limits':['Full boundary profiles and finite selected segments only; not full surface area exposure or human viewpoints.',
        'Scene loader, probe construction, inspect/AABB/SAT orchestration and conventions shared; incidence traversal, positive interval formulas, grid/surface clipping, ray simplex and rational origin certificate checks differ.',
        'All faces potentially opaque, quads convex; other LOD, alpha, wind/shader displacement and native water unresolved.',
        'Occlusion and water-at-receptor checks use Visual only; Roadway is reported as separate surface profiles, not physical clearance.',
        'Joint means identical XYZ edge with opposite interiors; inexact seams or T junctions remain in the exact assembly boundary. No closure/welding claim.',
        'Boundary/grid/probe/surface rational data compared exactly. Ray intersection diagnostics from differently rounded local placements retain <=1e-8 numerical comparison under the conservative SAT guard.',
        'SOURCE four placement hypotheses and nominal sea0.75m. Assembly origins can be separated from full vertex hulls; vegetation boxes remain conservative.']}

if __name__=='__main__':
    start=time.monotonic();product=Path(sys.argv[1]);p=product/'assembly.json';need(p.stat().st_size<64*1024**2,'OUTPUT_CAP');value=json.loads(p.read_bytes());s=Source(product,sys.argv[2])
    result=verify(value,s);s.verify_after();result['assembly_sha256']=sha(p);result['seconds']=time.monotonic()-start;dump(Path(sys.argv[3]),result);print(json.dumps({k:v for k,v in result.items() if k not in ('free_source_segments','free_in_all_frames')}))
