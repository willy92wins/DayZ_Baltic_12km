"""Blender 5.1.1 en segundo plano. Importación de los paneles del M01 a escala natural."""
import bpy,math,sys,json,collections,hashlib,time
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
t=Path(args[0]);l=int(args[1]);fase=args[2]
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
dest=t/'Moskovski.blend'
sc=bpy.context.scene
d=bpy.data
CAMS={
 'vano':((-11.716,-3.93,1.658),(-10.952,-5.52,3.85),23.8,1.39),
 'umbral_oeste':((-16.007,3.619,1.583),(-18.21,4.445,3.09),21,1.35),
 'paso':((-4.109,2.52,1.62),(-6.348,3.684,3.162),23,1.5),
 'lateral':((1.793,3.719,1.746),(4.247,3.723,1.462),28,1.57),
 'maleta':((-3.978,3.396,.821),(-3.321,4.78,.232),37,1.64),
 'dintel':((-8.553,-1.62,1.713),(-5.914,-1.166,4.88),21.7,1.58),
 'mostrador':((1.91,.488,1.718),(4.128,2.77,1.507),27,1.54),
 'espera':((-5.337,2.387,1.676),(-2.087,5.344,.929),27,1.41),
 'boveda':((-4.39,-2.62,1.692),(1.052,.41,6.52),17,1.65),
 'mosaico':((-1.63,-3.117,1.711),(-.39,-5.7,.446),24,1.08),
 'zocalo':((-12.475,-2.743,1.687),(-10.51,-5.27,1.035),28,1.16),
 'archivo':((2.137,1.045,1.731),(5.735,-.962,1.55),26,1.26),
 'plazadentro':((-17.35,4.76,1.714),(-5.3,-1.7,2.11),20,1.48),
 'andendentro':((2.62,-4.8,1.724),(-7.16,1.1,2.51),20,1.32),
 'boleto':((2.838,1.586,1.68),(4.243,2.789,1.365),32,1.71),
 'frente':((-27.6,-40.7,1.76),(-.15,0,6.57),38,0.),
 'anden':((-4.08,-36.64,1.83),(-.1,-3.3,6.28),27,0.),
 'plaza':((-33,10.18,1.71),(-8.9,1.42,5.167),25,0.),
 'acceso':((-23.8,4.914,1.72),(-15.87,4.002,2.1),23,.12),
 'cruce':((-18.926,4.8,1.73),(-4.42,-3.71,2.34),21,1.15),
 'galeria':((-14.43,2.76,1.747),(-4.62,-1.286,2.34),20,1.32),
 'sala':((-6.879,-.937,1.703),(1.24,.033,2.882),17.8,1.35),
 'vestibulo':((-3.924,4.325,1.73),(2.314,-4.768,2.12),20,1.45),
 'inverso':((.54,-5.917,1.73),(-4.403,.026,2.198),19.6,1.28),
 'marquesina':((-7.882,-9.207,1.644),(-.59,-6.45,3.027),21.25,.34),
 'minutero':((-.43,-9.593,5.76),(.968,-8.246,3.994),36,.08),
 'huella':((3.9,-12.941,11.816),(.71,-5.24,11.746),44,0.),
 'alero':((-1.376,-16.327,7.66),(.34,-6.8,7.74),28,.17),
 'torre':((-6.111,-14.387,11.86),(-.07,-2.36,13.23),24,0.),
 'norte':((26.764,32.644,2.344),(1.67,.334,6.071),31,0.),
 'taquilla':((-.975,-2.285,1.722),(4.366,2.668,1.683),27,.97),
 'planta':((-.51,-18.48,38),(0,0,0),31,.15),
 'elevacion':((0,-34,6.5),(0,0,7.14),28,0.)}
def objeto(c,n,data):
 o=d.objects.new(n,data);c.objects.link(o);return o
