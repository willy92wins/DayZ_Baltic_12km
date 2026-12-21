"""Derive a clean template in Cache for an explicit full rebuild; the delivered .blend stays intact."""
import bpy,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for k in ('CONFIG','DATAFILES','SCRIPTS','EXTENSIONS'):
    assert Path(bpy.utils.user_resource(k)).resolve().is_relative_to(root.resolve())
assert Path(bpy.data.filepath).resolve()==(root/'Modelo/AL01.blend').resolve()
coll=next(c for c in bpy.data.collections if c.name.startswith('00') and 'Modelar' in c.name)
assert len(coll.objects) and all('LOD máximo' in o for o in coll.objects)
for obj in list(coll.objects):bpy.data.objects.remove(obj,do_unlink=True)
stage=bpy.data.collections['Estudio · fotografía']
for obj in list(stage.objects):bpy.data.objects.remove(obj,do_unlink=True)
bpy.data.collections.remove(stage)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Cache/plantilla-AL01.blend'),compress=True,relative_remap=False)
