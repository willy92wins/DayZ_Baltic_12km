from pathlib import Path
import hashlib,json,zipfile
import numpy as np

BASE=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111')
SCENE=BASE/'scene-composition-20261112/product-r1'
SCENE_SHA='12dc20c21e82c3928396f91ad77e8b9e685f395161c37f0879744f1eb4ae8566'
ROOT=BASE/'bed-boundary-20261112'
FRAMES=('raw_row','center_row','raw_column','center_column')
TARGET=19394363

def need(ok,message):
    if not ok:raise ValueError(message)

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def dump(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)

def loadz(p):
    with zipfile.ZipFile(p) as z:need(sum(x.file_size for x in z.infolist())<256*1024**2,'NPZ_CAP')
    with np.load(p,allow_pickle=False) as z:return {k:z[k] for k in z.files}

class Scene:
    def __init__(self,out,backup=False):
        self.out=Path(out);self.backup=backup;self.inputs={};self.cache={}
        if backup:(self.out/'backup').mkdir(exist_ok=False)
        p=self.pin('scene',SCENE/'scene.json',SCENE_SHA)
        self.scene=json.loads(p.read_bytes())
        b=self.scene['outputs']['bounds.npy'];p=self.pin('bounds',SCENE/'bounds.npy',b['sha256'])
        self.bounds=np.load(p,mmap_mode='r',allow_pickle=False)
        self.poses={k:np.load(self.source('poses/'+k+'.npy'),mmap_mode='r',allow_pickle=False) for k in ('ids','model','matrix')}
        rows=np.flatnonzero(self.poses['ids']==TARGET);need(len(rows)==1,'TARGET_ID');self.target_row=int(rows[0])
        need(int(self.poses['model'][self.target_row])==3579,'TARGET_MODEL')
        target=self.scene['models'][3579];need(target['instance_id']==TARGET and target['frame']=='ALREADY_WORLD_UNCERTIFIED','TARGET_FRAME')
        self.target=self.array(target['parts'][0]['input'])
        need(self.target['bed'].shape==(1520,4,3) and np.all(self.target['bed_n']==3),'TARGET_FACES')
        need(np.array_equal(self.target['bed_source_face'],self.target['bed_source_ids'][:,0]),'CATEGORY_BINDING')
        need(np.array_equal(self.target['bed'],self.target['road_bed']),'ROAD_BED_DIFFERENT')
        pts=self.target['bed'][:,:3];lo=pts.min((0,1));hi=pts.max((0,1))
        self.region=[[float(lo[0]-2),-1e9,float(lo[2]-2)],[float(hi[0]+2),1e9,float(hi[2]+2)]]
        box=np.asarray(self.region)
        self.rows=np.flatnonzero(np.all(self.bounds[:,1]>=np.floor(box[0]),axis=1)&np.all(self.bounds[:,0]<=np.ceil(box[1]),axis=1))
        need(len(self.rows)<128 and self.target_row in self.rows,'CANDIDATE_CAP')
        self.h=loadz(self.source('terrain/heights.npz'))['heights']
        fp=BASE/'water-reference-20261112/product-r0/backup/footprint.npz'
        self.fp=loadz(self.pin('pond_field',fp,'084171b0e29df5c220f9d5aab42a3dc683a2f70a07579f08cd930dfd109e716b'))
        need(self.h.shape==(2048,2048) and np.isfinite(self.h).all(),'HEIGHTS')
        self.raw=[]
        for row in self.rows:
            mi=int(self.poses['model'][row]);model=self.scene['models'][mi]
            need(not model['proxies'],'UNHANDLED_PROXY')
            need(model['frame'] in ('ALREADY_WORLD_UNCERTIFIED','LOCAL_FOUR_HYPOTHESES'),'FRAME')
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
                self.raw.append({'row':int(row),'model':mi,'id':int(self.poses['ids'][row]),'kind':part['kind'],'lod':part['lod'],'vertices':v,'n':n,'face':ids,'role':roles,
                  'world':model['frame']=='ALREADY_WORLD_UNCERTIFIED','center':np.asarray(model['center']),'matrix':np.asarray(self.poses['matrix'][row],float)})

    def pin(self,name,path,digest):
        path=Path(path);need(len(self.inputs)<128 and path.stat().st_size<=256*1024**2,'INPUT_CAP')
        need(sha(path)==digest,'PIN:'+name);record={'path':str(path),'bytes':path.stat().st_size,'sha256':digest}
        # These inputs already live in frozen prior products/backups. Copy small
        # metadata for the new unit; retain and recheck the existing large backup.
        if self.backup and record['bytes']<=2*1024**2:
            q=self.out/'backup'/(str(len(self.inputs))+path.suffix)
            with q.open('xb') as f:f.write(path.read_bytes())
            need(sha(q)==digest,'BACKUP');record['backup']=str(q)
        else:
            q=self.out/'backup'/(str(len(self.inputs))+path.suffix)
            record['backup']=str(q) if record['bytes']<=2*1024**2 and q.is_file() else str(path)
            need(sha(Path(record['backup']))==digest,'BACKUP_PIN')
        self.inputs[name]=record;return path

    def source(self,label):
        if label in self.inputs:return Path(self.inputs[label]['path'])
        r=self.scene['inputs'][label];return self.pin(label,r['path'],r['sha256'])

    def array(self,label):
        if label not in self.cache:self.cache[label]=loadz(self.source(label))
        return self.cache[label]

    def placed(self,frame,kind='Visual'):
        chunks=[]
        for raw in self.raw:
            if raw['kind']!=kind:continue
            v=raw['vertices'].copy()
            if not raw['world']:
                need(np.max(np.abs(v[np.arange(4)<raw['n'][:,None]]))<=1024 and np.max(np.abs(raw['center']))<=128 and np.max(np.abs(raw['matrix'][:9]))<=2 and np.max(np.abs(raw['matrix'][9:]))<=20000,'TRANSFORM_ERROR_BOUND')
                if frame.startswith('center'):v+=raw['center']
                m=raw['matrix'][:9].reshape(3,3)
                if frame.endswith('column'):m=m.T
                v=v@m+raw['matrix'][9:]
            chunks.append({**raw,'vertices':v})
        return chunks

    def verify_after(self):
        for r in self.inputs.values():
            p=Path(r['path']);need(p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],'INPUT_CHANGED')
            need(sha(Path(r['backup']))==r['sha256'],'BACKUP_CHANGED')

def near(a,b,tol=1e-9):
    need(np.shape(a)==np.shape(b) and np.isfinite(a).all() and np.isfinite(b).all() and np.max(np.abs(np.asarray(a)-b),initial=0)<=tol,'NUMERIC_MISMATCH')
