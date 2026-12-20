"""Blender 5.1. Modelos originales. Suelo medido en colección auxiliar, cámara a pie."""
import bpy,math,sys,json,collections,hashlib,time
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
t=Path(args[0]);clave=args[1];l=1;fase=args[2]
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
dest=t/(clave+'_Kingisepp.blend')
sc=bpy.context.scene
d=bpy.data
CAMS={
 'K01':{'frente':((-9.56,-18.36,1.58),(-2.81,-4.71,2.27),18,0),
 'puerta':((4.12,-13.57,1.53),(0,-7,2.12),22,0),
 'nave':((-9.26,-.77,1.67),(2.52,.88,1.89),21,1.22),
 'puestos':((1.22,-.36,1.64),(6.47,3.8,1.37),24,1.13),
 'puestos2':((.37,2.26,1.6),(-6.21,-3.15,1.42),24,1.13),
 'escalera':((14.14,18.3,1.29),(1.6,2.,2.81),24,0),
 'balanza':((-8.96,-.55,1.518),(-8.13,-2.62,1.25),32,1.41),
 'paso':((.53,-5.7,1.58),(.10,3.27,1.73),19,1.)},
 'K02':{'frente':((23.18,-21.6,3.43),(1.8,-.4,1.41),28,0),
 'via':((-13.71,-7.77,1.64),(-3.13,-4.95,1.64),22,.23),
 'nave':((10.61,-1.34,1.65),(-4.83,1.12,1.87),21,1.61),
 'muelle':((-7.96,-1.61,1.68),(-.32,1.26,1.46),22,1.66),
 'patio':((-16.54,21.08,1.39),(-3,4.,1.62),24,.14),
 'oficina':((-5.38,4.76,1.63),(-9.57,6.45,1.29),19,1.79),
 'cable':((8.33,.75,1.37),(5.95,2.79,.891),29,1.68),
 'paso':((.1,7.92,.963),(.05,1.8,1.45),23,1.17)}
}[clave]
CAMS.update({
 'K01':{
 'plaza':((-7.55,-12.21,1.81),(-2.436,-6.563,1.513),22,.23),
 'bici':((8.253,-9.097,1.701),(9.512,-6.694,.701),25,.18),
 'carro':((-14.954,-9.376,1.573),(-12.981,-5.241,1.161),25,.26),
 'ribera':((7.742,13.795,.884),(-.861,7.928,.371),23,.12),
 'cruce':((-3.85,-17.458,1.722),(-11.49,-18.865,.573),24,.12),
 'curva':((29.78,-24.39,1.547),(37.519,-32.57,1.156),24,.12),
  'parada':((4.81,-17.575,1.586),(8.52,-19.83,1.384),23,.18)},
 'K02':{
 'anden':((-13.71,-7.696,1.633),(-3.92,-5.737,.895),23,.36),
 'carga':((15.240,-7.496,1.629),(8.832,-4.858,.772),26,.24),
 'galpon':((2.313,12.372,.166),(7.,6.519,.027),24,.35),
 'reparto':((-4.64,13.145,.223),(3.144,6.419,.121),22,.23),
 'traviesas':((-23.53,-6.714,1.528),(-15.45,-3.249,-.235),25,.21),
 'caminos':((18.28,21.74,2.526),(3.56,6.73,.049),25,.12)}
}[clave])
def objeto(c,n,data):
 o=d.objects.new(n,data);c.objects.link(o);return o
def geo(c,n,items,palette):
 pts=[];idx={};faces=[];uvn=[];alt=[];ma=[]
 for k,p,q,fallback in items:
  a=[]
  for u in p:
   r=tuple(u)
   if r not in idx:idx[r]=len(pts);pts.append(r)
   a.append(idx[r])
  faces.append(a);uvn.extend([(x,1-y)for x,y in q]);alt.extend([(x,1-y)for x,y in (fallback or q)]);ma.append(k)
 mesh=d.meshes.new(n);mesh.from_pydata(pts,[],faces);mesh.update()
 for nombre,mapa in [('UV DayZ',uvn),('UV de autor',alt)]:
  uv=mesh.uv_layers.new(name=nombre)
  for a,b in zip(uv.data,mapa):a.uv=b
 mesh.uv_layers.active_index=1
 mesh.uv_layers[1].active_render=True
 ix={}
 for k in sorted(set(ma)):ix[k]=len(ix);mesh.materials.append(palette[k])
 # Mismo criterio de normales compartidas que edificio.visual. Un canto de
 # carpintería conserva su arista, un arco comparte la normal entre dovelas.
 esquinas=collections.defaultdict(list);orden=[]
 for face,k in zip(mesh.polygons,ma):
  face.material_index=ix[k];face.use_smooth=k!='brotes'
  for i in face.loop_indices:
   j=(k,mesh.loops[i].vertex_index)
   esquinas[j].append(face.normal.copy());orden.append((j,face.normal.copy()))
 normales=[sum((q for q in esquinas[j]if q.dot(n)>.75),Vector()).normalized()for j,n in orden]
 mesh.normals_split_custom_set(normales)
 mesh.update()
 return objeto(c,n,mesh)
