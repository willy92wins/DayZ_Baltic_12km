from pathlib import Path
import hashlib,json,zipfile
import numpy as np
OLD=Path('E:/DayZ-Baltic-Build/shape-repair-20261025')
ROOT=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111/water-anomalies-20261112')
AUTHOR=Path(r'X:/BALTIC_WORKSPACE/.codex/worktrees/stag-correction-pilot/handoff-astra-map-review-6d301c/tools/water/pond_footprint_v31.py')
PINNED=[('shore',OLD/'native-shore-census-20261028/native-shore.npz','b6612009ff531ef2f3932240ea52cf0660bce97f7904b7d667f962ce0fd95847'),
 ('shore_report',OLD/'native-shore-census-20261028/report.json','5c943ec1483b17d2ea984391377d24c083841d08aabaff41006fe49222506c5f'),
 ('contacts',OLD/'road-water-census-20261028/contacts.json','3827291ed36e15a4320f18fd2d921badaacf6d575a8f1954e319d7fcc6b09c3d'),
 ('road_report',OLD/'road-water-census-20261028/report.json','d97ecfb5a5ca2f25c24d4f3408a2cd4b8d583214c9fff5e4fe660d3958a36fc3'),
 ('terrain',OLD/'river-kit7-merged-byteexact-20261026/terrain-buried.npz','815ef8b772bfa10e9d6886d953878c24ef6819c5667ce4700c91faab992aec40'),
 ('footprint',OLD/'river-kit7-merged-byteexact-20261026/bury-work/fp0/footprint.npz','084171b0e29df5c220f9d5aab42a3dc683a2f70a07579f08cd930dfd109e716b'),
 ('author',AUTHOR,'1a79d45ca80b27827dc40ebc4402dd1a1d90999f241ce0ef00847ed81426adf5')]
TOL=1e-9;N=2048;OFF=np.array([[0,0],[0,1],[1,0],[1,1]]);TRI=np.array([[0,1,3],[0,2,3]])
def need(v,why):
    if not v:raise ValueError(why)
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def dump(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)
def loadz(p,keys):
    with zipfile.ZipFile(p) as z:need(sum(v.file_size for v in z.infolist())<=256*1024**2,'NPZ_CAP')
    with np.load(p,allow_pickle=False) as z:return {k:z[k] for k in keys}
def inputs(backup=None):
    pins={}
    for name,p,digest in PINNED:
        pins[name]=pin(p);need(pins[name]['sha256']==digest,'PIN:'+name)
        if backup is not None:
            q=backup/(name+p.suffix)
            with p.open('rb') as src,q.open('xb') as dst:
                while b:=src.read(4*1024**2):dst.write(b)
            need(sha(q)==digest,'BACKUP:'+name)
    s=loadz(PINNED[0][1],('p','key','cell','tri','pond'))
    h=loadz(PINNED[4][1],('heights',))['heights'];f=loadz(PINNED[5][1],('plane','field'))
    c=json.loads(PINNED[2][1].read_bytes())
    need(h.shape==(N,N) and f['plane'].shape==(N-1,N-1) and f['field'].shape==(N-1,N-1,4),'SHAPES')
    need(np.isfinite(h).all() and np.isfinite(f['field'][np.isfinite(f['plane'])]).all(),'FINITE')
    need(s['p'].shape==(107641,2,2) and len(c)==770,'CENSUS')
    return pins,s,h,f['plane'],f['field'],c
def after(pins):
    for row in pins.values():need(pin(Path(row['path']))==row,'SOURCE_CHANGED')
