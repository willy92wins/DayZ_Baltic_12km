from pathlib import Path
import bpy,sys,os,json
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from architecture import parts
r=D.parent
for k in ('CONFIG','DATAFILES','SCRIPTS','EXTENSIONS'):
    assert Path(bpy.utils.user_resource(k)).resolve().is_relative_to(Path(os.environ['AL01_SANDBOX']).resolve())
col=next(c for c in bpy.data.collections if c.name.startswith('00') and 'Modelar' in c.name)
assert len(col.objects)==len(parts),(len(col.objects),len(parts))
assert sum(bool(p.get('Colisión')) for p in col.objects)==sum(bool(p['c']) for p in parts)
assert all(o.type=='MESH' for o in col.objects)
import numpy as np
expected=sorted(tuple(float(np.float32(q)) for q in v) for p in parts for v in p['v'])
actual=sorted(tuple(float(np.float32(q)) for q in v.co) for o in col.objects for v in o.data.vertices)
assert expected==actual, 'Modelo y fuente divergen'
for m in {o.data.materials[0] for o in col.objects}:
    for nd in m.node_tree.nodes:
        if nd.type=='TEX_IMAGE':
            path=Path(bpy.path.abspath(nd.image.filepath));assert path.is_file(),path
            assert not nd.image.packed_file
print('REOPEN_OK',len(col.objects),bpy.data.filepath)

