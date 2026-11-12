"""Candidate-scene reader, never invokes a historical scene constructor."""
from pathlib import Path
import hashlib,importlib.util,json,sys,zipfile
import numpy as np
WORK=Path('X:/BALTIC_WORKSPACE/.codex/worktrees/stag-correction-pilot/handoff-astra-map-review-6d301c')
BASE=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111');ROOT=BASE/'cap-scene-exposure-20261112';SCENE=BASE/'bed-scene-20261112/product-r0';PAINT=BASE/'road-paint-footprint-20261112'
FRAMES=('raw_row','center_row','raw_column','center_column')
LIMITS=['Four SOURCE pose hypotheses, no native frame certification.','Vertical projected coverage only: not lateral visibility, material opacity, rendered water volume or physical traversability.','Nonplanar quads include both triangulations as possible surfaces; zero-XZ-area faces cannot cover positive projected area.','All selected Visual LODs are possible; a union is not proof they render together.','Roadway is measured separately, not an occluder or proof of a drivable road.','Black paint mask remains ambiguous with other gravel; no road/human rejection closure.']
def need(x,msg):
    if not x:raise ValueError(msg)
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def dump(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)
def module(name,p):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m

def candidate_rows(bounds,region):
    # A vertical column has no Y ceiling or floor. The old discovery used
    # +/-1e9 sentinels; verify that removing them preserves its frozen census.
    xz=(0,2)
    return np.flatnonzero(np.all(bounds[:,1,xz]>=np.floor(region[0,xz]),axis=1)&np.all(bounds[:,0,xz]<=np.ceil(region[1,xz]),axis=1))

