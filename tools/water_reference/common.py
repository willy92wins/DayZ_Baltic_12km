from pathlib import Path
import hashlib,json,zipfile
import numpy as np

BASE=Path('E:/DayZ-Baltic-Build')
DESIGN=BASE/'v30-v10/design'
ROOT=BASE/'baltic-resume-20261111/water-reference-20261112'
INPUTS=[
 ('lakes',DESIGN/'contour_lakes.geojson','d3f7dbbae37568ff9e559ead315eb77017f2360cc67dd1105aa6aae232942109'),
 ('bodies',DESIGN/'water_v3.geojson','caa333e365c2a4511f839937a9d76a5aa157a0ef925d6ee4b5efcc4ebb38f8a9'),
 ('streams',DESIGN/'streams_candidates.geojson','ad6894fd4013235d7c1b5b9913f0b4d08ee557408e4ad0f528b378e7462a313e'),
 ('profiles',DESIGN/'profiles.npz','9d69bbcb9c068f75485da639c2ec26437aa9a22ebf6e4d64624e057e2fd4029e'),
 ('anomalies',BASE/'baltic-resume-20261111/water-anomalies-20261112/product-r0/anomalies.json','f4f75e2b11f7dac5f85be47cdb2e19043a7e060fa49b8bb223bbbe4dbe14d49e'),
 ('terrain',BASE/'shape-repair-20261025/river-kit7-merged-byteexact-20261026/terrain-buried.npz','815ef8b772bfa10e9d6886d953878c24ef6819c5667ce4700c91faab992aec40'),
 ('footprint',BASE/'shape-repair-20261025/river-kit7-merged-byteexact-20261026/bury-work/fp0/footprint.npz','084171b0e29df5c220f9d5aab42a3dc683a2f70a07579f08cd930dfd109e716b')]

def need(v,message):
    if not v:raise ValueError(message)

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def pin(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}

def dump(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,ensure_ascii=False,allow_nan=False)

def load(backup=None):
    pins={};data={}
    for name,p,h in INPUTS:
        pins[name]=pin(p);need(pins[name]['sha256']==h,'PIN:'+name)
        if backup is not None:
            q=backup/(name+p.suffix)
            with p.open('rb') as src,q.open('xb') as dst:
                while b:=src.read(4*1024**2):dst.write(b)
            need(sha(q)==h,'BACKUP:'+name)
        if p.suffix=='.npz':
            with zipfile.ZipFile(p) as z:need(sum(x.file_size for x in z.infolist())<256*1024**2,'NPZ_CAP')
            keys={'terrain':['heights'],'footprint':['plane','field']}.get(name)
            with np.load(p,allow_pickle=False) as z:data[name]={k:z[k] for k in (keys or z.files)}
        else:data[name]=json.loads(p.read_bytes())
    need(data['terrain']['heights'].shape==(2048,2048),'HEIGHT_SHAPE')
    need(data['footprint']['plane'].shape==(2047,2047) and data['footprint']['field'].shape==(2047,2047,4),'FIELD_SHAPE')
    need(np.isfinite(data['terrain']['heights']).all(),'HEIGHT_FINITE')
    for p in data['profiles'].values():need(p.ndim==2 and p.shape[1]==6 and len(p)>=2 and np.isfinite(p).all(),'PROFILE')
    return pins,data

def unchanged(pins):
    for row in pins.values():need(pin(Path(row['path']))==row,'SOURCE_CHANGED')

def selected(data):
    out=[]
    for src in ('lakes','bodies','streams'):
        for i,f in enumerate(data[src]['features']):
            p=f['properties']
            if src=='lakes' and not p['body'].startswith('lake'):continue
            if src=='streams' and p['tier_m']<2500:continue
            ident=f'{src}:{i}';kind='lake' if src=='lakes' else p['class']
            semantic=p.get('body',p.get('id',p.get('osm_id')))
            out.append({'id':ident,'source_index':i,'source':src,'class':kind,'semantic_id':semantic,'properties':p,'geometry':f['geometry']})
    need(len({r['id'] for r in out})==len(out),'IDENTITY')
    return out

def rings(g):
    if g['type']=='Polygon':return [g['coordinates']]
    if g['type']=='MultiPolygon':return g['coordinates']
    raise ValueError('POLYGON_TYPE:'+g['type'])

def edge_xz(s):return [[6*c,12282-6*r] for r,c in s['vertices']]

def same(got,want,label='PRODUCT'):
    if isinstance(want,dict):
        need(isinstance(got,dict) and set(got)==set(want),label+':KEYS')
        for k in want:same(got[k],want[k],label+':'+k)
    elif isinstance(want,list):
        need(isinstance(got,list) and len(got)==len(want),label+':LENGTH')
        for a,b in zip(got,want):same(a,b,label)
    elif isinstance(want,float):need(isinstance(got,(int,float)) and np.isfinite(got) and abs(got-want)<=1e-8,label+':VALUE')
    else:need(got==want,label+':VALUE')
