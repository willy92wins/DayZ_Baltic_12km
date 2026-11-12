"""Bind current SOURCE geometry, never the historical Inputs constructor."""
from pathlib import Path
from fractions import Fraction as F
from types import SimpleNamespace
import hashlib,importlib.util,json,math,sys
import numpy as np

BASE=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111')
ROOT=BASE/'cap-surface-correction-20261112'
SCENE=BASE/'bed-scene-20261112/product-r0'
OLD=Path('E:/DayZ-Baltic-Build/shape-repair-20261025')
CAPS={19394363:'CAP_START',19394388:'CAP_END',19394389:'CAP_START',19394397:'CAP_END'}
MARGIN=F(3,100)
PINS={SCENE/'scene.json':'1ee8edbea16b345202dbe923bce449f5c4137a39748f754e7f4b6b867f9d4170',
      BASE/'bed-correction-20261112/product-r0/candidate.json':'72b0e6429d9f4a6349e5df394131ad5febafb84afd186a132d8e814466d354d9',
      BASE/'bed-correction-20261112/product-r0/consumed-r1.json':'a60e0e8cf6a3d48d8e86a3ec60987a34de3bc1312e1d6dadf8ab3ccdc8625215',
      OLD/'pilot-kit7-fc-20261026/author-report.json':'0beecfa25ab76f091427db834237e89bb1adc87af28107f675989409d8d3dbcb'}
DEPS=BASE/'bed-correction-20261112/source-r2'
DEP_PINS={'domain.py':'fd55ad160076b5b4ae01a4cd4d275ac98127840afed95d11b46ff61d10ef66b7',
          'codec.py':'db19879f1c19e033122c3f0cf6ee7d0248f3457074f5de86ad4cf9410e9e0525',
          'patch.py':'85bb01fd6f734938b81924489a491cdb89508e37ad5b7dfc79394f35b769233a',
          'consume.py':'279ed5426d1aa919aa888438736d40f303fc307270f7927e172e48c96d437c1d'}

def need(ok,why):
    if not ok:raise ValueError(why)
def read(p):return json.loads(Path(p).read_bytes())
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p):return {'path':str(p),'bytes':Path(p).stat().st_size,'sha256':sha(p)}
def dump(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)
def packed(x):return [x.numerator,x.denominator]
def norm(s):return s.replace('\\','/').lower()
def loadz(p):
    with np.load(p,allow_pickle=False) as z:return {k:z[k] for k in z.files}
def module(name,p):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def dependencies():
    for name,h in DEP_PINS.items():need(sha(DEPS/name)==h,'DEPENDENCY:'+name)
    saved=sys.path.copy();sys.path.insert(0,str(DEPS))
    try:
        domain=module('domain',DEPS/'domain.py');module('codec',DEPS/'codec.py')
        patch=module('cap_surface_patch',DEPS/'patch.py');consumer=module('cap_surface_mlod_check',DEPS/'consume.py')
    finally:sys.path[:]=saved
    return domain,patch,consumer

