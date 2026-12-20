"""Alturas y obstáculos en la colocación compilada. Las ruedas se muestrean sin dinámica de suspensión."""
from parque import *
from paso import selecciones,RUTA_PIE
from revestimientos import pareja
@lru_cache(2)
def estudiar(sector,con):
 d=inventario()
 wr=read(sector/'wrp.json')
 reg=read(sector/'registro.json')
 hit=read(con/'pieza.json')
 assert wr['base']==MADRE['mundo']and wr['altas']==len(reg)==23
 ob=rod.obstrucciones()
 del ob['19402512']
 tris=[];datos=[];piezas={}
 for i,a in d.items():
  if a['tipo'] not in ['estacion','vias','acera','calle']:continue
  if not a['piso'].intersects(sh.box(-37,-44,27,17)):continue
  m,h=modelo(a['path'])
  assert h==a['sha']
  datos.append((i,m,a['m'],a['tipo']))
 for u in reg:
  if u['uso']!='urbano':continue
  p=con/'native/output'/Path(u['path']).name
  data=p.read_bytes()
  assert code(data)==u['sha']==hit['ficheros'][p.stem]['odol']
  m=od.ODOL.from_bytes(data,strict=True)
  assert len(m.lods)==8 and not m.lod_errors
  niveles=[];insumos=set()
  for i in [1,2,3,4]:
   l=nearlod(m,i)
   v=[i for s in l.sections for i in s.get_face_indices(l.faces)]
   assert len(v)==len(set(v))==len(l.faces)
   for s in l.sections:
    assert s.texture_index>=0 and s.material_index>=0
    t=l.textures[s.texture_index];rv=l.materials[s.material_index]
    k=Path(rv.material_name).stem
    assert (t,rv.material_name)==pareja(k)and t.endswith('_ca.paa')==bool(s.special&0x100)
    for r in [t,rv.material_name]+[s.texture.lower()for s in rv.stage_textures if s.texture and s.texture[0]!='#']:
     assert (con/'project'/r).is_file() or (r=='dz\\data\\data\\env_land_co.paa' and (PROJ/r).is_file()),r
     insumos.add(r)
   n=len(list(caras(l)))
   assert len(l.normals)==len(l.vertices)<32768 and n==hit['ficheros'][p.stem]['log'][i-1]['tris']
   niveles.append(dict(lod=i,vertices=len(l.vertices),triangulos=n,secciones=len(l.sections)))
  assert all(a['triangulos']>b['triangulos']for a,b in pairwise(niveles))
  r=nearlod(m,3e15)
  assert min(v.y for v in r.normals)>.615
  for mat in nearlod(m,7e15).materials:
   assert 'penetration'in mat.material_name and (PROJ/mat.material_name).is_file()
  piezas[p.stem]=dict(sha=code(data),niveles=niveles,materiales=sorted(insumos),fisica=len(nearlod(m,1e13).named_selections),pisadas=len(r.faces),suelo=r.textures)
  datos.append((u['id'],m,np.asarray(u['matrix']),u['ref']))
 for i,m,f,grupo in datos:
  r=nearlod(m,3e15)
  q=vs(r,f)[np.array(list(caras(r)),int)]
  tris.append((q,i))
  if i>=19402512:
   for j,pts in enumerate(selecciones(nearlod(m,1e13))):
    v=local(pts[:,[0,2,1]]@f[:9].reshape(3,3)+f[9:])
    # Altura de paso, sin viga de cubierta ni solera.
    if v[:,2].max()>(.0795 if i==19402512 else -.75)and v[:,2].min()<2.205:
     ob[grupo+'-%03d'%j]=sh.MultiPoint(v[:,:2]).convex_hull
 for p in plantas():
  q,=[u for u in reg if u['ref']==p['ref']]
  x,=[u for u in cache()['filas'] if u['ref']==p['ref']]
  assert np.max(abs(np.asarray(q['matrix'])-x['matrix']))<.00005 and q['sha']==x['sha']
  ob[p['ref']]=p['contacto']
 tri=np.vstack([q for q,i in tris])
 key=np.hstack([np.repeat(i,len(q))for q,i in tris])
 arbol=sh.STRtree(sh.polygons(tri[:,:,:2]))
 def niveles(uv,total=False):
  uv=np.asarray(uv).reshape(-1,2)
  tierra=rasante(uv);z=tierra.copy()
  j,k=arbol.query(sh.points(uv))
  a,b,c=np.swapaxes(tri[k],0,1)
  dx=b-a;dy=c-a
  d=dx[:,0]*dy[:,1]-dx[:,1]*dy[:,0]
  alto=np.abs(d)>1e-10
  d[~alto]=1.
  v=uv[j]-a[:,:2]
  s=(dy[:,1]*v[:,0]-dy[:,0]*v[:,1])/d
  u=(-dx[:,1]*v[:,0]+dx[:,0]*v[:,1])/d
  ok=alto&(s>=-1e-6)&(u>=-1e-6)&(s+u<=1.000001)
  v=a[:,2]+s*dx[:,2]+u*dy[:,2]
  np.maximum.at(z,j[ok],v[ok])
  if total:
   fuente=np.zeros(len(z),int);ii=ok&(v==z[j]);fuente[j[ii]]=key[k[ii]]
   return z,tierra,fuente
  return z
 return niveles,ob,piezas
