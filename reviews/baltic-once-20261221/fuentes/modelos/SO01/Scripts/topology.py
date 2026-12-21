import os
from collections import Counter
import sys
import numpy as np
from materials import SRC,NAME,DZ,R
sys.path.insert(0,os.environ.get('PY3D_DIR',''))
import py3d_frozen as py3d
def check(lods,bank):
    with (SRC/(NAME+'.p3d')).open('rb') as f:model=py3d.P3D(f)
    counts={}
    for l in model.lods:
        key=min([1,2,3,10000,1e13,3e15,6e15,7e15],key=lambda q:abs(q-l.resolution))
        assert set(l.points)=={v.point for f in l.faces for v in f.vertices},key
        if key==10000:
            edges=Counter()
            for face in l.faces:
                assert len(face.vertices)==3
                ids=[v.point_index for v in face.vertices]
                edges.update(zip(ids,ids[1:]+ids[:1]))
            assert all(n==1 and edges[(b,a)]==1 for (a,b),n in edges.items())
        if key!=10000:assert len(l.faces)==len(lods[key][2])
        if key<4:
            for f in l.faces:
                u,v,w=np.array([v.uv for v in f.vertices])
                assert abs((v-u)[0]*(w-u)[1]-(v-u)[1]*(w-u)[0])>1e-12
            for m in lods[key][0].materials:
                if not m.material_name:continue
                for path in [m.material_name]+[s.texture for s in m.stage_textures]:
                    if not path or path.startswith('#'):continue
                    if path.lower().startswith('dz'):assert (DZ/path).is_file(),path
                    else:assert path.lower().split(chr(92),1)[1] in bank,path
        if key not in (1e13,6e15,7e15):continue
        for n,s in l.selections.items():
            pts=list(s.points);p=np.array([v.coords for v in pts]);ec=Counter()
            for f in s.faces:
                inds=[pts.index(v.point) for v in f.vertices];a,b,c=p[inds]
                normal=np.cross(b-a,c-a);normal/=np.linalg.norm(normal)
                assert np.min((p-a)@normal)>-.000004,(n,np.min((p-a)@normal))
                ec.update(zip(inds,inds[1:]+inds[:1]))
            assert all(v==1 and ec[(b,a)]==1 for (a,b),v in ec.items())
        counts[str(key)]=len(l.selections)
    return counts


