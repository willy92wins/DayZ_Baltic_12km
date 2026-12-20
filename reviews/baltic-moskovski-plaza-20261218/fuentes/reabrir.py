"""Blender 5.1.1 en segundo plano. Importación de los paneles del M01 a escala natural."""
import bpy,math,sys,json,collections,hashlib,time
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
t=Path(args[0]);l=int(args[1]);fase=args[2]
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
patio=(t/'patio.json').exists()
dest=t/'Plaza.blend'
sc=bpy.context.scene
d=bpy.data
CAMS={
 'frente':((-7.8,-28.3,11.3),(-1.6,-10.9,.45),22,.04),
 'rostro':((-3.9,-28.6,1.61),(-1.,-5.8,4.52),20,.02),
 'aereo':((-12.6,-24.4,48.1),(-7.3,-4.9,.2),31,.09),
 'ovale':((5.69,-17.61,1.48),(10.61,-12.1,.58),26,.12),
 'silla':((-5.1,-13.21,1.514),(-8.57,-11.32,.56),32,.08),
 'estafeta':((-21.41,.4,1.557),(-19.09,1.56,1.),37,.07),
 'baldosas':((1.91,-13.59,1.622),(1.54,-10.32,.38),32,.04),
 'indica':((-5.08,-20.47,1.29),(-6.64,-15.99,1.1),40,.08),
 'equipaje':((14.61,-10.85,1.60),(16.69,-7.76,.68),37,.08),
 'lamparas':((-9.4,-17.74,2.77),(-6.56,-13.51,3.8),39,.06),
 'acceso':((-24.93,.7,1.66),(-19.29,3.3,1.0),24,.10),
 'entrada':((-25.2,-19.75,1.55),(-11.74,-9.6,2.),24,.12),
 'madera':((-5.31,-27.16,1.34),(-4.27,-22.57,-.29),31,.06),
 'detras':((19.14,10.38,1.56),(10.53,7.2,1.24),26,.11),
 'calle':((-21.45,7.18,1.58),(-21.95,-7.2,.3),31,.09),
 'tapa':((-15.98,-8.19,1.12),(-17.27,-6.37,.104),46,.11)}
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
  face.material_index=ix[k];face.use_smooth=k!='brotes'
  for i in face.loop_indices:
   j=(k,mesh.loops[i].vertex_index,tuple(round(q,6)for q in uvn[i]))
   esquinas[j].append(face.normal.copy());orden.append((j,face.normal.copy()))
 normales=[sum((q for q in esquinas[j]if q.dot(n)>.677),Vector()).normalized()for j,n in orden]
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
 c=d.collections.new('Plaza · M01' if patio else 'Estación M01');sc.collection.children.link(c)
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
   p=t/'texturas'/(key+('_ca'if k in ('vidrio','calado','brotes')else '_co')+'.png')
   def imnode(p,loc,col):
    node=nd.nodes.new('ShaderNodeTexImage');node.image=d.images.load(str(p),check_existing=True)
    node.location=loc
    if not col:node.image.colorspace_settings.name='Non-Color'
    return node
   tx=imnode(p,(-610,350),True)
   nd.links.new(tx.outputs['Color'],shader.inputs['Base Color'])
   if k in ('vidrio','calado','brotes'):
    nd.links.new(tx.outputs['Alpha'],shader.inputs['Alpha'])
    shader.inputs['Roughness'].default_value=.19 if k=='vidrio'else .91 if k=='brotes' else .67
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
 if patio:
  pts,fs=data['terreno']
  me=d.meshes.new('Cotas del entorno');me.from_pydata(pts,[],fs);me.materials.append(g)
  objeto(cp,'Rasante auxiliar de estudio',me)
  c['estacion']=data['estacion']
 else:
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
 sc.cycles.max_bounces=5;sc.cycles.transparent_max_bounces=72;sc.cycles.samples=28
 sc.render.resolution_percentage=100;sc.render.resolution_x=1440;sc.render.resolution_y=900
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 sc.render.image_settings.compression=28
 if fase!='volumen':
  for view in bpy.data.screens:
   if view.name!='Layout':continue
   for ar in view.areas:
    if ar.type!='VIEW_3D':continue
    space=ar.spaces.active;space.region_3d.view_distance=38.
    space.region_3d.view_location=(-6,-7,.6)if patio else (0,0,6.32)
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
if fase not in ('abrir','comprobar'):crear()
else:
 assert Path(bpy.data.filepath).resolve()==dest.resolve()
 assert all(im.packed_file for im in d.images if im.source=='FILE'and im.users)
assert sc.name=='Moskovski'
if len(args)>3:
 if patio and fase=='abrir':
  referencias=json.loads((t/'patio.json').read_text(encoding='utf8'))
  for ruta,nombre,pin in referencias['referencias']:
   ref=Path(ruta);assert hashfile(ref)==pin
   with d.libraries.load(str(ref),link=False)as (src,out):
    assert nombre in src.collections
    out.collections=[nombre]
   sc.collection.children.link(out.collections[0])
 render()
