from pathlib import Path
import hashlib,json,sys
import numpy as np
BED=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111/bed-boundary-20261112')
LOADER=BED/'source-r2/common.py';LOADER_SHA='989f680367a5c206a30083955f6683de5148782804fcb0a02e1fda39f7ab006f'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)
def dump(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)
need(sha(LOADER)==LOADER_SHA,'LOADER_PIN');sys.path.insert(0,str(LOADER.parent))
from common import Scene,FRAMES
sys.path.pop(0)

class Inputs:
    def __init__(self,out,backup=False):
        self.out=out;self.pins={}
        if backup:(out/'backup').mkdir(exist_ok=False)
        for name,p,digest in [('loader',LOADER,LOADER_SHA),
          ('boundary',BED/'product-r0/boundary.json','d924d7ff5fbdd97a5432510bded27a922cf055b812901cb1be1d7a3fe5c89ffe'),
          ('consumed',BED/'product-r0/consumed-r1.json','2e7aeb18aa666dafc30c3501fd664942d26a26e230e5651831c469bf00e843f3')]:
            need(sha(p)==digest,'INPUT_PIN:'+name);q=out/'backup'/p.name
            if backup:
                with q.open('xb') as f:f.write(p.read_bytes())
            need(sha(q)==digest,'BACKUP_PIN');self.pins[name]={'path':str(p),'bytes':p.stat().st_size,'sha256':digest,'backup':str(q)}
        self.value=json.loads(Path(self.pins['boundary']['path']).read_bytes());self.proof=json.loads(Path(self.pins['consumed']['path']).read_bytes())
        need(self.proof['status']=='BED_BOUNDARY_AND_SOURCE_SEGMENTS_VERIFIED','PRIOR_STATUS')
        self.edge=next(e for e in self.value['edges'] if e['id']=='608:0')
        need(self.edge['probe'] is not None and self.edge['category']=='BODY','EDGE_SCOPE')
        self.scene=Scene(BED/'product-r0');need(self.scene.inputs==self.value['inputs'],'SCENE_PINS')
        for frame in FRAMES:
            ray=self.edge['frames'][frame]['ray']
            need(ray['status']=='BLOCKED_OR_INCONCLUSIVE_SOURCE_SEGMENT' and ray['origin_inside_conservative_model_boxes']==[19394363],'ONLY_ORIGIN_BOX')
            need(not ray['hits'] and not ray['source_terrain_blocks'] and not ray['source_nominal_water_blocks'] and not ray['visual_water_at_or_above_target'],'OTHER_BLOCKER')
            need(not self.proof['continues_other_bed'][frame]['608:0'],'EXTERIOR_SCOPE')
        self.chunks=[r for r in self.scene.raw if r['id']==19394363 and r['kind']=='Visual']
        need(len(self.chunks)==1 and self.chunks[0]['world'],'WORLD_MODEL')
        self.chunk=self.chunks[0];need(len(self.chunk['n'])==1544 and np.all(self.chunk['n']==3),'MODEL_CENSUS')
        self.verify_after()

    def vertices(self):
        c=self.chunk
        return [{'id':[c['id'],int(c['face'][i]),j],'point':c['vertices'][i,j].tolist()} for i in range(len(c['n'])) for j in range(int(c['n'][i]))]

    def verify_after(self):
        self.scene.verify_after();need(sha(LOADER)==LOADER_SHA,'LOADER_CHANGED')
        for r in self.pins.values():
            need(sha(Path(r['path']))==r['sha256'] and sha(Path(r['backup']))==r['sha256'],'INPUT_CHANGED')
