from pathlib import Path
import collections,json,sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bounds,query
from sources import Sources,need,sha,dump,npz

def independent_proxy_boxes(models,own):
    result=own.copy();remaining=set(range(len(models)));done=set()
    while remaining:
        changed=False
        for i in sorted(remaining):
            targets=[p['target'] for p in models[i]['proxies']]
            need(all(0<=v<len(models) for v in targets),'PROXY_MISSING')
            if not all(v in done for v in targets):continue
            for p in models[i]['proxies']:
                j=p['target'];need(models[j]['name']==p['model'] and models[j]['frame']=='LOCAL_FOUR_HYPOTHESES','PROXY_BINDING')
                box=bounds.consumer_hypotheses(result[j],models[j]['center'],p['matrix'])
                result[i,0]=np.minimum(result[i,0],box[0]);result[i,1]=np.maximum(result[i,1],box[1])
            done.add(i);changed=True
        need(changed,'PROXY_CYCLE');remaining-=done
    return result

def expected_placement(proto,centers,world,models,matrices):
    result=proto[models].copy();where=np.flatnonzero(~world[models])
    if len(where):result[where]=bounds.consumer_hypotheses(proto[models[where]],centers[models[where]],matrices[where])
    return result

def verify_query_metadata(saved,selected,poses,models):
    region=np.asarray(saved['region'])
    need(saved['purpose']=='CONTEXT_NOT_ROAD_WIDTH' and saved['padding_m']==100 and
         region.shape==(2,3) and np.array_equal(region[:,1],[-1e9,1e9]),'QUERY_PURPOSE')
    origins=poses['matrix'][selected,9:][:,[0,2]]
    inside=(origins[:,0]>=region[0,0])&(origins[:,0]<=region[1,0])&(origins[:,1]>=region[0,2])&(origins[:,1]<=region[1,2])
    need(saved['origins_outside_xz']==int(len(selected)-np.count_nonzero(inside)),'QUERY_ORIGINS')
    groups={}
    for index in poses['model'][selected]:
        group=models[int(index)]['group'];groups[group]=groups.get(group,0)+1
    need(saved['groups']==groups,'QUERY_GROUPS')

def consume(out,receipt=None):
    started=time.monotonic();scene=json.loads((out/'scene.json').read_bytes());produced=json.loads((out/'produced.json').read_bytes())
    need(sha(out/'scene.json')==produced['scene_sha256'],'SCENE_PIN')
    need(scene['root_models']==5509 and scene['proxy_models']==6 and scene['instances']==2578398 and len(scene['models'])==5515,'SCENE_CENSUS')
    need(scene['indexed_layers']==['Visual','Roadway'] and scene['native_water']=={'status':'UNRESOLVED','certified':False},'SCOPE')
    need(scene['box_unit_m']==1 and scene['matrix_quantization_denominator']==16777216,'BOX_CONVENTION')
    for name,pin in scene['outputs'].items():need((out/name).stat().st_size==pin['bytes'] and sha(out/name)==pin['sha256'],'OUTPUT_PIN')
    source=Sources(out);saved=npz(out/'prototypes.npz');own=[];expected=[];faces=collections.Counter()
    for i in range(5515):
        descriptor=source.describe(i);need(scene['models'][i]==descriptor,'MODEL_LINK:'+str(i));expected.append(descriptor)
        pointsets=[]
        for desc,points in source.bundles(i):
            faces[(descriptor['group'],desc['kind'])]+=desc['faces'];pointsets.append(points)
        points=np.concatenate(pointsets)
        own.append(np.stack([np.floor(points.min(axis=0)),np.ceil(points.max(axis=0))]).astype(np.int64))
        if i in source.native:
            mandatory=sum(len(l['proxies']) for l in source.native[i]['lods'] if l['kind'] in ('Visual','Roadway'))
            need(len(descriptor['proxies'])==mandatory,'PROXY_COVERAGE')
    own=np.asarray(own,dtype=np.int64);need(saved['own'].dtype==np.dtype('<i8') and np.array_equal(saved['own'],own),'OWN_BOUNDS')
    proto=independent_proxy_boxes(expected,own);need(np.array_equal(saved['bounds'],proto),'PROXY_BOUNDS')
    centers=np.asarray([m['center'] for m in expected]);world=np.array([m['frame']=='ALREADY_WORLD_UNCERTIFIED' for m in expected])
    need(np.array_equal(saved['center'],centers) and np.array_equal(saved['world'],world) and world.sum()==201,'FRAMES')
    need(faces[('custom_pond','Visual')]==171630 and faces[('custom_pilot','Visual')]==190504,'OWN_VISUAL_CENSUS')
    need(source.inputs==scene['inputs'],'INPUT_COVERAGE')
    boxes=np.load(out/'bounds.npy',mmap_mode='r',allow_pickle=False)
    need(boxes.dtype==np.dtype('<i4') and boxes.shape==(2578398,2,3) and np.all(boxes[:,0]<=boxes[:,1]),'INDEX_SCHEMA')
    for first in range(0,len(boxes),65536):
        end=min(len(boxes),first+65536);ids=source.poses['model'][first:end];m=source.poses['matrix'][first:end]
        want=expected_placement(proto,centers,world,ids,m)
        need(np.array_equal(want,boxes[first:end]),'INSTANCE_BOUNDS:'+str(first))
    rows=np.flatnonzero(world[source.poses['model']]);need(len(rows)==201,'WORLD_POSES')
    for row in rows:need(int(source.poses['ids'][row])==expected[int(source.poses['model'][row])]['instance_id'],'WORLD_ID')
    need(sha(out/'queries.json')==produced['queries_sha256'],'QUERIES_PIN')
    queries=json.loads((out/'queries.json').read_bytes());need([q['chain'] for q in queries]==[49,71,76],'QUERY_COVERAGE')
    for saved_query in queries:
        public=query.query(out,saved_query['region']);region=np.asarray(saved_query['region'])
        mask=np.ones(len(boxes),bool)
        for axis in range(3):mask &= (boxes[:,0,axis]<=np.ceil(region[1,axis]))&(boxes[:,1,axis]>=np.floor(region[0,axis]))
        selected=np.flatnonzero(mask)
        need(public['rows']==selected.tolist()==saved_query['rows'] and public['ids']==saved_query['ids'] and public['model_index']==saved_query['model_index'],'QUERY_RESULT')
        need(saved_query['count']==len(selected),'QUERY_COUNT')
        verify_query_metadata(saved_query,selected,source.poses,expected)
        points=np.concatenate([np.asarray(r['xy']) for r in source.bindings['rows'] if r['chain_index']==saved_query['chain']])
        need(np.array_equal(region[0,[0,2]],points.min(0)-100) and np.array_equal(region[1,[0,2]],points.max(0)+100),'QUERY_CONTEXT')
    source.verify_after()
    result={'status':'SCENE_SOURCE_INDEX_VERIFIED','root_models':5509,'proxy_models':6,'instances':len(boxes),
      'world_pilots':len(rows),'inputs':len(source.inputs),'faces_by_group_layer':{g+':'+k:v for (g,k),v in sorted(faces.items())},
      'queries':[{'chain':q['chain'],'candidates':q['count'],'origins_outside_xz':q['origins_outside_xz']} for q in queries],
      'scene_sha256':sha(out/'scene.json'),'seconds':time.monotonic()-started,'native_frame':False,'native_water':False,'visibility':False,'map_repaired':False}
    dump(receipt or out/'consumed.json',result);print(json.dumps(result))

if __name__=='__main__':consume(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
