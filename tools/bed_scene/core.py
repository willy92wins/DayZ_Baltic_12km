"""Inputs and invariants for the eight-model SOURCE scene delta only."""
from pathlib import Path
import hashlib, importlib.util, io, json, sys, zipfile
import numpy as np
BASE=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111'); ROOT=BASE/'bed-scene-20261112'
SCENE=BASE/'scene-composition-20261112/product-r1'
META='legacy/pilot-visible-surface-extraction-20261028/models.json'
IDS={19394389,19394392,19394393,19394394,19394395,19394396,19394397,19394363}
PY3D=Path('X:/BALTIC_WORKSPACE/DayZ-Modding-Knowledge-Pack/tools/py3d/py3d/__init__.py')
PY3D_SHA='47bf1432cc2b07712218fe8342cb3afd66718dd863f27438e67153691a3c089e'
PINS={SCENE/'scene.json':'12dc20c21e82c3928396f91ad77e8b9e685f395161c37f0879744f1eb4ae8566',
 SCENE/'consumed-r1.json':'308f8779262aed263daca78c61f0d102cb35727d8aaf5a72665ae7c3d4ebbfab',
 BASE/'bed-correction-20261112/product-r0/candidate.json':'72b0e6429d9f4a6349e5df394131ad5febafb84afd186a132d8e814466d354d9',
 BASE/'bed-correction-20261112/product-r0/consumed-r1.json':'a60e0e8cf6a3d48d8e86a3ec60987a34de3bc1312e1d6dadf8ab3ccdc8625215',
 BASE/'bed-compiled-20261112/run-r1/candidate/runtime-r3/consumed-r1.json':'7c886970d24b51346cd8e1152ca37eb701dbbd8c2e8699a7b65b09d2be8eee88',
 BASE/'bed-package-20261112/consumed-r1.json':'b335a2bcc09ca271a8860a55ea360a5388b0c70410dc09884599199957e5383d'}
def need(ok,why):
    if not ok:raise ValueError(why)
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p):return {'path':str(p),'bytes':Path(p).stat().st_size,'sha256':sha(p)}
def check(row):
    p=Path(row['path']);need(p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],'PIN:'+str(p));return p
def read(p):return json.loads(Path(p).read_bytes())
def dump(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)
def loadz(p):
    with zipfile.ZipFile(p) as z:need(sum(v.file_size for v in z.infolist())<=16*1024**2,'NPZ_CAP')
    with np.load(p,allow_pickle=False) as z:return {k:z[k] for k in z.files}
def equal(a,b):return a.dtype==b.dtype and a.shape==b.shape and np.array_equal(a,b,equal_nan=True) if a.dtype.kind=='f' else a.dtype==b.dtype and a.shape==b.shape and np.array_equal(a,b)
def norm(s):return s.replace('\\','/').lower()
def module(name,p):
    spec=importlib.util.spec_from_file_location(name,p);v=importlib.util.module_from_spec(spec);sys.modules[name]=v;spec.loader.exec_module(v);return v
def copy_file(p,q):
    need(not q.exists(),'OUTPUT_EXISTS');q.parent.mkdir(parents=True,exist_ok=True)
    with Path(p).open('rb') as src,q.open('xb') as dst:
        while chunk:=src.read(4*1024**2):dst.write(chunk)
    need(sha(p)==sha(q),'COPY');return pin(q)
def backup_ok(rows,expected):
    need(len(rows)==len(expected) and {r['source'] for r in rows}==set(expected),'BACKUP_DOMAIN')
    for r in rows:
        p=Path(r['source']);q=check(r);need(not q.is_symlink() and not (getattr(q.lstat(),'st_file_attributes',0)&0x400) and q.resolve()!=p.resolve() and not q.samefile(p),'BACKUP_ALIAS')
        need(r['sha256']==expected[str(p)]['sha256'] and r['bytes']==expected[str(p)]['bytes'],'BACKUP_CONTENT')
def verify_pose(matrix,origin,compiled):
    need(np.array_equal(matrix[:9],np.eye(3).ravel()),'POSE_ROTATION')
    want=(np.asarray(origin)+np.asarray(compiled['center'])).astype('<f4').astype(float)
    need(np.array_equal(matrix[9:],compiled['position']) and np.array_equal(want,compiled['position']),'POSE_ORIGIN_CENTER')

