from pathlib import Path
import gc,json,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from deps import FRAMES,profiles,rays,need,dump
from data import Source
from geometry import boundary_from,positive_intervals,probe,segment_region,refine,report_summary

def build(out,site):
    start=time.monotonic();out.mkdir(parents=True,exist_ok=False);s=Source(out,site,backup=True);edges,joints=boundary_from(s)
    need(len(edges)==s.spec['boundary'],'BOUNDARY_CENSUS');targets={t['id']:t['data'] for t in s.targets};rows=[]
    for e in edges:
        grid=profiles.grid_profile(e,s.h,s.fp);probes=[]
        for i,lo,hi in positive_intervals(grid):
            pr=probe(e,i,lo,hi,targets[e['instance']]['bed'][e['array_face'],:3],s.h,s.fp)
            selected=s.query(segment_region(pr),s.rows);pr['candidate_rows']=selected.tolist();pr['candidate_ids']=s.poses['ids'][selected].tolist();pr['frames']={};probes.append(pr)
        rows.append({**e,'grid':grid,'probes':probes,'frames':{}})
    registry={};census={}
    for frame in FRAMES:
        visual=s.placed(frame);road=s.placed(frame,'Roadway');prepared={ch['row']:(ch,lo,hi) for ch,lo,hi in rays.prepare(visual)}
        need(len(prepared)==len(visual),'MULTIPLE_VISUAL_LODS');surfaces=[ch for ch in visual+road if np.any(ch['role']>0)]
        selected=[];chunks=[]
        for row in rows:
            row['frames'][frame]={'other_surfaces':profiles.other_profiles(row,surfaces,row['row'])}
            for pr in row['probes']:
                selected=[prepared[i] for i in pr['candidate_rows']];chunks=[ch for ch,_,_ in selected]
                ray=rays.inspect(pr,row,selected,row['row'],s.h,s.fp)
                pr['frames'][frame]={'ray':ray,'refined':refine(pr,ray,chunks,s.spec['ids'],registry,census)}
        print(json.dumps({'site':site,'frame':frame,**report_summary(rows),'free_segments':sum(pr['frames'][frame]['refined']['status']=='CONSERVATIVE_SOURCE_SEGMENT_FREE' for row in rows for pr in row['probes'])}),flush=True)
        del visual,road,prepared,surfaces,selected,chunks;gc.collect()
    result={'status':'ASSEMBLED_BED_BOUNDARY_SOURCE_WRITTEN','site':site,'targets':s.metadata(),'region':s.region,
      'candidates':[{'row':int(i),'id':int(s.poses['ids'][i]),'model':int(s.poses['model'][i])} for i in s.rows],
      'inputs':s.inputs,'dependencies':s.dependencies(),'joints':joints,'edges':rows,'origin_certificates':registry,'origin_vertex_census':census,
      'summary':report_summary(rows),'seconds':time.monotonic()-start,
      'claims':{'complete_site_boundary':True,'native_frame':False,'render_visibility':False,'water_volume':False,'human_defect_localized':False,'map_repaired':False}}
    s.verify_after();dump(out/'assembly.json',result);need((out/'assembly.json').stat().st_size<64*1024**2,'OUTPUT_CAP')
    print(json.dumps({'site':site,'status':result['status'],'seconds':result['seconds'],'bytes':(out/'assembly.json').stat().st_size}))

if __name__=='__main__':build(Path(sys.argv[1]),sys.argv[2])
