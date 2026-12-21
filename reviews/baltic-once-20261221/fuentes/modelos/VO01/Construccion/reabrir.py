from pathlib import Path
import bpy as b, sys, os
src=Path(__file__).parent
sys.path.insert(0,str(src))
from materia import BOX,OUT,roles
for k in ('SCRIPTS','CONFIG','EXTENSIONS','DATAFILES'):
 assert Path(b.utils.user_resource(k)).resolve().is_relative_to(BOX.resolve())
for k,(stem,_) in roles.items():
 image=b.data.images['VO01 '+k]
 if stem:
  assert not image.packed_file
  image.filepath='//../../cache/'+k+'.png'
  image.reload()
  disk=Path(b.path.abspath(image.filepath));assert disk.is_file(),disk
  pixel=image.pixels[0];assert image.has_data and image.size[0]>0,(k,disk,pixel)
 else:
  assert image.packed_file
  suffix='_ca' if k=='vidrio' else '_co'
  image.filepath='//../Arte/'+k+suffix+'.png'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(OUT/'Modelo/VO01.blend'),compress=True)
exec(compile((src/'comprobar_blend.py').read_bytes(),str(src/'comprobar_blend.py'),'exec'))

