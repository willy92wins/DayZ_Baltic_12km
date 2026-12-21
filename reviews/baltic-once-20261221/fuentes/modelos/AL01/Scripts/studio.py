from pathlib import Path
import math,sys,os
import bpy
import numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from architecture import parts
from palette import R,uv,SCALE
for scope in ('CONFIG','SCRIPTS','DATAFILES','EXTENSIONS'):
    path=Path(bpy.utils.user_resource(scope)).resolve()
    assert path.is_relative_to(Path(os.environ['AL01_SANDBOX']).resolve()),(scope,path)
sc=bpy.context.scene
coll=next(c for c in bpy.data.collections if c.name.startswith('00') and 'Modelar' in c.name)
assert not len(coll.objects),'Use a clean copy of the AL01 template'
for c in sc.collection.children:
    if c!=coll:c.hide_render=True
sc.timeline_markers.clear()
stage=bpy.data.collections.new('Estudio · fotografía')
sc.collection.children.link(stage)
def mat(n):
    m=bpy.data.materials.new('AL01 · '+n);m.use_nodes=True
    nd=m.node_tree.nodes;lk=m.node_tree.links.new
    bs=nd.get('Principled BSDF')
    path=R/'Cache'/(n+'.tga')
    if (R/'Arte'/(n+'_co.png')).exists():path=R/'Arte'/(n+'_co.png')
    if n in ('blue','ochre','green'):path=R/'Arte'/(n+'_ca.png')
    t=nd.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(path))
    t.image.filepath='//../'+('Cache/' if path.suffix=='.tga' else 'Arte/')+path.name
    lk(t.outputs['Color'],bs.inputs['Base Color'])
    if n in ('blue','ochre','green'):lk(t.outputs['Alpha'],bs.inputs['Alpha'])
    b=nd.new('ShaderNodeBump');b.inputs['Distance'].default_value=.002;b.inputs['Strength'].default_value=.28
    lk(t.outputs['Color'],b.inputs['Height']);lk(b.outputs[0],bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value=.51 if n in ('tin','iron') else .81
    if n in ('tin','iron'):bs.inputs['Metallic'].default_value=.65
    return m
materials={n:mat(n) for n in {p['m'] for p in parts}}
for p in parts:
    me=bpy.data.meshes.new(p['n']);me.from_pydata(p['v'],[],p['f']);me.update()
    obj=bpy.data.objects.new(p['n'],me);coll.objects.link(obj)
    me.materials.append(materials[p['m']]);layer=me.uv_layers.new(name='Metros')
    for poly in me.polygons:
        coords=[p['v'][j] for j in poly.vertices]
        for j,q in zip(poly.loop_indices,uv(p['m'],coords,poly.normal)):layer.data[j].uv=q
    obj['LOD máximo']=p['l'];obj['Colisión']=p['c'];obj['Roadway']=p['r']
def stageobj(n,data):
    obj=bpy.data.objects.new(n,data);stage.objects.link(obj);return obj
# A neutral gravel courtyard catches the same shadows as the building.
from architecture import terrain
me=bpy.data.meshes.new('Suelo de estudio');me.from_pydata([(-350,-350,terrain(-350,-350)),(350,-350,terrain(350,-350)),(350,350,terrain(350,350)),(-350,350,terrain(-350,350))],[],[(0,1,2,3)])
plane=stageobj('Grava · solo fotografía',me)
gm=bpy.data.materials.new('Balasto húmedo');gm.use_nodes=True
nd=gm.node_tree.nodes;lk=gm.node_tree.links.new;bs=nd.get('Principled BSDF')
from orchard import set_field
set_field(stage,me,gm,bs)
sc.world=bpy.data.worlds.new('Cielo cubierto de Colmenar');sc.world.use_nodes=True
world_nodes=sc.world.node_tree.nodes
bg=world_nodes.get('Background')
env=world_nodes.new('ShaderNodeTexEnvironment')
panorama=Path(bpy.utils.system_resource('DATAFILES'))/'studiolights/world/forest.exr'
assert panorama.is_file(),panorama
from world import filtered_sky
env.image=filtered_sky(panorama);env.interpolation='Cubic'
sc.world.node_tree.links.new(env.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.85
def light(n,pos,target,energy,size,color,kind='AREA'):
    light=bpy.data.lights.new(n,kind);o=stageobj(n,light);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    light.energy=energy;light.color=color
    if kind=='AREA':light.shape='DISK';light.size=size
    else:light.angle=.19
light('Luz de tarde',(-10,-16,20),(0,0,0),1.25,1,(1,.91,.77),'SUN')
views=[('01-Fachada',(-2.1,-7.65,1.52),(-.49,0,.69),37),('02-Patio',(3.4,6.6,1.52),(-.32,0,.68),40),('03-Paso',(.03,-1.88,1.527),(0,.22,.59),19),('04-Detalle',(-1.04,-2.16,1.52351),(-1.98,-.10,.99),41)]
cams=[]
for title,pos,target,lens in views:
    cam=bpy.data.cameras.new(title);o=stageobj(title,cam);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens;cam.clip_start=.035;cams.append(o)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.cycles.max_bounces=4
sc.render.threads_mode='FIXED';sc.render.threads=3
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=0
sc.render.resolution_x=1440;sc.render.resolution_y=810;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93
sc.render.use_border=False;sc.render.use_sequencer=False;sc.use_nodes=False
sc.camera=cams[0]
for c in sc.collection.children:
    if c not in (stage,coll):c.hide_viewport=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'Modelo/AL01.blend'),compress=True,relative_remap=False)
print('SAVED',len(parts),flush=True)
for cam in cams:
    sc.camera=cam;sc.render.filepath=str(R/'Capturas'/(cam.name+'.jpg'));bpy.ops.render.render(write_still=True);print('RENDERED',cam.name,flush=True)






