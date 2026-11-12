import struct
import numpy as np
from codec import parse,patch_field
from domain import need,norm,moved,DEPTH,BED_TEX,BED_MAT,BED_ROAD

def facekey(points):return tuple(sorted(tuple(float(v) for v in p) for p in points))
def bed_faces(lod,road=False):
    return [i for i,f in enumerate(lod['faces']) if norm(f['tex'])==(BED_ROAD if road else BED_TEX) and (road or norm(f['mat'])==BED_MAT)]

def patch_model(raw,record,moves):
    lods=parse(raw);out=bytearray(raw);changes=[];origin=np.asarray(record['origin']);bed=record['target']['data']['bed'][:,:3]
    need(len(lods[2]['points'])==2 and not lods[2]['faces'],'MEMORY_LAYOUT')
    for li in (0,3):
        lod=lods[li];ids=bed_faces(lod,li==3);need(ids==list(range(len(bed))),'BED_FACE_DOMAIN')
        for fi in ids:need(facekey(lod['points'][lod['faces'][fi]['p']]+origin)==facekey(bed[fi]),'SOURCE_MLOD_FACE')
        bed_points=sorted({i for fi in ids for i in lod['faces'][fi]['p']})
        other_points={i for fi,f in enumerate(lod['faces']) if fi not in set(ids) for i in f['p']}
        need(not set(bed_points)&other_points,'SHARED_WATER_POINT')
        desired=lod['points'].copy()
        for i in bed_points:desired[i]=np.asarray(moved(lod['points'][i]+origin,moves))-origin
        lod['desired']=desired
    geo=lods[1];need(len(geo['points'])==6*len(bed) and len(geo['faces'])==8*len(bed),'PRISM_LAYOUT')
    desired=geo['points'].copy()
    for j in range(len(bed)):
        top=geo['points'][6*j:6*j+3];bottom=geo['points'][6*j+3:6*j+6]
        need(facekey(top+origin)==facekey(bed[j]) and np.array_equal(bottom,top-[0,DEPTH,0]),'PRISM_SOURCE')
        for k in range(3):
            q=np.asarray(moved(top[k]+origin,moves))-origin
            desired[6*j+k]=q;desired[6*j+k+3]=q-[0,DEPTH,0]
    geo['desired']=desired
    bpts=lods[0]['desired'][sorted({i for fi in bed_faces(lods[0]) for i in lods[0]['faces'][fi]['p']})]
    before=lods[0]['points'][sorted({i for fi in bed_faces(lods[0]) for i in lods[0]['faces'][fi]['p']})]
    need(np.array_equal(lods[2]['points'],np.stack([before.min(0),before.max(0)])),'MEMORY_SOURCE')
    lods[2]['desired']=np.stack([bpts.min(0),bpts.max(0)])
    for li,lod in enumerate(lods):
        changed=np.flatnonzero(np.any(lod['desired']!=lod['points'],axis=1));normal_ids=set()
        for i in changed:
            need(np.array_equal(lod['desired'][i,[0,2]],lod['points'][i,[0,2]]) and lod['desired'][i,1]<=lod['points'][i,1],'ONLY_LOWER_Y')
            offset=lod['point_offset']+int(i)*16+4;patch_field(out,offset,[float(lod['desired'][i,1])]);changes.append([offset,4,'point_y',li,int(i)])
        if not len(changed):continue
        changed_set=set(map(int,changed))
        for f in lod['faces']:
            if changed_set.intersection(f['p']):normal_ids.update(f['n'])
        contributions={i:[] for i in normal_ids}
        for f in lod['faces']:
            if not normal_ids.intersection(f['n']):continue
            p=lod['desired'][f['p']];n=np.cross(p[1]-p[0],p[2]-p[0]);length=np.linalg.norm(n);need(length>0,'ZERO_NORMAL');n=n/length
            if li==3:n=-n
            for ni in f['n']:
                if ni in contributions:contributions[ni].append(n)
        for ni in sorted(normal_ids):
            value=np.sum(contributions[ni],axis=0);length=np.linalg.norm(value);need(length>0,'CANCELLED_NORMAL')
            value=(value/length).astype('<f4');offset=lod['normal_offset']+12*ni
            patch_field(out,offset,[float(v) for v in value]);changes.append([offset,12,'normal',li,ni])
    spans=sorted((r[0],r[0]+r[1]) for r in changes);cursor=0
    for lo,hi in spans:need(lo>=cursor and out[cursor:lo]==raw[cursor:lo],'PATCH_COMPLEMENT');cursor=hi
    need(out[cursor:]==raw[cursor:],'PATCH_TAIL')
    need(changes and len(out)==len(raw),'EMPTY_OR_RESIZED_PATCH')
    return bytes(out),changes
