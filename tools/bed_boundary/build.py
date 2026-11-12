from pathlib import Path
import json,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import Scene,FRAMES,dump
from profiles import boundary,grid_profile,other_profiles,proposed_probe
from rays import prepare,inspect

def build(out):
    started=time.monotonic();out.mkdir(parents=True,exist_ok=False);scene=Scene(out,backup=True)
    edges=boundary(scene.target);rows=[]
    for edge in edges:
        grid=grid_profile(edge,scene.h,scene.fp);probe=proposed_probe(edge,grid,scene.target,scene.h,scene.fp)
        rows.append({**edge,'grid':grid,'probe':probe,'frames':{}})
    for frame in FRAMES:
        visual=scene.placed(frame);road=scene.placed(frame,'Roadway');prepared=prepare(visual)
        for row in rows:
            row['frames'][frame]={'other_surfaces':other_profiles(row,visual+road,scene.target_row),
              'ray':None if row['probe'] is None else inspect(row['probe'],row,prepared,scene.target_row,scene.h,scene.fp)}
        print(json.dumps({'frame':frame,'edges':len(rows),'probes':sum(r['probe'] is not None for r in rows)}),flush=True)
    report={'status':'BED_BOUNDARY_SOURCE_PROFILE_WRITTEN','target_id':19394363,'target_row':scene.target_row,'region':scene.region,
      'candidates':[{'row':int(i),'id':int(scene.poses['ids'][i]),'model':int(scene.poses['model'][i])} for i in scene.rows],
      'inputs':scene.inputs,'edges':rows,'seconds':time.monotonic()-started,
      'claims':{'full_target_boundary':True,'native_frame':False,'visibility':False,'water_volume':False,'map_repaired':False},
      'limits':['All geometry is SOURCE with explicit four placement hypotheses; no native pose acceptance.',
        'Surface profiles do not represent water volume; Visual and Roadway remain distinct.',
        'Convex quads and fully opaque faces overapproximate static blocking; alpha/wind/LOD/shader displacement unknown.',
        'Fixed diagnostic segments are not human cameras, driving clearances or continuous area exposure.']}
    scene.verify_after();dump(out/'boundary.json',report);print(json.dumps({'edges':len(rows),'candidates':len(scene.rows),'seconds':report['seconds']}))

if __name__=='__main__':build(Path(sys.argv[1]))
