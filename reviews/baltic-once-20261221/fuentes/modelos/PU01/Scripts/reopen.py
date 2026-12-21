from pathlib import Path
import os
import bpy

root=Path(os.environ['PU01_SANDBOX']).resolve()
for area in ('CONFIG','DATAFILES','SCRIPTS','EXTENSIONS'):
    assert Path(bpy.utils.user_resource(area)).resolve().is_relative_to(root)
scene=bpy.context.scene
coll=next(c for c in bpy.data.collections if c.name.startswith('00') and 'Modelar' in c.name)
assert len(coll.objects)>1200
assert len([o for o in bpy.data.collections['Estudio · fotografía'].objects if o.type=='CAMERA' and o.name in ('01-Fachada','02-Patio','03-Interior','04-Detalle')])==4
for image in bpy.data.images:
    if image.source=='FILE' and image.filepath:
        p=Path(bpy.path.abspath(image.filepath)).resolve()
        assert p.is_file() and p.is_relative_to(root),(image.name,p)
        assert not image.packed_file
for obj in coll.objects:
    assert obj.type=='MESH' and obj.data.uv_layers.active is not None
print('PU01 reabierto',len(coll.objects),'mallas, recursos y cuatro cámaras verificados')

