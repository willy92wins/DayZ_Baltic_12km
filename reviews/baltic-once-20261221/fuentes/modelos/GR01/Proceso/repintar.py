"""Actualizar exclusivamente los dos materiales sobre el editable abierto."""
from pathlib import Path
import bpy as b, sys, json, hashlib, struct
src=Path(__file__).resolve().parent;root=src.parent
sys.path.insert(0,str(src))
from superficie import aplicar
box=root/'tmp'
for name in ['CONFIG','SCRIPTS','DATAFILES','EXTENSIONS']:
 assert Path(b.utils.user_resource(name)).resolve().is_relative_to(box.resolve())
def geometry():
 h=hashlib.sha256()
 for obj in sorted((o for o in b.data.objects if o.type=='MESH'),key=lambda o:o.name):
  h.update(obj.name.encode());h.update(str(tuple(v for row in obj.matrix_world for v in row)).encode())
  mesh=obj.data
  for v in mesh.vertices:h.update(struct.pack('<3f',*v.co))
  for f in mesh.polygons:h.update(bytes(str(tuple(f.vertices)),'ascii'))
  for uv in mesh.uv_layers:
   for item in uv.data:h.update(struct.pack('<2f',*item.uv))
 return h.hexdigest()
def run():
 digest=geometry()
 for k in ['tablero','estria']:
  mat=b.data.materials['GR01 · '+k]
  old=[n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
  aplicar(mat,k,root)
  for im in old:
   if im.users==0:b.data.images.remove(im)
 assert geometry()==digest
 (box/'geometria_blend.txt').write_text(digest)
 s=b.context.scene
 b.context.preferences.filepaths.save_version=0
 s.camera=b.data.objects['01-Fachada'];b.ops.wm.save_as_mainfile(filepath=str(root/'Modelo/GR01.blend'),compress=True,relative_remap=False)
 for title in ['01-Fachada','02-Patio','03-Paso','04-Detalle']:
  s.camera=b.data.objects[title];s.render.filepath=str(root/'Capturas'/(title+'.jpg'));b.ops.render.render(write_still=True)
if __name__=='__main__':run()

