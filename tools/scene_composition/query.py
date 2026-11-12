"""Query all candidate instances; boxes are not an exact surface predicate."""
from pathlib import Path
import json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sources import need,sha
from bounds import candidates

def query(out,region):
    out=Path(out);produced=json.loads((out/'produced.json').read_bytes())
    need(sha(out/'scene.json')==produced['scene_sha256'],'SCENE_PIN')
    scene=json.loads((out/'scene.json').read_bytes());pin=scene['outputs']['bounds.npy']
    need((out/'bounds.npy').stat().st_size==pin['bytes'] and sha(out/'bounds.npy')==pin['sha256'],'INDEX_PIN')
    boxes=np.load(out/'bounds.npy',mmap_mode='r',allow_pickle=False)
    need(boxes.shape==(scene['instances'],2,3) and boxes.dtype==np.dtype('<i4'),'INDEX_SCHEMA')
    rows=candidates(boxes,region);ids=[];models=[]
    for key,target in [('ids',ids),('model',models)]:
        v=scene['inputs']['poses/'+key+'.npy'];p=Path(v['path']);need(p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],'POSE_PIN')
        values=np.load(p,mmap_mode='r',allow_pickle=False);target.extend(values[rows].tolist())
    return {'status':'CONSERVATIVE_SOURCE_CANDIDATES','rows':rows.tolist(),'ids':ids,'model_index':models,
      'exact_contact':False,'native_visibility':False}

if __name__=='__main__':print(json.dumps(query(Path(sys.argv[1]),json.loads(sys.argv[2]))))
