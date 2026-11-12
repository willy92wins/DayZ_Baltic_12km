"""Pinned candidate-scene inputs and fixed lateral probes."""
from pathlib import Path
import hashlib,importlib.util,json,sys
import numpy as np
from ray_geometry import *
BASE=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111');ROOT=BASE/'cap-lateral-witness-20261112';COVER=BASE/'cap-scene-exposure-20261112'
WORK=Path('X:/BALTIC_WORKSPACE/.codex/worktrees/stag-correction-pilot/handoff-astra-map-review-6d301c')
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def dump(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)
receipt=COVER/'integration-r5.json';need(sha(receipt)=='b675d284ee04c92671780adf219230eea0c25d96cad9e92320a5c75d8e21360c','COVER_RECEIPT')
manifest=read(receipt);dep=COVER/'source-r8/inputs.py';need(sha(dep)==manifest['executed_source_pins'][str(dep)],'COVER_LOADER')
spec=importlib.util.spec_from_file_location('lateral_saved_inputs',dep);saved=importlib.util.module_from_spec(spec);sys.modules[spec.name]=saved;spec.loader.exec_module(saved)
CAP_IDS=[19394363,19394388,19394389,19394397]
OFFSETS=[(10,0),(-10,0),(0,10),(0,-10),(10,10),(10,-10),(-10,10),(-10,-10)]
FRAMES=saved.FRAMES
LIMITS=['Finite SOURCE segments, not rendered visibility, opacity, playable observer positions or physical acceptance.','All four Visual pose hypotheses and both terrain diagonals remain possible; a blocked ray may be overconservative.','All selected Visual LODs and both quad diagonals are possible occluders; Roadway is separate.','Water is nominal sea and Visual surfaces, not dynamic water volume.','One deterministic target per cap does not certify the whole cap or close human rejection.']

def choose_target(cap,proof):
    candidates=[]
    for record in proof['free_in_all_frames_fragments']:
        for index,poly in enumerate(record['polygons']):
            p=[tuple(frac(v) for v in q) for q in poly];area=saved.geom.area(p)
            if area>0:candidates.append((area,tuple(record['key']),index,p))
    need(candidates,'NO_FREE_TARGET');area,key,index,poly=sorted(candidates,key=lambda r:(-r[0],r[1],r[2]))[0]
    x=sum(p[0] for p in poly)/len(poly);z=sum(p[1] for p in poly)/len(poly);faces=np.flatnonzero(cap['face_ids']==key[0]);need(len(faces)==1,'TARGET_FACE');q=cap['vertices'][faces[0]]
    # Strict interior is verified against the source face, not the saved polygon.
    a,b,c=map(point,q);ab=sub(b,a);ac=sub(c,a);den=ab[0]*ac[2]-ab[2]*ac[0]
    u=((x-a[0])*ac[2]-(z-a[2])*ac[0])/den;v=(ab[0]*(z-a[2])-ab[2]*(x-a[0]))/den
    need(u>0 and v>0 and u+v<1,'TARGET_STRICT_INTERIOR');y=a[1]+u*ab[1]+v*ac[1]
    return {'part_key':list(key),'polygon_index':index,'polygon_area':packed(area),'point':pack_point((x,y,z)),'face':int(key[0])}

def instance_candidates(bounds,origin,target,independent=False):
    low=np.floor(np.nextafter(np.minimum(list(map(float,origin)),list(map(float,target))),-np.inf));high=np.ceil(np.nextafter(np.maximum(list(map(float,origin)),list(map(float,target))),np.inf))
    if independent:
        mask=np.ones(len(bounds),bool)
        for j in (2,0,1):mask &= (bounds[:,1,j]>=low[j])&(bounds[:,0,j]<=high[j])
    else:mask=np.all(bounds[:,1]>=low,axis=1)&np.all(bounds[:,0]<=high,axis=1)
    return np.flatnonzero(mask)

