"""Comparación con las cuatro piezas reales de 1b3d9e12, después de compilar."""
from cabecera import *
import paso
from catalogo import caras
from territorio import coords as altura
def anillo(q):
 v=[tuple(x)for x in q]
 return min(tuple(v[j:]+v[:j])for j in range(len(v)))
def grupos(l):
 return Counter(tuple(sorted(map(tuple,a))) for a in paso.selecciones(l))
def poligonos(l,tr=None):
 v=vertices(l,np.zeros(3))
 if tr is not None:v=tr(v)
 a=[]
 for s in l.sections:
  k=l.textures[s.texture_index] if s.texture_index>=0 else ''
  for i in s.get_face_indices(l.faces):
   a.append((k,anillo(v[list(l.faces[i].vertex_indices)])))
 assert len(a)==len(l.faces)
 return a
def andar(root,mat,art):
 reg=read(root/'vias.json');db=reg['ficheros']
 assert reg['materia']==sha(mat/'materia.json')
 arte=read(art/'nivel1.json')
 assert read(art/'inspection.json')['saved_file_sha256']==sha(art/'Anden.blend')
 res={};prev=defaultdict(list);post=defaultdict(list);nuevos=[]
 for n in VIAS:
  ant=EXT/'fuente/odol'/(n+'.p3d')
  nuevo=root/'native/output'/(n+'.p3d')
  assert sha(ant)==db[n]['fuente']['odol'] and sha(nuevo)==db[n]['odol']
  model,tr,bk=carga(n)
  a,b=(od.ODOL.from_bytes(k.read_bytes(),strict=True)for k in (ant,nuevo))
  assert a.resolutions==b.resolutions
  assert not b.model_info.auto_center and paso.r3(b.model_info.bounding_center)==[0,0,0]
  assert a.model_info.map_type==b.model_info.map_type
  # La versión con mobiliario supera las 1000 caras en la resolución 2.
  # Comprobar la silueta que realmente eligió Binarize para la sombra.
  si=b.model_info.min_shadow
  assert si in (1,2)and a.model_info.min_shadow==1
  if n in [VECINA,PARALELA]:assert si==1
  else:
   shad=tr(vertices(b.lods[si],np.zeros(3)))
   assert shad[:,2].max()>2.87
   assert np.linalg.norm(np.ptp(shad[:,:2],axis=0)-np.ptp(tr(vertices(b.lods[0],np.zeros(3)))[:,:2],axis=0))<.153
   assert b.resolutions[si] in (2.,5.)
  geoa,geob=a.lods[3],b.lods[3]
  assert dict(geoa.named_properties)==dict(geob.named_properties)
  hojas=Counter(poligonos(geoa))
  assert not hojas-Counter(poligonos(geob)),n
  sol0,sol1=grupos(geoa),grupos(geob)
  assert not sol0-sol1
  extras=sol1-sol0
  assert sum(extras.values())=={MUELLE:6,EXTREMO:5,VECINA:0,PARALELA:0}[n]
  for t in extras:
   pts=tr(coords(t)[:,[0,2,1]])
   assert len(pts)==8
   nuevos.append(sh.MultiPoint(pts[:,:2]).convex_hull)
  def marcas(m):
   l=m.lods[4];v=vertices(l,np.zeros(3))
   return [(z.name,v[list(z.selected_vertices)].tolist())for z in l.named_selections]
  assert marcas(a)==marcas(b)and len(marcas(b))==2
  r0,r1=a.lods[-1],b.lods[-1]
  assert min(v.y for v in r1.normals)>.982
  p0,p1=Counter(poligonos(r0)),Counter(poligonos(r1))
  assert not p0-p1,(n,(p0-p1).most_common(1))
  plus=p1-p0
  assert sum(plus.values())==(12 if n==MUELLE else 0)
  assert all(Path(k).stem=='wood_planks_ext'for k,_ in plus)
  for road,dic in ((r0,prev),(r1,post)):
   for k,v in poligonos(road,tr):
    if n in (MUELLE,EXTREMO):dic[Path(k).stem].append(coords(v))
  levels=[]
  for i,l in enumerate(b.lods[:3]):
   assert 0<len(l.vertices)==len(l.normals)<32768
   assert np.isfinite(vertices(l,np.zeros(3))).all()
   assert np.isfinite(l.uv_sets[0].uv_data).all()
   assert 1<=len(l.sections)<=2
   for sec in l.sections:
    assert min(sec.texture_index,sec.material_index)>=0
    tx=l.textures[sec.texture_index];rv=l.materials[sec.material_index]
    k=Path(rv.material_name).stem
    assert (tx,rv.material_name)==pareja(k)and k in ('muelle','viajero')
    for dep in [tx,rv.material_name]+[s.texture for s in rv.stage_textures if s.texture and s.texture[0]!='#']:
     assert (root/'project'/dep).is_file()
   trian=len(list(caras(l)))
   assert trian==db[n]['niveles'][i]['tris']
   levels.append(dict(res=b.resolutions[i],vertices=len(l.vertices),triangulos=trian,secciones=len(l.sections)))
   if not i:
    assert arte['info'][n]['tris']==trian
    # El dibujo reabierto debe coincidir con las coordenadas del ODOL instalado.
    xyz=np.concatenate([coords(p)for g,k,p,u in arte['caras']if g.startswith(n+' · ')])
    real=tr(vertices(l,np.zeros(3)))
    err=max(cKDTree(x).query(y,k=1)[0].max()for x,y in [(xyz,real),(real,xyz)])
    assert err<.0002,(n,err)
  res[n]=dict(niveles=levels,primera_sombra_anterior=a.model_info.min_shadow+1,primera_sombra=si+1,anterior=sha(ant),nuevo=sha(nuevo),caras_originales_roadway=sum(p0.values()),caras_nuevas_roadway=sum(plus.values()),componentes_anteriores=sum(sol0.values()),componentes_espera=sum(extras.values()),marcas=marcas(b),desviacion_visible_max=err)
  print(n,levels[0],sum(plus.values()),sum(extras.values()),err,flush=True)
 assert sum(d['niveles'][0]['triangulos']for d in res.values())==read(art/'inspection.json')['evaluated_triangles']
 terreno=np.load(T/'alturas.npy')
 q,s=tablero()
 v=sh.LineString(q[:,0,:2]);zona=sh.union_all(nuevos)
 luz=zona.distance(v)
 assert 2.45<luz<2.55 and not zona.intersects(v.buffer(2.42))
 # Control negativo. Recorrer justo por encima de uno de los asientos debe fallar.
 assert zona.intersects(sh.LineString(.12*q[:,0,:2]+.88*q[:,1,:2]))
 def barrido(a):
  d=np.linspace(.005,s[-1]-.005,1913)
  xy=np.array([posicion(t) for t in d])
  x=xy[:,0]*(1-a)+xy[:,1]*a
  h=paso.nivel(x[:,:2],post['concrete_ext'])
  assert h.min()>-1.0 and abs(np.diff(h)).max()<.011
  return abs(np.diff(h)).max()
 maximo=max(barrido(k)for k in [.04,.21,.53,.74,.96])
 empalme=abs(limite(carga(MUELLE)[0].lods[-1],carga(MUELLE)[1])[-1]-limite(carga(EXTREMO)[0].lods[-1],carga(EXTREMO)[1])[0]).max()
 assert empalme<.0001
 # Medir en nueve líneas de aproximación sobre el DTM y el Roadway real de la tarima.
 r=limite(carga(MUELLE)[0].lods[-1],carga(MUELLE)[1],'wood_planks_ext')
 diry=unit((r[0]-r[1]).mean(0))
 ax=np.arange(1.48,-1.45,-.04)
 tray=[]
 for t in [.04,.15,.25,.375,.5,.625,.75,.85,.96]:
  p=r[0,0]*(1-t)+r[0,1]*t+ax[:,None]*diry
  z=altura(terreno,xz(p[:,:2]))-H0
  def h(m):
   pie=paso.nivel(p[:,:2],m['wood_planks_ext'])
   return np.maximum(z,pie)
  a,b=[abs(np.diff(h(k))).max()for k in [prev,post]]
  assert b<.009 and b<a*.25,(t,a,b)
  tray.append(dict(fraccion=t,antes=a,despues=b))
 terreno_paso=sh.LineString(paso.RUTA_PIE)
 assert not zona.intersects(terreno_paso.buffer(.64))
 print('ancho libre',luz,'unión',empalme,'salto superior',maximo,'centro',tray[4],flush=True)
 save(root/'transito.json',dict(entrada=inside['mapa'],modelos=res,sha=sha(root/'vias.json'),ancho_libre=luz,ancho_tablero=3.18,longitud=s[-1],salto_40mm_anden=maximo,union=empalme,tarima=tray,nuevos=len(nuevos),prueba_negativa='El recorrido por el eje de los bancos interseca su contacto. Banda de 2,42 m despejada.'))
if __name__=='__main__':andar(*(T/x for x in sys.argv[1:]))
