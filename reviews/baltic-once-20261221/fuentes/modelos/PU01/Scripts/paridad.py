"""Reconcile each compiled triangle with the independent, serialized MLOD source."""
from collections import Counter
import numpy as np

def triangle_keys(points,faces):
    p=np.asarray(points,dtype=np.float32)
    # Native Binarize preserves positions to a fraction of a millimetre.
    p=np.rint(p.astype(float)*1000).astype(np.int32)
    xyz=[tuple(q) for q in p.tolist()]
    def key(a,b,c):
        return tuple(sorted((xyz[a],xyz[b],xyz[c])))
    return Counter(key(f[0],f[i],f[i+1]) for f in faces for i in range(1,len(f)-1))

def reconcile(source,odol):
    import py3d
    with source.open('rb') as stream:
        mlod=py3d.P3D(stream)
    keys={}
    for lod in mlod.lods:
        if lod.resolution==10000:continue
        faces=[[v.point_index for v in f.vertices] for f in lod.faces]
        keys[lod.resolution]=triangle_keys([p.coords for p in lod.points],faces)
    center=odol.model_info.bounding_center
    result={}
    for lod in odol.lods:
        ref=min(keys,key=lambda k:abs(k-lod.resolution))
        pts=[[p.x+center.x,p.y+center.y,p.z+center.z] for p in lod.vertices]
        native=triangle_keys(pts,[list(f.vertex_indices) for f in lod.faces])
        a,b=keys[ref],native
        result[str(ref)]={'triangulos':sum(b.values()),'solo_fuente':sum((a-b).values()),'solo_compilado':sum((b-a).values())}
    return result