def geo(c,n,items,palette):
 pts=[];idx={};faces=[];uvn=[];ma=[]
 for k,p,q in items:
  a=[]
  for u in p:
   r=tuple(u)
   if r not in idx:idx[r]=len(pts);pts.append(r)
   a.append(idx[r])
  faces.append(a);uvn.extend([(x,1-y)for x,y in q]);ma.append(k)
 mesh=d.meshes.new(n);mesh.from_pydata(pts,[],faces);mesh.update()
 uv=mesh.uv_layers.new(name='Mapa M01')
 for a,b in zip(uv.data,uvn):a.uv=b
 ix={}
 for k in sorted(set(ma)):ix[k]=len(ix);mesh.materials.append(palette[k])
 # Mismo criterio de normales compartidas que edificio.visual. Un canto de
 # carpintería conserva su arista, un arco comparte la normal entre dovelas.
 esquinas=collections.defaultdict(list);orden=[]
 for face,k in zip(mesh.polygons,ma):
  face.material_index=ix[k];face.use_smooth=True
  for i in face.loop_indices:
   j=(k,mesh.loops[i].vertex_index,tuple(round(q,6)for q in uvn[i]))
   esquinas[j].append(face.normal.copy());orden.append((j,face.normal.copy()))
 normales=[sum((q for q in esquinas[j]if q.dot(n)>.48),Vector()).normalized()for j,n in orden]
 mesh.normals_split_custom_set(normales)
 mesh.update()
 return objeto(c,n,mesh)
def crear():
 for obj in list(d.objects):d.objects.remove(obj,do_unlink=True)
 for mat in list(d.materials):
  if not mat.users:d.materials.remove(mat)
 sc.name='Moskovski'
 pal={}
 data=json.loads((t/('nivel%d.json'%l)).read_text(encoding='utf8'))
 c=d.collections.new('Estación M01');sc.collection.children.link(c)
 cp=d.collections.new('Estudio');sc.collection.children.link(cp)
 c['origen']=(8778.72,5.49118,10125.44)
 c['nivel']=l
 c['sha256']=hashfile(t/('nivel%d.json'%l))
 dataimgs={}
 def tex(k):
  real=fase!='volumen'
  key=data['atlas'][k]if real else k
  if key in dataimgs:return dataimgs[key]
  m=d.materials.new('M01 · '+key)
  m.use_nodes=True
  nd=m.node_tree;shader=nd.nodes.get('Principled BSDF')
  shader.inputs['Roughness'].default_value=.79
  color=(.52,.496,.451,1)
  if real:
   p=t/'texturas'/(key+('_ca'if k in ('vidrio','calado')else '_co')+'.png')
   def imnode(p,loc,col):
    node=nd.nodes.new('ShaderNodeTexImage');node.image=d.images.load(str(p),check_existing=True)
    node.location=loc
    if not col:node.image.colorspace_settings.name='Non-Color'
    return node
   tx=imnode(p,(-610,350),True)
   nd.links.new(tx.outputs['Color'],shader.inputs['Base Color'])
   if k in ('vidrio','calado'):
    nd.links.new(tx.outputs['Alpha'],shader.inputs['Alpha'])
    shader.inputs['Roughness'].default_value=.19 if k=='vidrio'else .67
   nm=p.with_name(key+'_n.png')
   if nm.exists():
    tn=imnode(nm,(-785,-40),False);norm=nd.nodes.new('ShaderNodeNormalMap')
    norm.location=(-403,-28)
    nd.links.new(tn.outputs['Color'],norm.inputs['Color'])
    nd.links.new(norm.outputs['Normal'],shader.inputs['Normal'])
    nr=imnode(p.with_name(key+'_r.png'),(-765,-424),False)
    nd.links.new(nr.outputs['Color'],shader.inputs['Roughness'])
  else:
   if k in ['hierro','carbon','zinc','pino','madera','roble','bronce','opaco','persiana','tablones']:color=(.124,.126,.112,1)
   if k in ['revoco','vestibulo','dameros']:color=(.337,.319,.28,1)
   if k in ['vidrio']:shader.inputs['Alpha'].default_value=.137;color=(.23,.29,.31,1)
   shader.inputs['Base Color'].default_value=color
   nd.nodes.active=tx
  m.diffuse_color=color
  dataimgs[key]=m
  return m
 for k in data['atlas']:pal[k]=tex(k)
 groups=collections.defaultdict(list)
 for g,k,p,q in data['caras']:groups[g].append((k,p,q))
 for n,items in groups.items():geo(c,n,items,pal)
 # La base neutra, iluminación y cámaras son auxiliares, fuera del objeto editable.
 g=d.materials.new('Estudio · base neutra');g.use_nodes=True
 g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.165,.17,.142,1)
 geo(cp,'Base de estudio',[('t',[[-230,-230,-.003],[230,-230,-.003],[230,230,-.003],[-230,230,-.003]],[(0,0),(1,0),(1,1),(0,1)])],{'t':g})
 sun=objeto(cp,'Sol',d.lights.new('Sol','SUN'));sun.location=(-25,-30,42)
 sun.rotation_euler=Vector([.615,.946,-.982]).to_track_quat('-Z','Y').to_euler()
 sun.data.color=(1,.880,.718);sun.data.energy=3.;sun.data.angle=math.radians(4.)
 sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.604,.753,.992,1)
 sc.world.node_tree.nodes['Background'].inputs[1].default_value=.842
 sc.camera=objeto(cp,'frente',d.cameras.new('frente'))
 for n,(pos,at,lens,ex)in CAMS.items():
  cam=sc.camera if n=='frente'else objeto(cp,n,d.cameras.new(n))
  cam.location=pos;cam.rotation_euler=(Vector(at)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
  cam.data.lens=lens;cam.data.clip_start=.035;cam.data.clip_end=760;cam.data.display_size=.29;cam['ev']=ex
 sc.render.engine='CYCLES';sc.cycles.device='CPU'
 sc.cycles.use_adaptive_sampling=True;sc.cycles.use_denoising=True
 sc.cycles.max_bounces=5;sc.cycles.transparent_max_bounces=12;sc.cycles.samples=28
 sc.render.resolution_percentage=100;sc.render.resolution_x=1440;sc.render.resolution_y=900
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 sc.render.image_settings.compression=28
 if fase!='volumen':
  for view in bpy.data.screens:
   if view.name!='Layout':continue
   for ar in view.areas:
    if ar.type!='VIEW_3D':continue
    space=ar.spaces.active;space.region_3d.view_distance=38.
    space.region_3d.view_location=(0,0,6.32)
    space.region_3d.view_perspective='CAMERA'
    space.shading.color_type='TEXTURE'
    space.overlay.show_overlays=False
  bpy.ops.file.pack_all()
  assert all(im.packed_file for im in d.images if im.source=='FILE'and im.users)
  bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False)
