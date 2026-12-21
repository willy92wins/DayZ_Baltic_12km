from pathlib import Path
import math,sys,os
import bpy
import numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from architecture import parts
from palette import R,surface_uv,SCALE
for scope in ('CONFIG','SCRIPTS','DATAFILES','EXTENSIONS'):
    path=Path(bpy.utils.user_resource(scope)).resolve()
    assert path.is_relative_to(Path(os.environ['SO01_SANDBOX']).resolve()),(scope,path)
sc=bpy.context.scene
coll=next(c for c in bpy.data.collections if c.name.startswith('00') and 'Modelar' in c.name)
assert not len(coll.objects),'Use a clean copy of the SO01 template'
for c in sc.collection.children:
    if c!=coll:c.hide_render=True
sc.timeline_markers.clear()
stage=bpy.data.collections.new('Estudio · fotografía')
sc.collection.children.link(stage)
def mat(n):
    m=bpy.data.materials.new('SO01 · '+n);m.use_nodes=True
    nd=m.node_tree.nodes;lk=m.node_tree.links.new
    bs=nd.get('Principled BSDF')
    if n=='glass':
        t=nd.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(R/'Cache/glass.tga'));t.image.filepath='//../Cache/glass.tga'
        lk(t.outputs['Color'],bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value=.18
        bs.inputs['Transmission Weight'].default_value=.45
        bs.inputs['IOR'].default_value=1.48
        transparent=nd.new('ShaderNodeBsdfTransparent')
        mix=nd.new('ShaderNodeMixShader')
        mix.inputs[0].default_value=.58
        lk(bs.outputs[0],mix.inputs[1]);lk(transparent.outputs[0],mix.inputs[2])
        lk(mix.outputs[0],nd.get('Material Output').inputs['Surface'])
        return m
    path=R/'Cache'/(n+'.tga')
    if (R/'Arte'/(n+'_co.png')).exists():path=R/'Arte'/(n+'_co.png')
    t=nd.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(path))
    t.image.filepath='//../'+('Cache/' if path.suffix=='.tga' else 'Arte/')+path.name
    lk(t.outputs['Color'],bs.inputs['Base Color'])
    bump=nd.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.022 if n=='block' else .011
    bump.inputs['Strength'].default_value=.32
    lk(t.outputs['Color'],bump.inputs['Height']);lk(bump.outputs[0],bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value={'block':.21,'tiles':.27,'sign':.29,'metal':.42}.get(n,.82)
    if n in ('metal','sign','cast'):bs.inputs['Metallic'].default_value=.5
    if n=='cast':bs.inputs['Roughness'].default_value=.67
    if n in ('floor','clad','dry','linen'):
        bs.inputs['Specular IOR Level'].default_value=.16
        bs.inputs['Roughness'].default_value=.89
    if n=='porcelain':bs.inputs['Roughness'].default_value=.21
    if n=='block':
        bs.inputs['Transmission Weight'].default_value=.20
        lk(t.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.18
    return m
materials={n:mat(n) for n in {p['m'] for p in parts}}
for p in parts:
    me=bpy.data.meshes.new(p['n']);me.from_pydata(p['v'],[],p.get('visual_faces',p['f']));me.update()
    obj=bpy.data.objects.new(p['n'],me);coll.objects.link(obj)
    me.materials.append(materials[p['m']]);layer=me.uv_layers.new(name='Metros')
    for poly in me.polygons:
        coords=[p['v'][j] for j in poly.vertices]
        for j,q in zip(poly.loop_indices,surface_uv(p,poly.vertices,poly.normal)):layer.data[j].uv=q
    obj['LOD máximo']=p['l'];obj['Colisión']=p['c'];obj['Roadway']=p['r']
def stageobj(n,data):
    obj=bpy.data.objects.new(n,data);stage.objects.link(obj);return obj
# A neutral gravel courtyard catches the same shadows as the building.
me=bpy.data.meshes.new('Plataforma fotográfica');me.from_pydata([(-350,-350,-.16),(350,-350,-.16),(350,350,-.16),(-350,350,-.16)],[],[(0,1,2,3)])
plane=stageobj('Grava · solo fotografía',me)
gm=bpy.data.materials.new('Balasto húmedo');gm.use_nodes=True
nd=gm.node_tree.nodes;lk=gm.node_tree.links.new;bs=nd.get('Principled BSDF')
tc=nd.new('ShaderNodeTexCoord');noise=nd.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=9;noise.inputs['Detail'].default_value=4;lk(tc.outputs['Object'],noise.inputs[0])
ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.026,.028,.023,1);ramp.color_ramp.elements[1].color=(.21,.185,.136,1)
lk(noise.outputs[0],ramp.inputs[0]);lk(ramp.outputs[0],bs.inputs[0])
bm=nd.new('ShaderNodeBump');bm.inputs['Distance'].default_value=.09;lk(noise.outputs[0],bm.inputs['Height']);lk(bm.outputs[0],bs.inputs['Normal']);me.materials.append(gm)
sc.world=bpy.data.worlds.new('Cielo cubierto de Sosnovy Bor');sc.world.use_nodes=True
sky=sc.world.node_tree.nodes.new('ShaderNodeTexSky')
try:sky.sky_type='MULTIPLE_SCATTERING';sky.sun_elevation=.42;sky.sun_rotation=-1.85;sky.sun_disc=False
except (AttributeError,TypeError):pass
bg=sc.world.node_tree.nodes.get('Background');sc.world.node_tree.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs['Strength'].default_value=.26
def light(n,pos,target,energy,size,color,kind='AREA'):
    light=bpy.data.lights.new(n,kind);o=stageobj(n,light);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    light.energy=energy;light.color=color
    if kind=='AREA':light.shape='DISK';light.size=size
    else:light.angle=.19
light('Luz de tarde',(-10,-16,20),(0,0,0),2.1,1,(1,.91,.77),'SUN')
light('Ventana del vestidor',(-5,1.7,2.72),(-3,-.4,.4),190,3,(1,.86,.69))
light('Reflejo de patio',(.1,2.58,2.68),(-4,.24,1.2),125,3,(.86,.94,1))
light('Claridad de la sala caliente',(5.4,1.5,2.72),(6.2,1.8,1.0),122,2.5,(1,.84,.67))
light('Luz junto al hogar',(4.1,.14,2.46),(7.2,.69,1.0),76,2.3,(.86,.92,1))
views=[('01-Fachada',(-16.8,-25.1,5.25),(0,-.15,2.4),43),('02-Patio',(15.9,24.5,5.4),(0,.2,2.45),41),('03-Interior',(1.92,-2.61,1.55),(-4.5,2.48,1.45),24),('04-Detalle',(3.43,.57,1.55),(6.72,1.48,1.24),16)]
cams=[]
for title,pos,target,lens in views:
    cam=bpy.data.cameras.new(title);o=stageobj(title,cam);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens;cam.clip_start=.035;cams.append(o)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.cycles.max_bounces=4
sc.render.threads_mode='FIXED';sc.render.threads=3
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=0
sc.render.resolution_x=1440;sc.render.resolution_y=810;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93
sc.render.use_border=False;sc.render.use_sequencer=False;sc.use_nodes=False
sc.camera=cams[0]
for c in sc.collection.children:
    if c not in (stage,coll):c.hide_viewport=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'Modelo/SO01.blend'),compress=True,relative_remap=False)
print('SAVED',len(parts),flush=True)
for cam in cams:
    if os.environ.get('SO01_EXTERIORS_ONLY') and cam.name[:2] in ('03','04'):continue
    sc.camera=cam;sc.render.filepath=str(R/'Capturas'/(cam.name+'.jpg'));bpy.ops.render.render(write_still=True);print('RENDERED',cam.name,flush=True)







