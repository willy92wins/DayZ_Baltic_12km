from pathlib import Path
import bpy as b, sys, os, math
from mathutils import Vector
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).parent))
from estacion import *
from materia import BOX,OUT,CACHE,roles,routes
for key in ('CONFIG','SCRIPTS','DATAFILES','EXTENSIONS'):
 path=Path(b.utils.user_resource(key)).resolve()
 assert path.is_relative_to(BOX.resolve()),(key,path)
s=b.context.scene
def material(k):
 m=b.data.materials.new('KR01 · '+k);m.use_nodes=True;m['DayZ textura'],m['DayZ material']=routes(k)
 tree=m.node_tree;bs=tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.79 if k not in ('zinc','vidrio','hierro','placa') else .43
 bs.inputs['Metallic'].default_value=.42 if k in ('zinc','hierro','cierre') else .04
 im=tree.nodes.new('ShaderNodeTexImage');im.image=b.data.images.load(str(CACHE/(k+'.png')));im.image.name='KR01 '+k
 if not roles[k][0]:im.image.pack()
 else:im.image.filepath='//../../cache/'+k+'.png'
 if k=='acero':
  mix=tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.79,.89,.96,1)
  tree.links.new(im.outputs['Color'],mix.inputs[1]);tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
 else:tree.links.new(im.outputs['Color'],bs.inputs['Base Color'])
 if k=='vidrio':
  tree.links.new(im.outputs['Alpha'],bs.inputs['Alpha']);bs.inputs['Roughness'].default_value=.20;bs.inputs['Metallic'].default_value=.48;bs.inputs['Coat Weight'].default_value=.42
 elif k not in ('placa','aro'):
  bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.045 if k=='piedra' else .018;tree.links.new(im.outputs['Color'],bump.inputs['Height']);tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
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
 if n in ('Cabo en adujas','Corona con cintas','Boyarín de corcho pintado'):
  for p in ob.data.polygons:p.use_smooth=True
stage=b.data.collections.new('Estudio de luz y cámaras');s.collection.children.link(stage)
ground=mesh(stage,'Patio de presentación', [(-220,-220,-.505),(220,-220,-.505),(220,220,-.505),(-220,220,-.505)],[(0,1,2,3)])
gm=b.data.materials.new('Granito húmedo de la plaza');gm.use_nodes=True;nt=gm.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.58
co=nt.nodes.new('ShaderNodeTexCoord');noise=nt.nodes.new('ShaderNodeTexNoise');nt.links.new(co.outputs['Object'],noise.inputs['Vector']);noise.inputs['Scale'].default_value=1.6;noise.inputs['Detail'].default_value=5
r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.055,.052,.045,1);r.color_ramp.elements[1].color=(.22,.205,.168,1);nt.links.new(noise.outputs['Fac'],r.inputs['Fac']);nt.links.new(r.outputs['Color'],bs.inputs['Base Color'])
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.35;bump.inputs['Distance'].default_value=.055;nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal']);ground.data.materials.append(gm)
# Studio pavement follows both measured street contacts and continues into an unbuilt wharf.
for v in ground.data.vertices:
 x,y,z=v.co
 v.co.z=-.325+.02*y-.012*(x+1)
# A distant coastline below the photograph's horizon, never part of game geometry.
def studiomat(name,rgb,rough=.8):
 mm=b.data.materials.new(name);mm.diffuse_color=(*rgb,1);mm.use_nodes=True
 sh=mm.node_tree.nodes.get('Principled BSDF');sh.inputs['Base Color'].default_value=(*rgb,1);sh.inputs['Roughness'].default_value=rough;return mm
wet=studiomat('Agua de la rada',(.064,.12,.143),.28)
landmat=studiomat('Costa lejana',(.285,.335,.325))
edge=studiomat('Granito de muelle',(.18,.161,.135))
ob=mesh(stage,'Agua de la rada',[(-450,-450,-1.7),(450,-450,-1.7),(450,450,-1.7),(-450,450,-1.7)],[(0,1,2,3)]);ob.data.materials.append(wet)
rng=np.random.default_rng(42)
# Keep a short slightly graded yard around the object; beyond it the water reads against shore.
for v in ground.data.vertices:
 x,y,z=v.co;v.co.x=max(-16,min(48,x));v.co.y=max(-44,min(16,y));v.co.z=-.325+.020*v.co.y-.012*(v.co.x+1)
