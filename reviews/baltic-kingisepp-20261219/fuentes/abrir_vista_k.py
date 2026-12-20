"""Vista de materiales en Blender. No altera ni guarda el archivo de autor."""
from pathlib import Path
import bpy,sys,os
root=Path(__file__).parent
sys.path.insert(0,str(root))
from vista_local_k import referencia
def abrir():
 d=bpy.data
 sc=bpy.context.scene
 k=sc.name.split()[-1]
 if k not in ('K01','K02') or sc.name!='Kingisepp '+k or 'Obra '+k not in d.collections:
  raise ValueError('Abrir la escena de Kingisepp')
 py=Path(os.environ.get('BALTIC_PYTHON',str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')))
 referencia(py,d.materials)
 capas=0
 for m in d.materials:
  if not m.get('capa_dz'):continue
  nd=m.node_tree
  nd.nodes['Normal Map'].uv_map='UV DayZ'
  for ch in ('color','relieve'):
   tex=nd.nodes['Muestra '+ch]
   assert tex.image is not None and tex.image.size[0]>0
   assert tex.inputs['Vector'].links[0].from_node.uv_map=='UV DayZ'
  capas+=1
 for view in d.screens:
  if view.name!='Layout':continue
  for ar in view.areas:
   if ar.type!='VIEW_3D':continue
   space=ar.spaces.active
   space.shading.type='MATERIAL'
   space.shading.use_scene_lights=True
   space.shading.use_scene_world=True
   space.overlay.show_overlays=False
 if capas<6:raise RuntimeError('No se pudieron leer todos los materiales de DayZ.')
 print('Vista de materiales',k,capas,flush=True)
if __name__=='__main__':abrir()
