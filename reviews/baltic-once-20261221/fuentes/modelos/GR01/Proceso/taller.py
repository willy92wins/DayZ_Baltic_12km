from pathlib import Path
import bpy as b, sys, os, math
from mathutils import Vector
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).parent))
from bascula import *
from materia import BOX,OUT,CACHE,roles,routes
for key in ('CONFIG','SCRIPTS','DATAFILES','EXTENSIONS'):
 path=Path(b.utils.user_resource(key)).resolve()
 assert path.is_relative_to(BOX.resolve()),(key,path)
s=b.context.scene
def material(k):
 m=b.data.materials.new('GR01 · '+k);m.use_nodes=True;m['DayZ textura'],m['DayZ material']=routes(k)
 tree=m.node_tree;bs=tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.79 if k not in ('esfera','hierro','tablero') else .43
 bs.inputs['Metallic'].default_value=.42 if k in ('zinc','hierro','acero') else .04
 im=tree.nodes.new('ShaderNodeTexImage');im.image=b.data.images.load(str(CACHE/(k+'.png')));im.image.name='GR01 '+k;im.image.filepath=str(CACHE/(k+'.png'))
 if not roles[k][0]:im.image.pack()
 tree.links.new(im.outputs['Color'],bs.inputs['Base Color'])
 if k in ('hierro','estria','tablero'):bs.inputs['Metallic'].default_value=.32;bs.inputs['Roughness'].default_value=.64
 if k=='tablero':
  tile=tree.nodes.new('ShaderNodeTexImage');tile.image=b.data.images.load(str(OUT/'Arte/tablero_nohq.png'));tile.image.colorspace_settings.name='Non-Color';tile.image.pack()
  nm=tree.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=1.15;tree.links.new(tile.outputs['Color'],nm.inputs['Color']);tree.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
  bs.inputs['Metallic'].default_value=.31;bs.inputs['Roughness'].default_value=.58
 elif k=='vidrio':
  tree.links.new(im.outputs['Alpha'],bs.inputs['Alpha']);bs.inputs['Roughness'].default_value=.20;bs.inputs['Metallic'].default_value=.48;bs.inputs['Coat Weight'].default_value=.42
 elif k not in ('esfera',):
  bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.045 if k=='piedra' else .003;tree.links.new(im.outputs['Color'],bump.inputs['Height']);tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
 return m
def mesh(coll,name,vs,fs):
 me=b.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();obj=b.data.objects.new(name,me);coll.objects.link(obj)
 return obj
work=next(c for c in b.data.collections if 'Modelar' in c.name)
for c in s.collection.children:
 if c!=work:c.hide_render=True;c.hide_viewport=True
pieces,_=build();mats={k:material(k) for k in roles};groups=defaultdict(list)
for n,k,v,f,phys,uv in pieces:groups[n,k].append((v,f,uv))
for (n,k),parts in groups.items():
 vs=[]; fs=[]; uvs=[]
 for v,f,u in parts:
  idx=len(vs); vs.extend(v)
  for i,q in enumerate(f):
   fs.append([idx+j for j in q]); uv=mapped(k,v,q,u[i] if u else None);uvs.extend([(x,1-y)for x,y in uv])
 ob=mesh(work,n,vs,fs);ob.data.materials.append(mats[k]);ob.data.uv_layers.new(name='DayZ').data.foreach_set('uv',np.asarray(uvs,dtype='f').ravel())
 if k=='acero' and ('Cántaro' in n or 'Tanque' in n):
  for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4
stage=b.data.collections.new('Estudio de luz y cámaras');s.collection.children.link(stage)
ground=mesh(stage,'Patio de presentación', [(-220,-220,-.505),(220,-220,-.505),(220,220,-.505),(-220,220,-.505)],[(0,1,2,3)])
gm=b.data.materials.new('Granito húmedo de la plaza');gm.use_nodes=True;nt=gm.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.58
co=nt.nodes.new('ShaderNodeTexCoord');noise=nt.nodes.new('ShaderNodeTexNoise');nt.links.new(co.outputs['Object'],noise.inputs['Vector']);noise.inputs['Scale'].default_value=1.6;noise.inputs['Detail'].default_value=5
r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.055,.052,.045,1);r.color_ramp.elements[1].color=(.22,.205,.168,1);nt.links.new(noise.outputs['Fac'],r.inputs['Fac']);nt.links.new(r.outputs['Color'],bs.inputs['Base Color'])
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.35;bump.inputs['Distance'].default_value=.055;nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal']);ground.data.materials.append(gm)
from entorno import ambientar
ambientar(b,stage,mesh,ground,gm,CACHE)
for v in ground.data.vertices:v.co.z=-.021+.00056*v.co.x-.0031*v.co.y
# Distant leafless trees frame this building during presentation only.
rng=np.random.default_rng(411)
vs=[]; fs=[]
def twig(a,tip,r):
 a,tip=np.array(a),np.array(tip);t=unit(tip-a);e=unit(np.cross(t,[1,0,0]));v=np.cross(t,e);off=len(vs)
 for p,radius in [(a,r),(tip,r*.38)]:
  for i in range(5):vs.append(p+radius*(e*math.cos(i*2*math.pi/5)+v*math.sin(i*2*math.pi/5)))
 for i in range(5):fs.append([off+i,off+(i+1)%5,off+5+(i+1)%5,off+i+5])
