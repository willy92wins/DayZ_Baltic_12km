"""Pinned source inventory for the complete source Visual/Roadway scene."""
from pathlib import Path
import hashlib,json,sys,zipfile
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bounds import need
BASE=Path('E:/DayZ-Baltic-Build')
OLD=BASE/'shape-repair-20261025';NEW=BASE/'baltic-resume-20261111'
VIS=NEW/'visual-geometry-20261112/product-r2';POSE=NEW/'scene-poses-20261112/product'
Q03_SHA='aa8d3ace483967ac5dec430f6a0e6e99cc7fed27196b16ac480040433454b060'
VIS_SHA='7da828f0794c15a731f595516ea2fade12469eb1109e4f89af2a9e7544983691'
POSE_SHA='196a4dcbd9edcbff39755d59b35d9ae1d3880fbc0d79f2c83197d032e475a02c'

def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def dump(path,obj):
    with path.open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2,allow_nan=False)

def npz(path):
    with zipfile.ZipFile(path) as z:need(sum(v.file_size for v in z.infolist())<=128*1024**2,'NPZ_CAP')
    with np.load(path,allow_pickle=False) as z:return {k:z[k] for k in z.files}

def check_faces(vertices,n,ordinals,sections,total,section_counts):
    need(vertices.shape==(len(n),4,3) and np.isin(n,[3,4]).all(),'FACES')
    need(sorted(np.asarray(ordinals).tolist())==list(range(total)),'FACE_COVERAGE')
    need(np.all((sections>=0)&(sections<len(section_counts))),'FACE_SECTION')
    need(np.bincount(sections,minlength=len(section_counts)).tolist()==section_counts,'SECTION_COUNTS')
    mask=np.arange(4)<n[:,None];points=vertices[mask]
    need(np.isfinite(points).all(),'FACE_FINITE');return points

def check_pose_ids(ids):
    need(ids.ndim==1 and len(np.unique(ids))==len(ids),'POSE_ID_UNIQUE')

def check_pilot_info(info,name):
    need(info['name']==name and not info['proxies'],'PILOT_PROXIES')