class Source(saved.Inputs):
    def __init__(self,independent=False):
        super().__init__();self.seal(receipt,sha(receipt));self.seal(dep,sha(dep))
        proof=read(self.seal(COVER/'consumed-r1.json','274f6b1b8583d65ca095460769b2b0689c60a1c01a0081b3ddae2d22639754e9'))
        need([c['id'] for c in self.caps]==[c['id'] for c in proof['caps']]==CAP_IDS,'CAP_DOMAIN');self.probes=[];known=set(self.rows)
        for cap,p in zip(self.caps,proof['caps']):
            t=choose_target(cap,p);target=unpack_point(t['point']);hs=height_values(self.h,target[0],target[2]);old_h=saved.geom.plane(saved.geom.terrain_triangle(self.h,*t['part_key'][3:]),True)((target[0],target[2]));need(target[1]>old_h,'TARGET_POSITIVE')
            for i,(dx,dz) in enumerate(OFFSETS):
                x,z=target[0]+dx,target[2]+dz;yh=height_values(self.h,x,z);origin=(x,max(*yh,F(3,4))+F(17,10),z);rows=instance_candidates(self.bounds,origin,target,independent)
                self.rows.update(rows.tolist());self.probes.append({'cap':cap['id'],'index':i,'target':t,'origin':pack_point(origin),'target_height_values':[packed(v) for v in hs],'origin_height_values':[packed(v) for v in yh],'target_above_both':target[1]>max(hs),'rows':rows.tolist(),'target_identity':[0,cap['id'],cap['lod'],t['face']]})
        need(len(self.probes)==32 and len(self.rows)<=2000,'PROBE_SCOPE')
        for ri in sorted(self.rows-known):self.load_row(ri)
        self.verify()

    def placed_all(self,frame,independent=False):
        triangles=[];keys=[];roles=[];rows=[];boxes={}
        for a in self.raw:
            v=a['v'].astype(float).copy()
            if not a['world']:
                m=np.asarray(a['matrix'][:9],float).reshape(3,3);center=np.asarray(a['center'],float) if frame.startswith('center') else np.zeros(3)
                if frame.endswith('column'):m=m.T
                if independent:
                    old=v.copy()
                    for fi in range(len(v)):
                        for vi in range(4):
                            p=[float(old[fi,vi,j])+float(center[j]) for j in range(3)]
                            for j in range(3):v[fi,vi,j]=((p[0]*float(m[0,j])+p[1]*float(m[1,j]))+p[2]*float(m[2,j]))+float(a['matrix'][9+j])
                else:
                    old=v+center;v=np.stack([old[:,:,0]*m[0,j]+old[:,:,1]*m[1,j]+old[:,:,2]*m[2,j]+a['matrix'][9+j] for j in range(3)],axis=-1)
            need(np.isfinite(v[np.arange(4)<a['n'][:,None]]).all(),'PLACED_FINITE')
            actual=v[np.arange(4)<a['n'][:,None]];bound=self.bounds[a['row']]
            need(np.all(actual>=bound[0]) and np.all(actual<=bound[1]),'PLACED_OUTSIDE_SCENE_BOUNDS')
            solid=(a['role']!=2)&(a['kind']=='Visual')
            if solid.any():
                pts=v[solid][np.arange(4)<a['n'][solid,None]];lo,hi=pts.min(0),pts.max(0)
                if a['row'] in boxes:lo=np.minimum(lo,boxes[a['row']][0]);hi=np.maximum(hi,boxes[a['row']][1])
                boxes[a['row']]=[lo,hi,a['id']]
            for ix in range(len(v)):
                variants=TRIANGLES if a['n'][ix]==4 else ((0,1,2),)
                for variant,indices in enumerate(variants):
                    triangles.append(v[ix,list(indices)]);keys.append([0 if a['kind']=='Visual' else 1,a['id'],a['lod'],int(a['face'][ix]),variant]);roles.append(int(a['role'][ix]));rows.append(a['row'])
        return {'tri':np.asarray(triangles),'key':keys,'role':np.asarray(roles),'row':np.asarray(rows),'boxes':boxes}

    def review_water_pool(self,frame):
        """Check every real vertex; materialize only water triangles needed by guards."""
        need(frame in FRAMES,'FRAME_DOMAIN');triangles=[];keys=[];checked=0
        for a in self.raw:
            v=a['v'].astype(float)
            if not a['world']:
                m=np.asarray(a['matrix'][:9],float).reshape(3,3)
                if frame.endswith('column'):m=m.T
                p=v+(np.asarray(a['center'],float) if frame.startswith('center') else np.zeros(3))
                v=np.stack([((p[:,:,0]*m[0,j]+p[:,:,1]*m[1,j])+p[:,:,2]*m[2,j])+a['matrix'][9+j] for j in range(3)],axis=-1)
            actual=v[np.arange(4)<a['n'][:,None]];bound=self.bounds[a['row']]
            need(np.isfinite(actual).all(),'PLACED_FINITE')
            need(np.all(actual>=bound[0]) and np.all(actual<=bound[1]),'PLACED_OUTSIDE_SCENE_BOUNDS');checked+=len(actual)
            if a['kind']!='Visual':continue
            for ix in np.flatnonzero(a['role']==2):
                for variant,indices in enumerate(TRIANGLES if a['n'][ix]==4 else ((0,1,2),)):
                    triangles.append(v[ix,list(indices)]);keys.append([0,a['id'],a['lod'],int(a['face'][ix]),variant])
        return {'tri':np.asarray(triangles,dtype=float).reshape(-1,3,3),'key':keys,'role':np.full(len(keys),2),'checked_vertices':checked}

    def extend_eye_columns(self):
        known=set(self.rows);columns=[]
        for p in self.probes:
            eye=unpack_point(p['origin']);lo=np.floor(np.nextafter([float(eye[0]),float(eye[2])],-np.inf));hi=np.ceil(np.nextafter([float(eye[0]),float(eye[2])],np.inf))
            mask=(self.bounds[:,1,0]>=lo[0])&(self.bounds[:,0,0]<=hi[0])&(self.bounds[:,1,2]>=lo[1])&(self.bounds[:,0,2]<=hi[1]);rows=np.flatnonzero(mask).tolist();self.rows.update(rows);columns.append({'cap':p['cap'],'probe':p['index'],'rows':rows})
        need(len(self.rows)<=2000,'COLUMN_SCOPE')
        for ri in sorted(self.rows-known):self.load_row(ri)
        for ri in self.rows:
            model=self.scene['models'][int(self.poses['model'][ri])]
            for part in model['parts']:
                if part['storage']=='selected':need(model['group']=='custom_pond','SELECTED_WATER_SEMANTICS')
        self.verify();return {'added_rows':sorted(self.rows-known),'columns':columns}