for i in range(430):
 ang=rng.uniform(0,math.tau);dist=rng.uniform(48,85);x,y=dist*math.cos(ang),dist*math.sin(ang);h=rng.uniform(3.2,10.5)
 lean=rng.uniform(-.6,.6,2);top=np.array([x+lean[0],y+lean[1],h]);foot=np.array([x,y,-.15]);twig(foot,top,h*.019)
 for j in range(12):
  y0=rng.uniform(.28,.92);start=foot+(top-foot)*y0;angle=rng.uniform(0,math.tau);span=h*rng.uniform(.10,.29)*(1.2-.5*y0)
  tip=start+[span*math.cos(angle),span*math.sin(angle),h*rng.uniform(.09,.27)];twig(start,tip,h*.0067)
  for off in [-.71,.56]:
   root=start+(tip-start)*rng.uniform(.43,.69);ang2=angle+off;twig(root,tip+[span*.42*math.cos(ang2),span*.42*math.sin(ang2),span*.53],h*.0033)
ob=mesh(stage,'Abedules y alisos del horizonte',vs,fs);bgmat=b.data.materials.new('Silueta de corteza húmeda');bgmat.use_nodes=True;node=bgmat.node_tree.nodes.get('Principled BSDF');node.inputs['Base Color'].default_value=(.084,.071,.061,1);node.inputs['Roughness'].default_value=.92;ob.data.materials.append(bgmat)
s.world=b.data.worlds.new('Nublado del golfo');s.world.use_nodes=True;tree=s.world.node_tree;bg=tree.nodes.get('Background')
sky=tree.nodes.new('ShaderNodeTexSky');sky.sky_type='MULTIPLE_SCATTERING';sky.sun_elevation=math.radians(23);sky.sun_rotation=math.radians(230);sky.sun_disc=False;tree.links.new(sky.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.10
def light(name,typ,pos,target,energy,size,color):
 data=b.data.lights.new(name,typ);data.energy=energy;data.color=color
 if typ=='SUN':data.angle=.24
 if typ=='AREA':data.shape='DISK';data.size=size
 obj=b.data.objects.new(name,data);stage.objects.link(obj);obj.location=pos;obj.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
light('Claridad entre nubes','SUN',(-8,-10,14),(1,1,0),2.1,0,(1,.90,.76))
light('Rebote del patio','AREA',(2,-3.15,2.9),(0,1.9,1),190,3,(1,.86,.71))
light('Luz de ventanas','AREA',(6.87,1.7,2.8),(-1,1,1),230,3,(.81,.90,1))
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=14;s.cycles.use_denoising=True;s.cycles.max_bounces=4
s.render.threads_mode='FIXED';s.render.threads=3;s.render.resolution_x=1440;s.render.resolution_y=810;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.render.film_transparent=False;s.view_settings.view_transform='AgX';s.view_settings.exposure=0
for mark in s.timeline_markers:mark.camera=None
shots=[('01-Fachada',(-8.7,-6.8,2.55),(-.42,.02,.22),34),('02-Patio',(8.7,7.1,2.65),(.49,0,.24),36),('03-Paso',(-4.65,.42,1.53),(.20,.75,.19),26),('04-Detalle',(-.49,.18,1.55),(0,1.65,1.035),40)]
cams=[]
for title,pos,target,lens in shots:
 cam=b.data.cameras.new(title);cam.lens=lens;cam.clip_start=.024;cam.clip_end=650;ob=b.data.objects.new(title,cam);stage.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();cams.append(ob)
s.camera=cams[0];b.context.preferences.filepaths.save_version=0
for scr in b.data.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False
for im in b.data.images:
 if im.source=='FILE' and im.filepath and not im.packed_file and Path(b.path.abspath(im.filepath)).parent.resolve()==CACHE.resolve():
  im.filepath='//../tmp/cache/'+Path(im.filepath).name
b.ops.wm.save_as_mainfile(relative_remap=False,filepath=str(OUT/'Modelo/GR01.blend'),compress=True)
for shot,cam in zip(shots,cams):
 if os.environ.get('GR01_VISTAS') and shot[0] not in os.environ['GR01_VISTAS'].split(','):continue
 s.camera=cam;s.render.filepath=str(OUT/'Capturas'/(shot[0]+'.jpg'));b.ops.render.render(write_still=True)