def render():
 ww,ss=int(args[3]),int(args[4])
 sc.render.resolution_x=ww;sc.render.resolution_y=round(ww*.625)
 sc.cycles.samples=ss
 for n in args[5:]:
  start=time.monotonic()
  sc.render.resolution_y=round(ww*(1.416 if n=='alero'else .625))
  if n not in d.objects:
   pos,at,lens,ex=CAMS[n]
   cam=objeto(d.collections['Estudio'],n,d.cameras.new(n))
   cam.location=pos;cam.rotation_euler=(Vector(at)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
   cam.data.lens=lens;cam.data.clip_start=.035;cam.data.clip_end=760;cam.data.display_size=.29;cam['ev']=ex
  sc.camera=d.objects[n]
  # Para el formato vertical, encuadrar todo el rótulo y el borde de la visera.
  if n=='alero':
   sc.camera.data.lens=22.;sc.camera.data.shift_x=-.037
  sc.view_settings.exposure=float(sc.camera['ev'])*1.76
  out=t/(n+'.png')
  sc.render.filepath=str(out)
  bpy.ops.render.render(write_still=True)
  rec=dict(id=n,camera=n,path=str(out),sha256=hashfile(out),seconds=round(time.monotonic()-start,1),samples=ss)
  if fase=='abrir':rec['artifact_sha256']=hashfile(dest)
  (t/(n+'.json')).write_text(json.dumps(rec,indent=2),encoding='utf8')
  print('Vista',rec,flush=True)
if fase!='abrir':crear()
else:
 assert Path(bpy.data.filepath).resolve()==dest.resolve()
 assert all(im.packed_file for im in d.images if im.source=='FILE'and im.users)
assert sc.name=='Moskovski'
if len(args)>3:render()