def crear():
 for obj in list(d.objects):d.objects.remove(obj,do_unlink=True)
 for mat in list(d.materials):
  if not mat.users:d.materials.remove(mat)
 sc.name='Kingisepp '+clave
 pal={}
 data=json.loads((t/'nivel1.json').read_text(encoding='utf8'))
 c=d.collections.new('Obra '+clave);sc.collection.children.link(c)
 cp=d.collections.new('Referencias · ocultar para exportar');sc.collection.children.link(cp)
 c['parcela']=data['parcela']
 c['origen_ODOL']=data['centro']
 c['triangulos']=data['tris']
 c['sha256']=hashfile(t/'nivel1.json')
 c['indicaciones']='Metros. X a la derecha, Y al fondo, Z arriba. El origen coincide con el edificio. Restar origen_ODOL antes de exportar solo Obra.'
 dataimgs={}
 def tex(k):
  real=fase!='volumen'
  key=data['atlas'][k]if real else k
  if k in dataimgs:return dataimgs[k]
  m=d.materials.new('Baltic · '+k)
  m.use_nodes=True
  nd=m.node_tree;shader=nd.nodes.get('Principled BSDF')
  shader.inputs['Roughness'].default_value=.79
  color=(.52,.496,.451,1)
  if real:
   p=Path(data['texturas'])/(key+('_ca'if k in ('brotes','rodera','huellas','vidrio','camino','barrio')else '_co')+'.png')
   def imnode(p,loc,col):
    node=nd.nodes.new('ShaderNodeTexImage');node.image=d.images.load(str(p),check_existing=True)
    node.location=loc
    if not col:node.image.colorspace_settings.name='Non-Color'
    return node
   tx=imnode(p,(-610,350),True)
   nd.links.new(tx.outputs['Color'],shader.inputs['Base Color'])
   if k in ('brotes','rodera','huellas','vidrio','camino','barrio'):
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
    norm.name='Normal Map';nd.nodes.active=tx
    if k in data['juego']:
     m['capa_dz']=k
     for i,(tag,node)in enumerate([('color',tx),('relieve',tn)]):
      src,digest=data['juego'][k][i]
      m['huella_'+tag]=digest;m['ruta_'+tag]=src;node.name='Muestra '+tag
      node.label=src.split('/')[-1]
  m.diffuse_color=color
  dataimgs[k]=m
  return m
 for k in data['atlas']:pal[k]=tex(k)
 groups=collections.defaultdict(list)
 for g,k,p,q,j in data['caras']:groups[g].append((k,p,q,j))
 for n,items in groups.items():geo(c,n,items,pal)
 ca=d.collections.new('Accesos '+clave);sc.collection.children.link(ca)
 ca['triangulos']=data['tris_aux'];ca['origen_ODOL']=data['centro_aux']
 grupos=collections.defaultdict(list)
 for g,k,p,q,j in data['alrededores']:grupos[g].append((k,p,q,j))
 for n,items in grupos.items():geo(ca,n,items,pal)
 # Sacar el suelo y el edificio de la colección de autor. La escena no depende de FBX o bibliotecas.
 for n,(p,fs),tono in data['ayudas']:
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
 if fase=='crear':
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
def en_vivo():
 sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'baltic-kingisepp-20261219/fuentes'))
 from vista_local_k import referencia
 referencia(json.loads((t/'nivel1.json').read_text('utf8'))['interprete'],d.materials)
 for q in d.materials:
  if q.get('capa_dz'):q.node_tree.nodes['Normal Map'].uv_map='UV DayZ'
def revisar():
 assert Path(bpy.data.filepath).resolve()==dest.resolve() and sc.name=='Kingisepp '+clave
 cs=d.collections['Obra '+clave]
 assert not d.libraries and all(im.packed_file for im in d.images if im.source=='FILE'and im.users)
 total=0
 for o in cs.all_objects:
  assert o.type=='MESH' and all(o.scale[n]==1. for n in range(3)) and o.data.uv_layers.active
  o.data.calc_loop_triangles()
  total+=len(o.data.loop_triangles)
 assert total==cs['triangulos'],(total,cs['triangulos'])
 ca=d.collections['Accesos '+clave]
 assert sum(len(o.data.loop_triangles) for o in ca.all_objects if o.type=='MESH')==ca['triangulos']
 assert cs['sha256']==hashfile(t/'nivel1.json')
 print('Verificado',clave,hashfile(dest),total,flush=True)
 if args[3:]:en_vivo()
 for n in args[3:]:
  sc.render.resolution_x=1420;sc.render.resolution_y=880;sc.cycles.samples=16
  sc.camera=d.objects[n]
  sc.view_settings.exposure=float(sc.camera['ev'])*1.61
  out=t/(n+'.png')
  sc.render.filepath=str(out)
  bpy.ops.render.render(write_still=True)
  rec=dict(id=n,camera=n,path=str(out),sha256=hashfile(out),samples=sc.cycles.samples,artifact_sha256=hashfile(dest))
  (t/(n+'.json')).write_text(json.dumps(rec,indent=2),encoding='utf8')
  print('Vista',n,rec['sha256'],flush=True)
if fase=='crear':crear()
elif fase=='previa':
 crear();en_vivo()
 for n in args[3:]:
  sc.render.resolution_x=960;sc.render.resolution_y=564;sc.cycles.samples=6
  sc.camera=d.objects[n]
  sc.view_settings.exposure=float(sc.camera['ev'])*1.61
  sc.render.filepath=str(t/(n+'.png'))
  bpy.ops.render.render(write_still=True)
else:revisar()