for ax in [0,1]:
 pts=[];fs=[]
 for j in range(70):
  t=-360+j*11;far=155+4*np.sin(j*.6);height=.05+.65*np.cos(j*.17)+rng.uniform(.04,.3)
  for h in [-1.4,height]:
   pts.append((-far,t,h) if ax==0 else (t,far,h))
  if j:fs.append([2*j-2,2*j,2*j+1,2*j-1])
 ob=mesh(stage,'Perfil distante de la costa',pts,fs);ob.data.materials.append(landmat)
# Granite quay copings at the far edge of the service yard.
for j in range(13):
 x=-15.7+j*2.35
 z=-.325+.02*15.3-.012*x
 vs=[(x,-.21,z-.24),(x+2.28,-.21,z-.24),(x+2.28,.21,z-.24),(x,.21,z-.24)]
 vs=[(xx,yy+15.6,zz) for xx,yy,zz in vs];vs+= [(xx,yy,zz+.31) for xx,yy,zz in vs]
 ob=mesh(stage,'Coronación de muelle',vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);ob.data.materials.append(edge)


s.world=b.data.worlds.new('Nublado del golfo');s.world.use_nodes=True;tree=s.world.node_tree;bg=tree.nodes.get('Background')
sky=tree.nodes.new('ShaderNodeTexSky');sky.sky_type='MULTIPLE_SCATTERING';sky.sun_elevation=math.radians(23);sky.sun_rotation=math.radians(230);sky.sun_disc=False;tree.links.new(sky.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.22
def light(name,typ,pos,target,energy,size,color):
 data=b.data.lights.new(name,typ);data.energy=energy;data.color=color
 if typ=='SUN':data.angle=.24
 if typ=='AREA':data.shape='DISK';data.size=size
 obj=b.data.objects.new(name,data);stage.objects.link(obj);obj.location=pos;obj.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
light('Claridad entre nubes','SUN',(-8,-10,14),(1,1,0),2.1,0,(1,.90,.76))
light('Rebote del patio','AREA',(2,-3.15,2.9),(0,1.9,1),190,3,(1,.86,.71))
light('Luz de ventanas','AREA',(6.87,1.7,2.8),(-1,1,1),230,3,(.81,.90,1))
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.max_bounces=4
s.render.threads_mode='FIXED';s.render.threads=3;s.render.resolution_x=1440;s.render.resolution_y=810;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.render.film_transparent=False;s.view_settings.view_transform='AgX';s.view_settings.exposure=0
for mark in s.timeline_markers:mark.camera=None
shots=[('01-Fachada',(15,-31,5.25),(0,0,4.55),40),('02-Patio',(-16,28,5.65),(-.1,0,4.52),39),('03-Interior',(1.48,-2.43,1.32),(4.80,1.73,1.57),22),('04-Detalle',(5.27,-7.16,2.05),(4.04,-4.41,1.76),43)]
cams=[]
for title,pos,target,lens in shots:
 cam=b.data.cameras.new(title);cam.lens=lens;cam.clip_start=.024;cam.clip_end=650;ob=b.data.objects.new(title,cam);stage.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();cams.append(ob)
s.camera=cams[0];b.context.preferences.filepaths.save_version=0
for scr in b.data.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False
b.ops.wm.save_as_mainfile(filepath=str(OUT/'Modelo/KR01.blend'),compress=True,relative_remap=False)
for shot,cam in zip(shots,cams):
 if os.environ.get('KR01_VISTAS') and shot[0] not in os.environ['KR01_VISTAS'].split(','):continue
 s.camera=cam;s.render.filepath=str(OUT/'Capturas'/(shot[0]+'.jpg'));b.ops.render.render(write_still=True)



