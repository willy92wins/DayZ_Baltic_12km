from ray_geometry import *
from source import FRAMES,CAP_IDS,OFFSETS,LIMITS

def evaluate(s,independent=False):
    results=[]
    for frame in FRAMES:
        pool=s.placed_all(frame,independent);water=[i for i,k in enumerate(pool['key']) if k[0]==0 and pool['role'][i]==2]
        for probe in s.probes:
            origin=unpack_point(probe['origin']);target=unpack_point(probe['target']['point']);selected=np.flatnonzero(np.isin(pool['row'],probe['rows']));keys=[pool['key'][i] for i in selected]
            model=inspect_mesh(origin,target,pool['tri'][selected],keys,probe['target_identity'],independent)
            ts,tk=terrain_triangles(s.h,origin,target);terrain=inspect_mesh(origin,target,ts,tk,independent=independent)
            inside=sorted(box[2] for box in pool['boxes'].values() if all(frac(box[0][j])<=origin[j]<=frac(box[1][j]) for j in range(3)))
            water_hits=[]
            if water:
                wt=pool['tri'][water];high=max(target[1],frac(wt[:,:,1].max()))+1
                water_hits=inspect_mesh(target,(target[0],high,target[2]),wt,[pool['key'][i] for i in water],independent=independent)['hits']
            visual=[r for r in model['hits'] if r['key'][0]==0];roadway=[r for r in model['hits'] if r['key'][0]==1]
            sea=min(origin[1],target[1])<=F(3,4)
            free=not visual and not terrain['hits'] and not water_hits and not inside and not sea and probe['target_above_both']
            results.append({'cap':probe['cap'],'probe':probe['index'],'frame':frame,'status':'CONSERVATIVE_SOURCE_SEGMENT_FREE' if free else 'BLOCKED_OR_INCONCLUSIVE','visual_hits':visual,'roadway_hits':roadway,'terrain_hits':terrain['hits'],'water_at_or_above_target':water_hits,'origin_inside_conservative_boxes':inside,'nominal_sea_blocks':sea,'target_above_both':probe['target_above_both'],'own_endpoint':model['own_endpoint']})
        print(__import__('json').dumps({'frame':frame,'completed':len(results)}),flush=True)
    need(len(results)==128,'CASE_COUNT');summary=[]
    for identity in CAP_IDS:
        free=[i for i in range(8) if all(next(r for r in results if (r['cap'],r['probe'],r['frame'])==(identity,i,frame))['status']=='CONSERVATIVE_SOURCE_SEGMENT_FREE' for frame in FRAMES)]
        summary.append({'id':identity,'free_probes_all_frames':free,'status':'CONSERVATIVE_SOURCE_LATERAL_WITNESS' if free else 'BLOCKED_OR_INCONCLUSIVE'})
    return {'cases':results,'caps':summary}