def prueba(sector,con):
 niveles,ob,piezas=estudiar(sector,con)
 rodado=rod.espacio(ob)
 perfil=rod.perfiles(niveles)
 # Centro de acera, senda frente al quiosco y tramo lateral. Se conserva el recorrido de control de M01.
 r=planta()['ronda']
 comienzo=sh.get_coordinates(r)[::-1]
 via=np.array([[-19.0,-13.75],[-20.55,-10.39],[-21.74,-6.02],[-21.82,-.5],[-21.79,4.8],[-18.5,4.8]])
 acera=np.array([[-29.9,2.1],[-25.12,-.167],[-23.1,.04],[-21.5,2.51],[-20.8,4.77],[-18.50,4.80]])
 camino=dict(principal=RUTA_PIE,acera=acera,quiosco=np.vstack([comienzo,via]),servicio=np.array([[-21.70,5.63],[-20.04,7.36],[-18.44,7.29],[19.23,7.26],[19.25,-8.70],[16.07,-9.41],[8.65,-9.04],[0.,-9.78]]))
 marcha={}
 for nombre,tr in camino.items():
  linea=sh.LineString(tr);dist=np.linspace(0,linea.length,int(np.ceil(linea.length/.032))+1)
  pos=sh.get_coordinates(sh.line_interpolate_point(linea,dist))
  z,base,f=nn=niveles(pos,True)
  dh=abs(np.diff(z));peor=int(np.argmax(dh))
  libres=sorted((linea.distance(v),ref)for ref,v in ob.items() if not v.is_empty)
  margen=libres[0][0]
  marcha[nombre]=dict(longitud=linea.length,salto_mm=1000*dh.max(),intervalo_m=dist[1],maximo_en=pos[peor],soporte=[int(i) for i in np.unique(f)],sin_losa_m=np.count_nonzero(f==0)*dist[1],eje_libre=margen,cercanos=libres[:4],ruta=tr)
  print(nombre,'longitud',round(linea.length,2),'Δ mm',round(dh.max()*1000,3),'en',pos[peor].round(2),'bajo',np.unique(f),'al borde',[(round(a,2),b)for a,b in libres[:3]],flush=True)
 espacio=sh.union_all(list(ob.values()))
 assert espacio.intersects(sh.LineString([[-23.,3.012],[-16.,3.012]]))
 assert espacio.intersects(sh.LineString([[-9.,-12.40],[-8.,-10.45]]))
 assert all(p['libre'][0][0]>.3 for p in rodado.values())
 assert all(p['salto_mm']<9 for p in perfil.values())
 assert all(q['eje_libre']>.375 and q['salto_mm']<18 for q in marcha.values())
 assert marcha['principal']['soporte'][-2:]==[19402513,19402514]
 save(sector/'pasos.json',dict(entrada=read(sector/'wrp.json')['wrp'],nativos=piezas,origen=MAP,marcha=marcha,vehiculos=rod.medidas_carro()[0],barrido=rodado,huellas=perfil,alcance='Perfiles estáticos sobre terreno y Roadway. Sin modelo de neumático ni suspensión. Las cotas son relativas al apoyo de M01.'))
if __name__=='__main__':prueba(Z/sys.argv[1],Z/sys.argv[2])
