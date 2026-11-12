from pathlib import Path
import collections,json,sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bounds
from sources import Sources,need,sha,dump

def merge_proxies(models,own,transform=bounds.hypotheses):
    merged=np.zeros_like(own,dtype=np.int64);done=set()
    def walk(i,ancestors):
        need(0<=i<len(models),'PROXY_MISSING');need(i not in ancestors and len(ancestors)<16,'PROXY_CYCLE_DEPTH')
        if i in done:return merged[i]
        result=own[i].copy()
        for proxy in models[i]['proxies']:
            child=proxy['target'];need(0<=child<len(models) and models[child]['name']==proxy['model'],'PROXY_BINDING')
            need(models[child]['frame']=='LOCAL_FOUR_HYPOTHESES','WORLD_PROXY')
            box=transform(walk(child,ancestors+(i,)),models[child]['center'],proxy['matrix'])
            result[0]=np.minimum(result[0],box[0]);result[1]=np.maximum(result[1],box[1])
        need(np.max(np.abs(result))<=100000,'PROTOTYPE_CAP');merged[i]=result;done.add(i);return result
    for i in range(len(models)):walk(i,())
    return merged

def place_boxes(prototypes,centers,world,model_ids,matrices):
    box=prototypes[model_ids].copy();local=~world[model_ids]
    if local.any():box[local]=bounds.hypotheses(box[local],centers[model_ids[local]],matrices[local])
    need(np.max(np.abs(box),initial=0)<2**31,'INDEX_INT32');return box.astype('<i4')

def context_queries(scene,boxes,poses,bindings):
    result=[]
    for chain in (49,71,76):
        points=np.concatenate([np.asarray(r['xy'],float) for r in bindings['rows'] if r['chain_index']==chain])
        lo=points.min(0)-100;hi=points.max(0)+100;region=[[float(lo[0]),-1e9,float(lo[1])],[float(hi[0]),1e9,float(hi[1])]]
        indices=bounds.candidates(boxes,region);need(len(indices)<=20000,'CONTEXT_QUERY_CAP')
        translated=poses['matrix'][indices,9:]
        outside=np.any((translated[:,[0,2]]<lo)|(translated[:,[0,2]]>hi),axis=1)
        result.append({'chain':chain,'purpose':'CONTEXT_NOT_ROAD_WIDTH','padding_m':100,'region':region,'count':len(indices),
          'origins_outside_xz':int(outside.sum()),'groups':dict(collections.Counter(scene['models'][int(i)]['group'] for i in poses['model'][indices])),
          'rows':indices.tolist(),'ids':poses['ids'][indices].tolist(),'model_index':poses['model'][indices].tolist()})
    return result

def build(out):
    started=time.monotonic();out.mkdir(parents=True,exist_ok=False);source=Sources(out,create=True)
    models=[];own=[]
    for i in range(5515):
        models.append(source.describe(i));points=np.concatenate([p for desc,p in source.bundles(i)])
        own.append(bounds.enclosing(points))
    own=np.asarray(own,dtype=np.int64);prototypes=merge_proxies(models,own)
    centers=np.asarray([m['center'] for m in models],dtype=np.float64);world=np.array([m['frame']=='ALREADY_WORLD_UNCERTIFIED' for m in models])
    need(world.sum()==201 and sum(m['instances'] for m in models)==2578398,'UNIVERSE')
    world_rows=np.flatnonzero(world[source.poses['model']]);need(len(world_rows)==201,'WORLD_INSTANCE_COUNT')
    for row in world_rows:
        proto=models[int(source.poses['model'][row])];need(int(source.poses['ids'][row])==proto['instance_id'],'PILOT_POSE_BINDING')
    with (out/'prototypes.npz').open('xb') as f:np.savez_compressed(f,own=own,bounds=prototypes,center=centers,world=world)
    output=np.lib.format.open_memmap(out/'bounds.npy',mode='w+',dtype='<i4',shape=(2578398,2,3))
    for start in range(0,len(output),65536):
        end=min(start+65536,len(output));output[start:end]=place_boxes(prototypes,centers,world,source.poses['model'][start:end],source.poses['matrix'][start:end])
    output.flush()
    scene={'schema':1,'status':'SOURCE_SCENE_COMPOSITION','root_models':5509,'proxy_models':6,'instances':2578398,
      'models':models,'indexed_layers':['Visual','Roadway'],'terrain':{'input':'terrain/heights.npz','cell_m':6,'row0':'north_SOURCE_assumption','diagonal':'NW_SE_SOURCE_assumption'},
      'native_water':{'status':'UNRESOLVED','certified':False},'box_unit_m':1,'matrix_quantization_denominator':1<<24,
      'hypotheses':['raw_row','center_row','raw_column','center_column'],'world_pilots':'Already transformed, no second matrix application.',
      'inputs':source.inputs,'outputs':{name:{'bytes':(out/name).stat().st_size,'sha256':sha(out/name)} for name in ('bounds.npy','prototypes.npz')},
      'claims':{'full_root_instance_census':True,'native_frame':False,'visibility':False,'terrain_repaired':False,'physical_acceptance':False},
      'limits':['Integer query boxes are conservative candidates for the four declared hypotheses only, not footprints or clearance measures.',
        'The center hypothesis adds bounding_center, as in road_lod_probe/prepare.py:55; no native convention is inferred for untested models.',
        'All groups use their principal Visual LOD. Distant LODs are not indexed.',
        'Own pond and pilot Visual/Roadway have equal face counts, verified against their separate LOD/section records.',
        'Current vanilla meshes and historical own meshes/compiled poses are explicit epochs.','Alpha, wind, distant LOD and native water are not certified.']}
    queries=context_queries(scene,output,source.poses,source.bindings);del output
    source.verify_after();need(sum(v['bytes'] for v in scene['outputs'].values())<=256*1024**2,'OUTPUT_CAP')
    dump(out/'scene.json',scene);dump(out/'queries.json',queries)
    dump(out/'produced.json',{'status':'SOURCE_SCENE_COMPOSITION_WRITTEN','seconds':time.monotonic()-started,'scene_sha256':sha(out/'scene.json'),'queries_sha256':sha(out/'queries.json'),'inputs':len(source.inputs)})
    print(json.dumps({'status':'SOURCE_SCENE_COMPOSITION_WRITTEN','seconds':time.monotonic()-started,'inputs':len(source.inputs),'queries':[(r['chain'],r['count'],r['origins_outside_xz']) for r in queries]}))

if __name__=='__main__':build(Path(sys.argv[1]))