class Sources:
    def __init__(self,out,create=False):
        self.out=Path(out);self.create=create;self.inputs={}
        if create:(self.out/'backup').mkdir(exist_ok=False)
        q=self.pin('legacy/index.json',OLD/'q03b6-saved-selected-index-20261029/report.json',Q03_SHA,8*1024**2,True)
        self.old_pins={r['label']:r for r in json.loads(q.read_bytes())['sources']}
        self.cat=json.loads(self.old('deployed-surface-prototypes-20261028/model-catalog.json').read_bytes())
        need(len(self.cat)==5509 and [x['index'] for x in self.cat]==list(range(5509)),'CATALOG')
        self.sections={v['index']:v for v in json.loads(self.old('deployed-surface-prototypes-20261028/model-sections.json').read_bytes())}
        self.surface=npz(self.old('deployed-surface-prototypes-20261028/surface-prototypes.npz'))
        meta=self.surface['meta'];direct=np.flatnonzero((meta['proxy']==-1)&(meta['model']==meta['source_model']))
        keys=meta['model'][direct].astype(np.int64)*2+meta['kind'][direct]
        order=np.argsort(keys,kind='stable');ordered=direct[order];keys=keys[order]
        self.runs={int(keys[part[0]]):ordered[part] for part in np.split(np.arange(len(order)),np.flatnonzero(np.diff(keys))+1)}
        pilots=json.loads(self.old('pilot-visible-surface-extraction-20261028/models.json').read_bytes())
        self.pilots={p['model_index']:p for p in pilots};need(len(self.pilots)==201,'PILOT_COUNT')
        self.visual=json.loads(self.pin('current/geometry.json',VIS/'geometry.json',VIS_SHA,1024**2).read_bytes())
        proof=json.loads(self.pin('current/consumed.json',VIS/'consumed-r3.json','a6d7827ba670d18356ac698a688510cef0f9504b69db22d659201fa8bea0ba1c',65536).read_bytes())
        need(proof['geometry_sha256']==VIS_SHA and proof['roots']==88 and proof['models']==94,'VISUAL_PROOF')
        self.native={m['root_index']:m for m in self.visual['models'] if m['root_index'] is not None}
        self.children=sorted((m for m in self.visual['models'] if m['root_index'] is None),key=lambda m:m['name'])
        need(len(self.native)==88 and len(self.children)==6,'NATIVE_SCOPE')
        self.names={r['name']:r['index'] for r in self.cat}
        for i,m in enumerate(self.children):need(m['name'] not in self.names,'CHILD_DUPLICATE');self.names[m['name']]=5509+i
        self.native.update({5509+i:m for i,m in enumerate(self.children)})
        pm=json.loads(self.pin('poses/manifest.json',POSE/'manifest.json',POSE_SHA,65536).read_bytes())
        pp=json.loads(self.pin('poses/consumed.json',POSE/'consumed-r0.json','cf2d49840927f285bb5553b151e8872cfcccd296ba6a95c786d34c9a3de755b7',65536).read_bytes())
        need(pp['manifest_sha256']==POSE_SHA and pp['count']==2578398 and pp['reference_exact']==17818,'POSE_PROOF')
        self.poses={}
        for key in ('ids','model','matrix','shape','reserved'):
            pin=pm['outputs'][key+'.npy'];path=self.pin('poses/'+key+'.npy',POSE/(key+'.npy'),pin['sha256'],128*1024**2)
            self.poses[key]=np.load(path,mmap_mode='r',allow_pickle=False)
        need(self.poses['matrix'].shape==(2578398,12) and self.poses['ids'].shape==(2578398,),'POSE_SCOPE')
        check_pose_ids(self.poses['ids'])
        need(np.bincount(self.poses['model'],minlength=5509).tolist()==[v['instances'] for v in self.cat],'POSE_COUNTS')
        h=self.pin('terrain/heights.npz',OLD/'q03c2a-height-view-20261029/heights-view.npz','16873c39505aff39533584d329256f6bf7625e27d2ab73da6dbd567c8c929911',16*1024**2,True)
        self.heights=npz(h)['heights'];need(self.heights.shape==(2048,2048) and self.heights.dtype==np.dtype('<f4') and np.isfinite(self.heights).all(),'TERRAIN')
        self.bindings=json.loads(self.pin('roads/bindings.json',NEW/'q05-edge-bindings-20261112/product-r0/bindings.json','790075fbb0ffa4d47fb651f783099677cb1118dc3e6a87dd253f3c67a6cab345',2*1024**2,True).read_bytes())
        self._last=None;self._bundles=None

    def pin(self,label,path,digest,cap,backup=False):
        need(label not in self.inputs and len(self.inputs)<384,'INPUT_LABEL_OR_CAP')
        path=Path(path);before=path.stat();need(before.st_size<=cap<=256*1024**2,'INPUT_SIZE')
        need(sha(path)==digest,'INPUT_PIN:'+label);read_path=path
        if backup:
            need(not label.startswith('/') and '..' not in label.split('/') and ':' not in label,'BACKUP_LABEL')
            read_path=self.out/'backup'/label
            if self.create:
                read_path.parent.mkdir(parents=True,exist_ok=True)
                with read_path.open('xb') as f:f.write(path.read_bytes())
            need(read_path.stat().st_size==before.st_size and sha(read_path)==digest,'BACKUP_PIN')
        after=path.stat();need((before.st_ino,before.st_size,before.st_mtime_ns)==(after.st_ino,after.st_size,after.st_mtime_ns),'INPUT_CHANGED')
        self.inputs[label]={'source':str(path),'path':str(read_path),'bytes':before.st_size,'sha256':digest};return read_path

    def old(self,label):
        key='legacy/'+label
        if key in self.inputs:return Path(self.inputs[key]['path'])
        p=self.old_pins[label];return self.pin(key,OLD/label,p['sha256'],max(p['bytes'],1),True)

    def bundles(self,index):
        if index==self._last:return self._bundles
        bundles=[]
        if index in self.native:
            model=self.native[index]
            for lod in model['lods']:
                if lod['kind'] not in ('Visual','Roadway'):continue
                label='current/'+lod['file']
                path=Path(self.inputs[label]['path']) if label in self.inputs else self.pin(label,VIS/lod['file'],lod['sha256'],128*1024**2)
                a=npz(path);faces=a['vertices'][a['faces']];n=a['n']
                need(len(n)==lod['faces'] and np.isin(n,[3,4]).all(),'CURRENT_FACES')
                points=faces[np.arange(4)<n[:,None]];need(np.isfinite(points).all(),'CURRENT_FINITE')
                desc={'kind':lod['kind'],'input':label,'storage':'indexed','lod':lod['index'],'faces':len(n),'sections':lod['sections']}
                bundles.append((desc,points))
        elif self.cat[index]['group']=='custom_pond':
            info=self.sections[index];need(info['name']==self.cat[index]['name'] and not info['proxies'],'POND_INFO')
            vi=min((v for v in info['lods'] if 0<=v['resolution']<1000),key=lambda v:v['resolution'])
            for kind,kind_id,res in [('Visual',1,vi['resolution']),('Roadway',0,3000000028082176.0)]:
                lods=[v for v in info['lods'] if v['resolution']==res];need(len(lods)==1,'POND_LOD');lod=lods[0]
                rows=self.runs[index*2+kind_id];need(np.all(np.diff(rows)==1),'POND_CONTIGUITY')
                meta=self.surface['meta'][rows];need(np.all(meta['lod']==lod['index']),'POND_LOD_INDEX')
                points=check_faces(self.surface['vertices'][rows],meta['vertices'],meta['face'],meta['section'],lod['faces'],[s['faces'] for s in lod['sections']])
                bundles.append(({'kind':kind,'input':'legacy/deployed-surface-prototypes-20261028/surface-prototypes.npz','storage':'selected','rows':[int(rows[0]),int(rows[-1])+1],
                  'lod':lod['index'],'faces':len(rows),'sections':lod['sections']},points))
        elif self.cat[index]['group']=='custom_pilot':
            model=self.pilots[index];need(model['model']==self.cat[index]['name'],'PILOT_NAME')
            check_pilot_info(self.sections[index],model['model'])
            label='pilot-visible-surface-extraction-20261028/'+model['file'];a=npz(self.old(label))
            for kind,keys,section_info in [('Visual',('bed','water','unknown'),model['sections'][0]),('Roadway',('road_bed','road_water','road_unknown'),model['sections'][1])]:
                need((0<=section_info['resolution']<1000) if kind=='Visual' else section_info['resolution']==3000000028082176.0,'PILOT_LOD')
                vertices=np.concatenate([a[k] for k in keys]);n=np.concatenate([a[k+'_n'] for k in keys]);ids=np.concatenate([a[k+'_source_ids'] for k in keys])
                sections=section_info['sections'];points=check_faces(vertices,n,ids[:,0],ids[:,1],sum(s['faces'] for s in sections),[s['faces'] for s in sections])
                bundles.append(({'kind':kind,'input':'legacy/'+label,'storage':'world_groups','keys':list(keys),'lod':section_info['lod'],
                  'faces':len(n),'sections':sections},points))
        else:raise ValueError('MODEL_WITHOUT_GEOMETRY:'+str(index))
        need(any(d['kind']=='Visual' and len(p)>0 for d,p in bundles),'MISSING_VISUAL')
        self._last=index;self._bundles=bundles;return bundles

    def describe(self,index):
        row=self.cat[index] if index<5509 else {'index':index,'name':self.children[index-5509]['name'],'group':'proxy','instances':0}
        bundles=self.bundles(index);world=row['group']=='custom_pilot'
        if index in self.native:
            n=self.native[index];need(n['name']==row['name'],'NATIVE_NAME_BINDING');center=n['center'];proxies=[{'target':self.names[p['model']],'model':p['model'],'matrix':p['matrix'],'kind':l['kind'],'slot':i}
              for l in n['lods'] if l['kind'] in ('Visual','Roadway') for i,p in enumerate(l['proxies'])]
        else:
            center=[0.,0.,0.] if world else self.sections[index]['center'];proxies=[]
        return {'index':index,'name':row['name'],'group':row['group'],'instances':row['instances'],
          'frame':'ALREADY_WORLD_UNCERTIFIED' if world else 'LOCAL_FOUR_HYPOTHESES',
          'epoch':'installed-2026-11-12' if index in self.native else 'historical-2026-10-28',
          'instance_id':self.pilots[index]['instance_id'] if world else None,'center':center,'proxies':proxies,
          'parts':[d for d,p in bundles]}

    def verify_after(self):
        checked={}
        for value in self.inputs.values():
            for key in ('path','source'):
                p=Path(value[key])
                if p in checked:need(checked[p]==value['sha256'],'ALIAS_PIN');continue
                need(p.stat().st_size==value['bytes'] and sha(p)==value['sha256'],'INPUT_CHANGED_AFTER');checked[p]=value['sha256']