class Inputs:
    def __init__(self):
        self.pins={};self.records={};self.targets={};self.products={}
        for p,h in PINS.items():self.seal(p,h)
        self.scene=read(SCENE/'scene.json');candidate=read(list(PINS)[1]);previous=read(list(PINS)[2])
        need(previous['status']=='BED_BOUNDARY_CORRECTION_MLOD_VERIFIED' and previous['candidate_sha256']==PINS[list(PINS)[1]],'PRIOR_GATE')
        changed={r['id']:r for r in candidate['models']}
        author={norm(r['model']):r for r in read(list(PINS)[3])['instances']}
        domain,self.patch,self.consumer=dependencies();self.domain=domain
        for name,h in DEP_PINS.items():self.seal(DEPS/name,h)
        for p,h in domain.PINS.items():self.seal(p,h)
        models={m.get('instance_id'):m for m in self.scene['models'] if 'instance_id' in m}
        for site,(h,rh) in domain.PRODUCTS.items():
            a=BASE/'bed-assemblies-20261112'/(site+'-r0')/'assembly.json';self.seal(a,h);self.products[site]=read(a);self.targets[site]=[]
            for t in self.products[site]['targets']:
                identity=t['id'];m=models[identity];name=m['name'];original=author[name]
                need(m['frame']=='ALREADY_WORLD_UNCERTIFIED' and m['instances']==1 and not m['proxies'],'POSE_SCOPE')
                labels={v['input'] for v in m['parts']};need(len(labels)==1,'MODEL_INPUT');label=labels.pop();npz=self.scene['inputs'][label];self.seal(npz['path'],npz['sha256']);data=loadz(npz['path'])
                need(np.array_equal(data['bed'],data['road_bed']) and (data['bed_n']==3).all(),'BED_ROADWAY')
                c=changed.get(identity);path=Path(c['path']) if c else OLD/'pilot-kit7-fc-20261026/source'/name;h=c['sha256'] if c else original['sha256'];self.seal(path,h)
                need(not c or c['origin']==original['origin'],'ORIGIN_CHANGED')
                row={**t,'data':data};self.targets[site].append(row)
                self.records[identity]={'name':name,'origin':original['origin'],'mlod':str(path),'sha256':h,'site':site,'target':row,'npz':npz['path'],'label':label,'model':m}
        need(set(self.records)==set(range(19394363,19394398)),'MODEL_CENSUS')
        p=self.scene['inputs']['terrain/heights.npz'];self.seal(p['path'],p['sha256']);need(p['sha256']=='16873c39505aff39533584d329256f6bf7625e27d2ab73da6dbd567c8c929911','HEIGHT_BINDING');self.h=loadz(p['path'])['heights']
        p=self.products['cont65']['inputs']['pond_field'];self.seal(p['path'],p['sha256']);self.fp=loadz(p['path'])
        need(self.h.shape==(2048,2048) and np.isfinite(self.h).all(),'HEIGHTS')
        self.caps=[]
        for identity,category in CAPS.items():
            data=self.records[identity]['target']['data'];rows=np.flatnonzero(data['source_category']==category)
            need(len(rows)==608 and len(set(data['bed_source_ids'][rows,0].tolist()))==608,'CAP_CENSUS')
            self.caps.append({'id':identity,'category':category,'rows':rows,'faces':data['bed'][rows,:3],'face_ids':data['bed_source_ids'][rows,0]})
    def seal(self,p,h):
        p=Path(p);r=pin(p);need(r['sha256']==h,'INPUT:'+str(p));need(str(p) not in self.pins or self.pins[str(p)]==r,'PIN_CONFLICT');self.pins[str(p)]=r
    def verify(self):
        for p,r in self.pins.items():need(sha(p)==r['sha256'],'INPUT_CHANGED:'+p)
        self.domain.verify_pins();self.domain.deps.verify_pins()
    def backup(self,out):
        d=out/'backup';d.mkdir();rows=[]
        for i,(p,r) in enumerate(self.pins.items()):
            q=d/(f'{i:03d}-'+Path(p).name)
            with Path(p).open('rb') as f,q.open('xb') as g:
                while block:=f.read(4*1024**2):g.write(block)
            need(sha(q)==r['sha256'],'BACKUP');rows.append({'source':p,**pin(q)})
        dump(out/'backup.json',rows)
    def check_backup(self,out):
        rows=read(out/'backup.json');need(len(rows)==len(self.pins) and {r['source'] for r in rows}==set(self.pins),'BACKUP_CENSUS')
        for r in rows:need(r['sha256']==self.pins[r['source']]['sha256'] and sha(r['path'])==r['sha256'],'BACKUP_BYTES')
    def boundaries(self,site):return self.domain.geom.boundary_expected(SimpleNamespace(targets=self.targets[site]))

def moved_arrays(data,moves):
    out={k:v.copy() for k,v in data.items()}
    for key in ('bed','road_bed','source_grid'):
        a=out[key].reshape(-1,3);old=data[key].reshape(-1,3)
        for p,steps in moves.items():a[np.all(old==p,axis=1),1]-=steps/512
    return out
