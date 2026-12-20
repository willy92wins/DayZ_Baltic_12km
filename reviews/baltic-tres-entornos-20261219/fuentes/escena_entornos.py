"""Blender 5.1. Archivo del entorno con edificio de referencia en arcilla y guías conmutables."""
import bpy,math,sys,json,collections,hashlib,time
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
t=Path(args[0]);clave=args[1];l=1;fase=args[2]
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
dest=t/(clave+'_Entorno.blend')
sc=bpy.context.scene
d=bpy.data
FASES={
 'B01':{'frente':((-21.1,-28.3,5.08),(-8.1,-16.3,1.02),25,.09),'detalle':((-11.13,-19.58,1.578),(-13.517,-16.324,1.355),35,.054),'rampa':((-16.14,-15.682,1.598),(-18.339,-12.71,.772),34,.245),'patio':((4.583,17.344,1.686),(7.397,13.283,.8),29,.234)},
 'U01':{'frente':((12.13,-18.281,4.633),(-3.001,-11.547,.98),25,.135),'detalle':((-9.403,-11.795,1.526),(-11.497,-8.6,1.043),37,.087),'patio':((-12.425,13.526,2.067),(-7.213,8.52,.982),31,.195),'cabos':((18.12,-10.264,1.316),(15.619,-8.67,.532),32,.124)},
 'U02':{'frente':((-16.532,-25.274,5.592),(-1.589,-9.818,1.548),24,.087),'detalle':((-8.597,-12.163,1.814),(-12.103,-8.821,1.091),34,.123),'patio':((16.252,-12.361,1.631),(11.533,-9.448,.845),31,.103),'bobina':((-18.574,-4.523,1.27),(-16.323,-3.84,.456),34,.197)}}
CAMS=FASES[clave]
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
 uv=mesh.uv_layers.new(name='UV Baltic')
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
 sc.name='Entorno '+clave
 pal={}
 data=json.loads((t/'nivel1.json').read_text(encoding='utf8'))
 c=d.collections.new('Obra '+clave);sc.collection.children.link(c)
 cp=d.collections.new('Referencias · ocultar para exportar');sc.collection.children.link(cp)
 c['matriz_edificio']=data['hito']
 c['matriz_entorno']=data['ubicacion']['matrix']
 c['origen_ODOL']=data['centro']
 c['triangulos']=data['tris']
 c['id_WRP']=data['ubicacion']['id']
 c['modelo']=data['ubicacion']['path']
 c['sha256']=hashfile(t/'nivel1.json')
 c['indicaciones']='Metros. X a la derecha, Y al fondo, Z arriba. El origen coincide con el edificio. Restar origen_ODOL antes de exportar solo Obra.'
 dataimgs={}
 def tex(k):
  real=fase!='volumen'
  key=data['atlas'][k]if real else k
  if key in dataimgs:return dataimgs[key]
  m=d.materials.new('Baltic · '+key)
  m.use_nodes=True
  nd=m.node_tree;shader=nd.nodes.get('Principled BSDF')
  shader.inputs['Roughness'].default_value=.79
  color=(.52,.496,.451,1)
  if real:
   p=t.parent/'texturas'/(key+('_ca'if k in ('brotes','rodera')else '_co')+'.png')
   def imnode(p,loc,col):
    node=nd.nodes.new('ShaderNodeTexImage');node.image=d.images.load(str(p),check_existing=True)
    node.location=loc
    if not col:node.image.colorspace_settings.name='Non-Color'
    return node
   tx=imnode(p,(-610,350),True)
   nd.links.new(tx.outputs['Color'],shader.inputs['Base Color'])
   if k in ('brotes','rodera'):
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
    nd.nodes.active=tx
  m.diffuse_color=color
  dataimgs[key]=m
  return m
 for k in data['atlas']:pal[k]=tex(k)
 groups=collections.defaultdict(list)
 for g,k,p,q in data['caras']:groups[g].append((k,p,q))
 for n,items in groups.items():geo(c,n,items,pal)
 # Sacar el suelo y el edificio de la colección de autor. La escena no depende de FBX o bibliotecas.
 for n,(p,fs),tono in [('Terreno de apoyo',data['terreno'],(.083,.074,.051,1)),('Volumen de referencia',(data['edificio']['vert'],data['edificio']['caras']),(.365,.337,.275,1))]:
  g=d.materials.new('Estudio · '+n);g.use_nodes=True;g.diffuse_color=tono
  g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=tono
  me=d.meshes.new(n);me.from_pydata(p,[],fs);me.materials.append(g);me.update()
  obj=objeto(cp,n,me);obj.hide_select=True
 cc=d.collections.new('Guías de paso · activar para medir');sc.collection.children.link(cc)
 cc.hide_viewport=True;cc.hide_render=True
 for n,pts in data['rutas'].items():
  cr=d.curves.new(n,'CURVE');cr.dimensions='3D';cr.bevel_depth=.047
  spl=cr.splines.new('POLY');spl.points.add(len(pts)-1)
  for v,p in zip(spl.points,pts):v.co=(*p,1.)
  lin=objeto(cc,n,cr);lin.show_in_front=True;lin.color=(.218,.948,.576,1)
  g=d.materials.new('Traza · '+n);g.diffuse_color=lin.color;cr.materials.append(g)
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
    space.region_3d.view_location=(0,-8,1.44)
    space.region_3d.view_perspective='CAMERA'
    space.shading.color_type='TEXTURE';space.shading.show_backface_culling=True
    space.overlay.show_overlays=False
  bpy.ops.file.pack_all()
  assert all(im.packed_file for im in d.images if im.source=='FILE'and im.users)
  bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False)
def revisar():
 assert Path(bpy.data.filepath).resolve()==dest.resolve() and sc.name=='Entorno '+clave
 cs=d.collections['Obra '+clave]
 assert not d.libraries and all(im.packed_file for im in d.images if im.source=='FILE'and im.users)
 total=0
 for o in cs.all_objects:
  assert o.type=='MESH' and all(o.scale[n]==1. for n in range(3)) and o.data.uv_layers.active
  o.data.calc_loop_triangles()
  total+=len(o.data.loop_triangles)
 assert total==cs['triangulos'],(total,cs['triangulos'])
 assert cs['sha256']==hashfile(t/'nivel1.json')
 print('Verificado',clave,hashfile(dest),total,flush=True)
 for n in args[3:]:
  sc.render.resolution_x=1040;sc.render.resolution_y=635;sc.cycles.samples=6
  sc.camera=d.objects[n]
  sc.view_settings.exposure=float(sc.camera['ev'])*1.76
  out=t/(n+'.png')
  sc.render.filepath=str(out)
  bpy.ops.render.render(write_still=True)
  rec=dict(id=n,camera=n,path=str(out),sha256=hashfile(out),samples=sc.cycles.samples,artifact_sha256=hashfile(dest))
  (t/(n+'.json')).write_text(json.dumps(rec,indent=2),encoding='utf8')
  print('Vista',n,rec['sha256'],flush=True)
if fase=='crear':crear()
else:revisar()
