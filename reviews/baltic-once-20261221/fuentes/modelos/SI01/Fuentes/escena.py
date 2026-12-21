from pathlib import Path
import bpy,sys,os
from mathutils import Vector
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from cafe import *
from collections import defaultdict
for area in ('CONFIG','DATAFILES','SCRIPTS','EXTENSIONS'):
 assert Path(bpy.utils.user_resource(area)).resolve().is_relative_to(BOX.resolve()),area
scene=bpy.context.scene
group=next(c for c in bpy.data.collections if c.name.startswith('00') and 'Modelar' in c.name)
if '--check' in sys.argv:
 assert len(group.all_objects)>25
 assert all(im.packed_file or Path(bpy.path.abspath(im.filepath)).is_file() for im in bpy.data.images if im.source=='FILE' and im.filepath and im.name!='Render Result')
 print('SI01 REABIERTO',len(group.all_objects),flush=True)
else:
 assert not any(o.type=='MESH' for o in group.all_objects), 'Para reconstruir, partir de una copia de la plantilla original en Modelo/SI01.blend.'
 for coll in scene.collection.children:
  if coll!=group:coll.hide_render=True
 for mark in list(scene.timeline_markers):scene.timeline_markers.remove(mark)
 scene.use_nodes=False if hasattr(scene,'use_nodes') else False
 scene.camera=None
 def obj(group,name,data):
  o=bpy.data.objects.new(name,data);group.objects.link(o);return o
 def mat(k):
  m=bpy.data.materials.new('SI01 · '+k);m.use_nodes=True;m['paa'],m['rvmat']=pair(k)
  n=m.node_tree.nodes;L=m.node_tree.links;bs=n.get('Principled BSDF')
  img=n.new('ShaderNodeTexImage');img.image=bpy.data.images.load(str(raster(k)),check_existing=True)
  if '/' not in MAT[k][0]:img.image.pack()
  L.new(img.outputs['Color'],bs.inputs['Base Color'])
  bs.inputs['Roughness'].default_value={'vidrio':.16,'hierro':.53,'baldosa':.52,'chapa':.42}.get(k,.77)
  if k in ('chapa','hierro','cromo'):bs.inputs['Metallic'].default_value=.68 if k=='cromo' else .42
  if k in ('cromo','porcelana','terrazo','azulejo'):bs.inputs['Roughness'].default_value={'cromo':.28,'porcelana':.28,'terrazo':.47,'azulejo':.32}[k]
  if k=='vidrio':
   bs.inputs['Metallic'].default_value=.25
   mx=n.new('ShaderNodeMixShader');tr=n.new('ShaderNodeBsdfTransparent')
   gray=n.new('ShaderNodeMath');gray.operation='MULTIPLY_ADD';gray.inputs[1].default_value=.24;gray.inputs[2].default_value=.035
   L.new(img.outputs['Alpha'],gray.inputs[0]);L.new(gray.outputs[0],mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(bs.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],n.get('Material Output').inputs[0])
  else:
   bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.003 if k in ('cromo','porcelana','reloj','carta') else .015;bump.inputs['Strength'].default_value=.26
   L.new(img.outputs['Color'],bump.inputs['Height']);L.new(bump.outputs[0],bs.inputs['Normal'])
  return m
 mats={k:mat(k) for k in MAT}
 groups=defaultdict(list)
 for name,k,v,f,l,col,road,show in build():
  if not show:continue
  groups[(name,k)].append((v,f))
 for (name,k),batch in groups.items():
  vs=[];fs=[];uv=[]
  for v,faces in batch:
   off=len(vs);vs.extend(v)
   for f in faces:fs.append([idx+off for idx in f]);uv.extend(texcoords(name,k,v[f]))
  m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update()
  if name in SMOOTH:
   for poly in m.polygons:poly.use_smooth=True
  u=m.uv_layers.new(name='Metros')
  for i,t in enumerate(uv):u.data[i].uv=t
  o=obj(group,name,m);m.materials.append(mats[k])
 stage=bpy.data.collections.new('Estudio · solo fotografía');scene.collection.children.link(stage)
 # Exterior gravel dressing, not exported.
 ground=bpy.data.meshes.new('Terreno de estudio')
 gv=[];gf=[]
 for y in [-16,-12,-5.5,5.5,16,95]:
  for x in [-45,-11.5,-5.2,-4,-2.8,2.85,4,5.15,11.5,17]:
   z=-.05
   gv.append((x,y,max(-.35,min(-.04,z))))
 for j in range(5):
  for i in range(9):gf.append([j*10+i,j*10+i+1,(j+1)*10+i+1,(j+1)*10+i])
 ground.from_pydata(gv,[],gf)
 floor=obj(stage,'Tierra de estudio',ground)
 m=bpy.data.materials.new('Grava húmeda');m.use_nodes=True;nt=m.node_tree;n=nt.nodes;L=nt.links
 b=n.get('Principled BSDF');coord=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.0;noise.inputs['Detail'].default_value=6;L.new(coord.outputs['Object'],noise.inputs[0])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.25;ramp.color_ramp.elements[0].color=(.055,.058,.052,1);ramp.color_ramp.elements[1].position=.72;ramp.color_ramp.elements[1].color=(.092,.091,.081,1);L.new(noise.outputs['Fac'],ramp.inputs[0]);L.new(ramp.outputs[0],b.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.10;L.new(noise.outputs[0],bump.inputs['Height']);L.new(bump.outputs[0],b.inputs['Normal']);b.inputs['Roughness'].default_value=.68;ground.materials.append(m)
 ocean=bpy.data.meshes.new('Mar de estudio')
 ocean.from_pydata([(-1600,-1600,-.55),(1600,-1600,-.55),(1600,1600,-.55),(-1600,1600,-.55)],[],[[0,1,2,3]])
 obj(stage,'Golfo · solo fotografía',ocean)
 water=bpy.data.materials.new('Agua báltica');water.use_nodes=True;nt=water.node_tree
 b=nt.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(.084,.15,.17,1);b.inputs['Metallic'].default_value=.30;b.inputs['Roughness'].default_value=.30
 tc=nt.nodes.new('ShaderNodeTexCoord');noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.6;nt.links.new(tc.outputs['Object'],noise.inputs[0]);bm=nt.nodes.new('ShaderNodeBump');bm.inputs['Distance'].default_value=.036;nt.links.new(noise.outputs[0],bm.inputs['Height']);nt.links.new(bm.outputs[0],b.inputs['Normal']);ocean.materials.append(water)
 world=bpy.data.worlds.new('Cielo del Golfo');scene.world=world;world.use_nodes=True
 back=world.node_tree.nodes.get('Background');sky=world.node_tree.nodes.new('ShaderNodeTexSky');sky.sun_elevation=.61;sky.sun_rotation=2.2;sky.sun_size=.23;sky.sun_intensity=.45
 world.node_tree.links.new(sky.outputs[0],back.inputs[0]);back.inputs[1].default_value= .30
 cams=[('01-Fachada',(-14,-24,5.25),(0,0,1.9),42),('02-Patio',(15,22,4.7),(0,0,2.1),42),('03-Interior',(6.6,-2.95,1.55),(-4.2,1.4,1.25),23),('04-Detalle',(-.85,-.48,1.55),(-1.65,1.18,1.30),36),('05-Mostrador',(-.46,-1.30,1.55),(-.86,1.15,1.29),25)]
 for name,position,look,lens in cams:
  c=bpy.data.cameras.new(name);o=obj(stage,name,c);o.location=position;o.rotation_euler=(Vector(look)-o.location).to_track_quat('-Z','Y').to_euler();c.lens=lens
 scene.camera=bpy.data.objects[cams[0][0]]
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=15;scene.cycles.use_denoising=True;scene.cycles.transparent_max_bounces=12
 scene.render.threads_mode='FIXED';scene.render.threads=3
 scene.render.resolution_x=1440;scene.render.resolution_y=810;scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=93
 scene.render.film_transparent=False;scene.render.use_sequencer=False;scene.render.use_compositing=False;scene.render.use_border=False
 scene.view_settings.view_transform='AgX';scene.view_settings.exposure=.10
 bpy.context.preferences.filepaths.save_version=0
 for im in bpy.data.images:
  if im.source=='FILE' and im.filepath and not im.packed_file and Path(bpy.path.abspath(im.filepath)).is_relative_to(BOX):im.filepath='//'+os.path.relpath(bpy.path.abspath(im.filepath),OUT/'Modelo').replace(chr(92),'/')
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Modelo/SI01.blend'),compress=True)
 for name,*_ in cams:
  scene.camera=bpy.data.objects[name];scene.render.filepath=str(OUT/'Capturas'/(name+'.jpg'));bpy.ops.render.render(write_still=True)