def exact_xz_orientation(q):
    # Every finite binary float is a dyadic rational. A common power-of-two
    # denominator gives the exact sign with integers, avoiding repeated gcds.
    ratios=[float(p[j]).as_integer_ratio() for p in q for j in (0,2)]
    denominator=max(d for n,d in ratios);ax,az,bx,bz,cx,cz=[n*(denominator//d) for n,d in ratios]
    return (bx-ax)*(cz-az)-(bz-az)*(cx-ax)

DEP={PAINT/'source-r1/geometry.py':'428957371e7ead3f75420ff3d2ee26f3175bc9ed7f44f0a1025816a1c5f0fb43',PAINT/'source-r1/core.py':'777ce387b4686d53687d40853c9e6734b339c626000a042df362e215700c7ff7'}
for p,h in DEP.items():need(sha(p)==h,'ARITHMETIC_PIN')
need('core' not in sys.modules,'CORE_MODULE_COLLISION');module('core',PAINT/'source-r1/core.py');geom=module('cap_saved_geometry',PAINT/'source-r1/geometry.py')

class Inputs:
    def __init__(self):
        self.pins={};self.cache={}
        for p,h in DEP.items():self.seal(p,h)
        self.scene=read(self.seal(SCENE/'scene.json','1ee8edbea16b345202dbe923bce449f5c4137a39748f754e7f4b6b867f9d4170'))
        self.discovery=read(self.seal(WORK/'reviews/baltic-cap-scene-exposure-20261112/discovery.json','86ec16b6d7c28918f941fd175964813a7384f38627ba0601aee21a90efd82c3d'))
        self.product=read(self.seal(PAINT/'product-r0/product.json','1244c6cd1e5612b6c2f56710ec8f43e3d3e3b3e21459df104f7f88812378689c'))
        self.proof=read(self.seal(PAINT/'consumed-r1.json','fa4c1e41fefa87d9ca70007c239ca0ebe0d0d8ff4d7340095705b271f5955c2b'))
        need(self.scene['hypotheses']==list(FRAMES) and self.proof['product_sha256']==sha(PAINT/'product-r0/product.json'),'PRIOR_CONTRACT')
        self.bounds=np.load(self.seal(SCENE/'bounds.npy',self.scene['outputs']['bounds.npy']['sha256']),mmap_mode='r',allow_pickle=False)
        self.poses={k:np.load(self.source('poses/'+k+'.npy'),mmap_mode='r',allow_pickle=False) for k in ('ids','model','matrix')}
        self.h=self.array('terrain/heights.npz')['heights'];self.caps=[];self.rows=set()
        for saved in self.discovery['caps']:
            region=np.asarray(saved['region']);rows=candidate_rows(self.bounds,region)
            need(rows.tolist()==[r['row'] for r in saved['candidates']],'INSTANCE_CENSUS');self.rows.update(rows.tolist())
            identity=saved['id'];own=rows[self.poses['ids'][rows]==identity];need(len(own)==1,'CAP_INSTANCE');mi=int(self.poses['model'][own[0]]);model=self.scene['models'][mi]
            need(model['frame']=='ALREADY_WORLD_UNCERTIFIED' and model['instance_id']==identity,'CAP_FRAME')
            a=self.array(model['parts'][0]['input']);doc=[v for v in self.product['caps'] if v['id']==identity];need(len(doc)==1,'CAP_PRODUCT')
            cat=doc[0]['category'];hit=a['source_category']==cat;v=a['bed'][hit,:3];ids=a['bed_source_ids'][hit,0];need(v.shape==(608,3,3) and len(set(ids.tolist()))==608,'CAP_FACES')
            lods=[p['lod'] for p in model['parts'] if p['kind']=='Visual'];need(len(lods)==1,'CAP_VISUAL_LOD')
            need(model['parts'][0]['kind']=='Visual' and model['parts'][0]['lod']==lods[0],'CAP_PART')
            self.caps.append({'id':identity,'row':int(own[0]),'model':mi,'lod':lods[0],'category':cat,'vertices':v,'face_ids':ids,'region':region,'rows':rows,'product':doc[0]})
        need(len(self.rows)==49 and len(self.caps)==4,'SCOPE');self.raw=[]
        for ri in sorted(self.rows):self.load_row(ri)
        self.verify()
    def seal(self,p,h):
        p=Path(p);need(p.stat().st_size<=256*1024**2 and sha(p)==h,'PIN:'+str(p));r={'path':str(p),'bytes':p.stat().st_size,'sha256':h};need(str(p) not in self.pins or self.pins[str(p)]==r,'PIN_CONFLICT');self.pins[str(p)]=r;return p
    def source(self,label):
        r=self.scene['inputs'][label];p=Path(r['path'])
        if str(p) not in self.pins:self.seal(p,r['sha256'])
        need(p.stat().st_size==r['bytes'],'SOURCE_SIZE');return p
    def array(self,label):
        if label not in self.cache:
            p=self.source(label)
            with zipfile.ZipFile(p) as z:need(sum(r.file_size for r in z.infolist())<256*1024**2,'NPZ_CAP')
            with np.load(p,allow_pickle=False) as z:self.cache[label]={k:z[k] for k in z.files}
        return self.cache[label]
    def load_row(self,ri):
        mi=int(self.poses['model'][ri]);m=self.scene['models'][mi];need(not m['proxies'] and m['frame'] in ('ALREADY_WORLD_UNCERTIFIED','LOCAL_FOUR_HYPOTHESES'),'MODEL_CONTRACT')
        for p in m['parts']:
            a=self.array(p['input']);storage=p['storage']
            if storage=='indexed':v=a['vertices'][a['faces']];n=a['n'];ids=np.arange(len(n));role=np.zeros(len(n),dtype='uint8')
            elif storage=='selected':
                lo,hi=p['rows'];v=a['vertices'][lo:hi];meta=a['meta'][lo:hi];n=meta['vertices'];ids=meta['face'];role=np.full(len(n),2,dtype='uint8');need(np.all(meta['model']==mi),'SELECTED_MODEL')
            elif storage=='world_groups':
                keys=p['keys'];v=np.concatenate([a[k] for k in keys]);n=np.concatenate([a[k+'_n'] for k in keys]);ids=np.concatenate([a[k+'_source_ids'][:,0] for k in keys]);role=np.concatenate([np.full(len(a[k]),1 if k.endswith('bed') else 2 if k.endswith('water') else 0,dtype='uint8') for k in keys])
            else:raise ValueError('STORAGE')
            need(p['kind'] in ('Visual','Roadway') and len(n)==p['faces'] and sorted(ids.tolist())==list(range(len(n))) and np.isin(n,[3,4]).all() and np.isfinite(v[np.arange(4)<n[:,None]]).all(),'FACES')
            self.raw.append(dict(row=ri,id=int(self.poses['ids'][ri]),model=mi,kind=p['kind'],lod=p['lod'],v=v,n=n,face=ids,role=role,world=m['frame']=='ALREADY_WORLD_UNCERTIFIED',center=m['center'],matrix=self.poses['matrix'][ri]))
    def placed(self,cap,frame,independent=False):
        arrays=[];identities=[];kinds=[];roles=[];vertical=0;quads=0;float_vertical=0;total=0;disagreements=[]
        for a in self.raw:
            if a['row'] not in cap['rows']:continue
            v=a['v'].astype(float).copy()
            need(np.isfinite(v[np.arange(4)<a['n'][:,None]]).all(),'LOCAL_FINITE')
            if not a['world']:
                matrix=np.asarray(a['matrix'],float);center=np.asarray(a['center']) if frame.startswith('center') else np.zeros(3);m=matrix[:9].reshape(3,3)
                if frame.endswith('column'):m=m.T
                if independent:
                    old=v.copy()
                    for fi in range(len(v)):
                        for vi in range(4):
                            p=[float(old[fi,vi,j])+float(center[j]) for j in range(3)]
                            for j in range(3):v[fi,vi,j]=((p[0]*float(m[0,j])+p[1]*float(m[1,j]))+p[2]*float(m[2,j]))+float(matrix[9+j])
                else:
                    old=v+center;v=np.stack([old[:,:,0]*m[0,j]+old[:,:,1]*m[1,j]+old[:,:,2]*m[2,j]+matrix[9+j] for j in range(3)],axis=-1)
            for ix in range(len(v)):
                variants=[(0,1,2)] if a['n'][ix]==3 else [(0,1,2),(0,2,3),(0,1,3),(1,2,3)]
                quads+=int(a['n'][ix]==4)
                for variant,indices in enumerate(variants):
                    q=v[ix,list(indices)];xz=q[:,[0,2]];float_det=np.linalg.det(np.stack([xz[1]-xz[0],xz[2]-xz[0]]));float_vertical+=int(float_det==0);total+=1
                    if independent:
                        det=exact_xz_orientation(q)
                        if (det==0)!=(float_det==0):disagreements.append({'key':[0 if a['kind']=='Visual' else 1,a['id'],a['lod'],int(a['face'][ix]),variant],'float_vertical':bool(float_det==0),'exact_vertical':bool(det==0),'triangle':q.tolist()})
                    else:det=float_det
                    if det==0:vertical+=1;continue
                    arrays.append(q);identities.append([a['id'],a['lod'],int(a['face'][ix]),variant]);kinds.append(0 if a['kind']=='Visual' else 1);roles.append(int(a['role'][ix]))
        arr=np.asarray(arrays,dtype=float).reshape(-1,3,3);need(np.isfinite(arr).all(),'PLACEMENT')
        return dict(tri=arr,key=identities,kind=np.asarray(kinds),role=np.asarray(roles),lo=arr[:,:,[0,2]].min(1),hi=arr[:,:,[0,2]].max(1),vertical=vertical,quads=quads,float_triangles=total-float_vertical,float_vertical=float_vertical,classification_disagreements=disagreements)
    def verify(self):
        for r in self.pins.values():need(Path(r['path']).stat().st_size==r['bytes'] and sha(r['path'])==r['sha256'],'INPUT_CHANGED')
    def backup(self,out):
        rows=[]
        with zipfile.ZipFile(out/'backup.zip','x',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
            for i,r in enumerate(self.pins.values()):
                name=f'{i:03d}/'+Path(r['path']).name;z.write(r['path'],name);rows.append({**r,'member':name})
        dump(out/'backup.json',{'archive_sha256':sha(out/'backup.zip'),'rows':rows});self.backup_ok(out)
    def backup_ok(self,out):
        b=read(out/'backup.json');need(sha(out/'backup.zip')==b['archive_sha256'],'BACKUP_SHA');need(len(b['rows'])==len(self.pins) and {r['path'] for r in b['rows']}==set(self.pins),'BACKUP_DOMAIN')
        with zipfile.ZipFile(out/'backup.zip') as z:
            need(len(z.infolist())==len(b['rows']),'BACKUP_MEMBERS')
            for r in b['rows']:
                need({k:r[k] for k in ('path','bytes','sha256')}==self.pins[r['path']] and z.getinfo(r['member']).file_size==r['bytes'],'BACKUP_IDENTITY')
                with z.open(r['member']) as f:need(hashlib.file_digest(f,'sha256').hexdigest()==r['sha256'],'BACKUP_BYTES')
