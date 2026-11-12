from pathlib import Path
import json
import numpy as np
from deps import BASE,common,FRAMES,need,verify_pins,PINS
SCENE=BASE/'scene-composition-20261112/product-r1'
SITES={'cont65':{'site':'65.0-0','ids':list(range(19394389,19394398)),'faces':8816,'boundary':308},
 'kit118':{'site':'kit-118','ids':list(range(19394363,19394389)),'faces':24244,'boundary':714}}
META='legacy/pilot-visible-surface-extraction-20261028/models.json'

class Source(common.Scene):
    """New full-site adapter; inherited pin/load/placement only, no old constructor."""
    def __init__(self,out,site,backup=False):
        self.out=Path(out);self.backup=backup;self.inputs={};self.cache={};self.site=site;self.spec=SITES[site]
        if backup:(self.out/'backup').mkdir(exist_ok=False)
        self.scene=json.loads(self.pin('scene',SCENE/'scene.json',common.SCENE_SHA).read_bytes())
        need(self.scene['hypotheses']==list(FRAMES),'INDEX_FRAMES')
        self.bounds=np.load(self.pin('bounds',SCENE/'bounds.npy',self.scene['outputs']['bounds.npy']['sha256']),mmap_mode='r',allow_pickle=False)
        self.poses={k:np.load(self.source('poses/'+k+'.npy'),mmap_mode='r',allow_pickle=False) for k in ('ids','model','matrix')}
        meta=json.loads(self.source(META).read_bytes());self.selected=sorted((r for r in meta if r['site']==self.spec['site']),key=lambda r:r['station'][0])
        need([r['instance_id'] for r in self.selected]==self.spec['ids'],'SITE_IDENTITIES')
        self.targets=[]
        for record in self.selected:
            mi=record['model_index'];model=self.scene['models'][mi];rows=np.flatnonzero(self.poses['ids']==record['instance_id'])
            need(len(rows)==1 and int(self.poses['model'][rows[0]])==mi,'INSTANCE_MODEL')
            need(model['name']==record['model'] and model['instance_id']==record['instance_id'] and model['frame']=='ALREADY_WORLD_UNCERTIFIED','SITE_MODEL')
            label=model['parts'][0]['input'];need(self.scene['inputs'][label]['sha256']==record['sha256'],'SITE_PAYLOAD')
            a=self.array(label);need(np.array_equal(a['bed'],a['road_bed']) and np.all(a['bed_n']==3),'BED_LAYER')
            need(np.array_equal(a['bed_source_face'],a['bed_source_ids'][:,0]) and len(a['source_category'])==len(a['bed']),'CATEGORY_BINDING')
            need(np.array_equal(a['bed_source_ids'][:,0],np.arange(len(a['bed']))),'BED_IDS')
            self.targets.append({'id':record['instance_id'],'model':mi,'row':int(rows[0]),'data':a,'station':record['station']})
        need(sum(len(t['data']['bed']) for t in self.targets)==self.spec['faces'],'SITE_FACE_COUNT')
        points=np.concatenate([t['data']['bed'][:,:3].reshape(-1,3) for t in self.targets]);lo,hi=points.min(0),points.max(0)
        self.region=[[float(lo[0]-2-1e-8),-1e9,float(lo[2]-2-1e-8)],[float(hi[0]+2+1e-8),1e9,float(hi[2]+2+1e-8)]]
        self.rows=self.query(self.region);need(len(self.rows)<=600,'INSTANCE_CAP')
        self.h=common.loadz(self.source('terrain/heights.npz'))['heights']
        self.fp=common.loadz(self.pin('pond_field',BASE/'water-reference-20261112/product-r0/backup/footprint.npz','084171b0e29df5c220f9d5aab42a3dc683a2f70a07579f08cd930dfd109e716b'))
        need(self.h.shape==(2048,2048) and np.isfinite(self.h).all(),'HEIGHTS')
        self.raw=[]
        for row in self.rows:self.load_row(int(row))
        self.verify_after()

    def query(self,region,within=None):
        rows=np.arange(len(self.bounds)) if within is None else np.asarray(within);b=self.bounds[rows];q=np.asarray(region)
        return rows[np.all(b[:,1]>=np.floor(q[0]),axis=1)&np.all(b[:,0]<=np.ceil(q[1]),axis=1)]

    def load_row(self,row):
        mi=int(self.poses['model'][row]);model=self.scene['models'][mi]
        need(not model['proxies'],'UNHANDLED_PROXY');need(model['frame'] in ('ALREADY_WORLD_UNCERTIFIED','LOCAL_FOUR_HYPOTHESES'),'FRAME')
        if model['frame']=='ALREADY_WORLD_UNCERTIFIED':need(int(self.poses['ids'][row])==model['instance_id'],'WORLD_INSTANCE')
        for part in model['parts']:
            a=self.array(part['input']);storage=part['storage']
            if storage=='indexed':
                v=a['vertices'][a['faces']];n=a['n'];ids=np.arange(len(n));roles=np.zeros(len(n),np.uint8)
            elif storage=='selected':
                low,high=part['rows'];v=a['vertices'][low:high];meta=a['meta'][low:high];n=meta['vertices'];ids=meta['face'];roles=np.full(len(n),2,np.uint8)
                need(np.all(meta['model']==mi),'POND_BINDING')
            elif storage=='world_groups':
                keys=part['keys'];v=np.concatenate([a[k] for k in keys]);n=np.concatenate([a[k+'_n'] for k in keys]);ids=np.concatenate([a[k+'_source_ids'][:,0] for k in keys])
                roles=np.concatenate([np.full(len(a[k]),1 if k.endswith('bed') else 2 if k.endswith('water') else 0,np.uint8) for k in keys])
            else:raise ValueError('STORAGE')
            need(len(n)==part['faces'] and sorted(ids.tolist())==list(range(len(n))),'FACE_IDENTITIES')
            need(np.isin(n,[3,4]).all() and np.isfinite(v[np.arange(4)<n[:,None]]).all(),'FACE_GEOMETRY')
            self.raw.append({'row':row,'model':mi,'id':int(self.poses['ids'][row]),'kind':part['kind'],'lod':part['lod'],'vertices':v,'n':n,'face':ids,'role':roles,
              'world':model['frame']=='ALREADY_WORLD_UNCERTIFIED','center':np.asarray(model['center']),'matrix':np.asarray(self.poses['matrix'][row],float)})

    def verify_after(self):
        super().verify_after();verify_pins()

    def metadata(self):
        return [{'id':t['id'],'model':t['model'],'row':t['row'],'station':t['station'],'bed_faces':len(t['data']['bed'])} for t in self.targets]

    def dependencies(self):return {str(p):h for p,h in PINS.items()}