class Inputs:
    def __init__(self):
        self.pins={}
        for p,h in PINS.items():self.seal(p,h)
        self.scene=read(SCENE/'scene.json');self.candidate=read(BASE/'bed-correction-20261112/product-r0/candidate.json')
        self.compiled=read(BASE/'bed-compiled-20261112/run-r1/candidate/runtime-r3/consumed-r1.json')
        self.package=read(BASE/'bed-package-20261112/consumed-r1.json')
        need(read(SCENE/'consumed-r1.json')['status']=='SCENE_SOURCE_INDEX_VERIFIED','BASE_GATE')
        need(self.compiled['status']=='COMPILED_BED_GEOMETRY_AND_POSE_VERIFIED' and not self.compiled['pose_changes'],'COMPILED_GATE')
        need(self.package['status']=='CORRECTED_BED_PBO_VERIFIED' and self.package['candidate_consumer_sha256']==PINS[BASE/'bed-compiled-20261112/run-r1/candidate/runtime-r3/consumed-r1.json'],'PACKAGE_GATE')
        need(self.package['artifact']['sha256']=='3fdd6297bd2da354d07ca088a6ffcaf9290490704f785329fd9a13a10311ab83','PACKAGE_IDENTITY')
        need(len(self.candidate['models'])==8 and {r['id'] for r in self.candidate['models']}==IDS,'TARGET_DOMAIN')
        need(len(self.compiled['models'])==8 and {r['id'] for r in self.compiled['models']}==IDS,'COMPILED_DOMAIN')
        for r in self.scene['inputs'].values():self.seal(r['path'],r['sha256'],r['bytes'])
        for name,r in self.scene['outputs'].items():self.seal(SCENE/name,r['sha256'],r['bytes'])
        self.seal(SCENE/'queries.json','490dd868da5b168055422c0ab625f419bc118228237f0eab5129dddd3e4b37ac')
        self.seal(self.package['artifact']['path'],self.package['artifact']['sha256'],self.package['artifact']['bytes'])
        self.meta=read(self.scene['inputs'][META]['path']);self.targets=[]
        compiled={r['id']:r for r in self.compiled['models']};meta={r['instance_id']:r for r in self.meta}
        self.poses={k:np.load(self.scene['inputs']['poses/'+k+'.npy']['path'],mmap_mode='r',allow_pickle=False) for k in ('ids','model','matrix')}
        for c in self.candidate['models']:
            identity=c['id'];m=meta[identity];model=self.scene['models'][m['model_index']];linked=compiled[identity]
            need(norm(c['name'])==model['name']==m['model']==norm(linked['name']) and model['instance_id']==identity,'MODEL_IDENTITY')
            need(model['frame']=='ALREADY_WORLD_UNCERTIFIED' and model['instances']==1 and not model['proxies'],'FRAME')
            need(linked['source']['sha256']==c['sha256'] and linked['pose']['unchanged'],'CANDIDATE_LINK')
            pay=self.package['payloads'][Path(c['name']).name];need(pay['sha256']==linked['compiled']['sha256'] and pay['bytes']==linked['compiled']['bytes'],'PBO_LINK')
            self.seal(c['path'],c['sha256'],c['bytes']);self.seal(linked['compiled']['path'],linked['compiled']['sha256'],linked['compiled']['bytes'])
            label=model['parts'][0]['input'];need(all(p['input']==label for p in model['parts']) and self.scene['inputs'][label]['sha256']==m['sha256'],'NPZ_LINK')
            rows=np.flatnonzero(self.poses['ids']==identity);need(len(rows)==1 and int(self.poses['model'][rows[0]])==m['model_index'],'POSE_BINDING')
            verify_pose(self.poses['matrix'][rows[0]],c['origin'],linked)
            self.targets.append({'candidate':c,'meta':m,'model':model,'label':label,'row':int(rows[0])})
        self.moves={tuple(r['before']):tuple(r['after']) for r in self.candidate['moves']}
        need(len(self.moves)==len(self.candidate['moves'])==26,'MOVE_DOMAIN')
        for a,b in self.moves.items():need(a[0]==b[0] and a[2]==b[2] and b[1]<a[1],'Y_ONLY')
    def seal(self,p,h,size=None):
        p=Path(p);r=pin(p);need(r['sha256']==h and (size is None or r['bytes']==size),'INPUT:'+str(p))
        if str(p) in self.pins:need(self.pins[str(p)]==r,'PIN_CONFLICT')
        self.pins[str(p)]=r;return p
    def verify(self):
        for r in self.pins.values():check(r)
    def backup_sources(self):
        paths=list(PINS)+[SCENE/'bounds.npy',SCENE/'prototypes.npz',SCENE/'queries.json',Path(self.scene['inputs'][META]['path'])]
        paths += [Path(self.scene['inputs'][t['label']]['path']) for t in self.targets]
        return {str(p):self.pins[str(p)] for p in paths}
