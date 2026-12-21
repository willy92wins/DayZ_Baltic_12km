"""Guías de unión entre el suelo medido de Baltic y las piezas aún por modelar. Sin altas en el WRP."""
from perfiles_n import *
import csv,io
import shapely as sh
import math
def encaje(q,d,ob,h):
 t,r,p=locales(d,h)
 v0,f=leer_malla(ob)
 g=(np.rint((v0[:,::2]@r+p)/6)*6-p)@r.T
 suelo=sh.polygons(g[f])
 sitio=q['id'];gr=sitio=='GR01';col=sitio=='AL01'
 a=d['ancho']/2;l=d['fondo']/2
 cara=sh.box(-a,-l,a,l)
 referencia=np.asarray([a,l])
 piezas=[]
 for n,entrada in enumerate(q['pasos']):
  o=np.array(entrada['centro'])[::2]
  j=entrada['lado'];w=entrada['ancho']
  vec=np.array([[0,1],[0,-1],[1,0],[-1,0]],float)[j]
  der=np.abs(vec[::-1])
  alto=-np.min(np.array(entrada['cotas'])[:,1])
  dist=1.4 if gr else l if col else math.ceil(max(.65,11.85*alto)*20)/20.
  def pos(x,u):return np.array(o)+np.asarray(x)[...,None]*vec+np.asarray(u)[...,None]*der
  def local(r):return np.stack(((r-o)@vec,(r-o)@der),-1)
  u=np.array([v[0]-w/2 for v in entrada['cotas']])
  u=np.unique(np.round([*u,-w/2,w/2,0,*([-.85,.85]if gr else [])],8))
  assert np.min(np.diff(u))>.0005
  def laminas():
   if col:
    span=sh.Polygon([pos(x,b)for x,b in ((0,-w/2),(0,w/2),(dist,w/2),(dist,-w/2))])
    for i in np.flatnonzero(sh.intersects(suelo,span)):
     pol=suelo[i].intersection(span)
     if pol.area<1.e-7:continue
     xy=sh.get_coordinates(pol)[:-1]
     for v,j in zip(xy[1:-1],xy[2:]):
      yield np.array([xy[0],v,j])
    return
   # Los apoyos coinciden en ambas jambas y entre ellas, también al cruzar el borde de un triángulo.
   e=np.linspace(0,dist,15) if gr else np.array([0.,.16,.5,.75,.83,.9,.96,1.])*dist
   for x,z in zip(e[:-1],e[1:]):
    for b,c in zip(u[:-1],u[1:]):
     xy=pos([x,x,z,z],[b,c,c,b])
     yield xy[[0,1,2]];yield xy[[0,2,3]]
  circ=np.array(list(laminas()))
  xy,ix=np.unique(circ.reshape(-1,2).round(8),axis=0,return_inverse=True)
  ix=ix.reshape(-1,3)
  xs,us=local(xy).T
  b=np.clip(xs/dist,0.,1.)
  ground=t(xy)
  if col:alt=ground
  elif gr:alt=ground*(1.-b*b*(3-2*b))
  else:
   # Subida lineal y entrega progresiva al pavimento interior en el último cuarto de la rampa.
   top=np.where(b<.75,b,(.875-(1.-b)**2/.5))/.875
   alt=(1.-top)*t(pos(0,us))
  puntos=np.stack((xy[:,0],alt,xy[:,1]),-1)
  cara3d=puntos[ix]
  normal=np.cross(cara3d[:,1]-cara3d[:,0],cara3d[:,2]-cara3d[:,0])
  ix[normal[:,1]<0]=ix[normal[:,1]<0,::-1]
  assert np.min(np.abs(normal[:,1]))>.000001
  normal/=normal[:,1,None]
  pol=sh.polygons(xy[ix])
  figuras=sh.union_all(pol)
  assert abs(sh.area(figuras)-dist*w)<.00001
  assert abs(sh.area(pol).sum()-sh.area(figuras))<.000005
  assert sh.covered_by(figuras,cara.buffer(.00001))
  # Intersecar cada plano del OBJ con todas las caras de terreno afectadas. En cada recorte
  # las dos alturas son afines y la distancia vertical extrema se alcanza en un vértice.
  j1,j2=np.nonzero(sh.intersects(pol[:,None],suelo[None,:]))
  t0=np.asarray(sh.intersection(pol[j1],suelo[j2]))
  vv,cc=sh.get_coordinates(t0,return_index=True)
  I=j1[cc]
  va=cara3d[I,0,1]-((vv-cara3d[I,0,::2])*normal[I,::2]).sum(1)
  delta=va-t(vv)
  borde=abs(local(vv)[:,0])<.000002
  assert abs(delta[borde]).max()<.000003 and abs(np.ptp(local(vv[borde])[:,1])-w)<.000003
  assert delta.min()>-.000003
  if col:assert abs(delta).max()<.000003
  else:assert abs(alt[abs(xs-dist)<.000001]).max()<.0000001
  eje=normal[:,::2]@vec
  stats=dict(id=sitio,nombre=entrada['nombre'],lado=j,origen=entrada['centro'],hacia=vec.tolist(),lateral=der.tolist(),largo=dist,luz=w,
   desnivel=-float(entrada['centro'][1]),mayor=alto,extremos=entrada['jambas'],union=float(abs(delta[borde]).max()),holgura=float(delta.min()),
   paso=float(np.max(abs(eje))),cruz=float(np.max(abs(normal[:,::2]@der))),control=len(I))
  piezas.append(dict(**stats,puntos=puntos,caras=ix,huella=figuras))
 assert piezas[0]['huella'].intersection(piezas[1]['huella']).area<.00001
 if not col:assert piezas[0]['huella'].distance(piezas[1]['huella'])>1.24
 for obj in piezas:del obj['huella']
 return piezas
def generar(h):
 gu=guias();tabla=leer_fichas()
 r={}
 for id in [*VIEJOS,*NUEVOS]:
  d=tabla[id]
  q=exacto(d,gu[id],h)
  a=encaje(q,d,gu[id],h)
  print(id,[(v['largo'],round(v['paso']*100,2),round(v['holgura']*1000,4),len(v['caras'])) for v in a],flush=True)
  r[id]=dict(solar=q,extremos=a)
 return r
def describir(id):
 if id=='GR01':return 'Conservar los 7,20 m centrales planos. Cada transición ocupa 1,40 m, dentro de los 10 m de longitud total. Los 3,20 m de luz deben quedar libres. El indicador va en el margen lateral. Tras modelar el tablero, comprobar la rodadura en juego.'
 if id=='AL01':return 'Pasillo de terreno natural de 1,30 m. Las dos mitades de la guía reproducen el suelo. Dejar libres de cajas, patas y travesaños.'
 return 'Las dos transiciones se recogen dentro de la planta del edificio. Retraer el giro de las hojas hasta la parte plana. Conservar todo el ancho de paso y ajustar el zócalo a la pendiente.'
def dibujar_obj(id,ep):
 pts=[];caras=[];grupo=[]
 def anadir(p,c,n):
  grupo.append((len(caras),n))
  caras.extend(np.array(c,dtype=int)+len(pts))
  pts.extend(p)
 for j,v in enumerate(ep):
  anadir(v['puntos'],v['caras'],'Guia_'+id+'_'+str(j+1))
 if id=='GR01':
  l,r=ep
  p=l['puntos'];q=r['puntos']
  b=p[np.isclose(p[:,0],-3.6)];c=q[np.isclose(q[:,0],3.6)]
  b=b[np.argsort(b[:,2])];c=c[np.argsort(c[:,2])]
  assert np.array_equal(b[:,2],c[:,2]) and len(b)==5
  tr=[]
  for j in range(len(b)-1):tr.extend([[j,j+1,j+5],[j+5,j+1,j+6]])
  anadir(np.vstack((b,c)),tr,'Guia_GR01_Tabla')
 pts=np.array(pts);caras=np.array(caras)
 p,n=np.unique(np.round(pts,7),axis=0,return_inverse=True)
 f=n.ravel()[caras]
 vertices=['# Baltic / '+id+' / metros / Y arriba / frente -Z / referencia de contacto']
 for v in p:vertices.append('v %.7f %.7f %.7f'%tuple(v))
 grupos=dict(grupo)
 for i,c in enumerate(f):
  if i in grupos:vertices.append('g '+grupos[i])
  vertices.append('f %d %d %d'%tuple(c+1))
 b=('\n'.join(vertices)+'\n').encode()
 v1=np.array([[float(z)for z in l.split()[1:]]for l in b.decode().splitlines()if l.startswith('v ')])
 f1=np.array([[int(z)-1 for z in l.split()[1:]]for l in b.decode().splitlines()if l.startswith('f ')])
 assert np.allclose(v1,p,atol=1.e-7)and np.array_equal(f1,f)and np.min(f1)==0 and np.max(f1)==len(v1)-1
 v=v1[f1];nr=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
 assert nr[:,1].min()>1e-8
 return b,v1,f1
def rodadura(v,f,t):
 # Leer otra vez la superficie entregada a partir del OBJ. Barrer de oeste a este el ancho útil
 # y muestrear antes y después, con las coordenadas locales transformadas al WRP.
 sol=v[f];gt=sh.polygons(sol[:,:,::2])
 u=sh.union_all(gt)
 assert u.geom_type=='Polygon' and not len(u.interiors)and abs(u.area-32.)<.00001
 assert abs(sh.area(gt).sum()-32.)<.00001
 tri=sh.STRtree(gt)
 ex=np.linspace(-6.,6.,1201)
 lat=np.linspace(-1.6,1.6,65)
 pt=np.stack(np.meshgrid(ex,lat),-1)
 y=t(pt.reshape(-1,2)).reshape(pt.shape[:2]);m=y.copy()
 dentro=np.where(abs(pt[:,:,0])<=5.)
 ps=pt[dentro]
 j,k=tri.query(sh.points(ps),predicate='intersects')
 assert len(np.unique(j))==len(ps)
 n=np.cross(sol[:,1]-sol[:,0],sol[:,2]-sol[:,0])
 alt=sol[k,0,1]-((ps[j]-sol[k,0,::2])*n[k,::2]).sum(1)/n[k,1]
 indice=np.zeros(len(ps));indice[j]=alt
 assert abs(indice[j]-alt).max()<2.e-7
 m[dentro]=indice
 assert abs((m-y)[:,[100,1100]]).max()<1.e-6 and np.min(m-y)>-1.e-6
 assert abs(m[:,240:961]).max()<1.e-7
 pend=np.diff(m,axis=1)*100
 paso=np.max(abs(pend))
 inflexion=np.max(abs(np.diff(pend,axis=1)))
 ext=[float(np.ptp(m[j,100:1101])) for j in (15,49)]
 assert paso<.034 and inflexion<.011
 return dict(paso_x=.01,transversal=.05,lineas=len(lat),ancho=3.2,placa=7.2,pendiente=float(paso),cambio=float(inflexion),desnivel_ruedas=ext,
  union=float(abs((m-y)[:,[100,1100]]).max()),eje=ex[::5],firmes=[dict(z=lat[j],suelo=y[j,::5],guia=m[j,::5])for j in (0,15,32,49,64)])
def devolver(o):
 if isinstance(o,np.ndarray):return np.round(o,8).tolist()
 if isinstance(o,np.generic):return o.item()
 raise TypeError(str(type(o)))
def emitir(caja,web):
 wr,h=sistema(caja)
 sitio=OUT if web=='publico'else T/web
 r=generar(h)
 tabla=leer_fichas()
 info=dict(mundo=wr['wrp'],alturas=wr['alturas'],guias={})
 kit={}
 def fila(v):return ('%.3f'%v).replace('.',',')
 filas=[['Ref','Localidad','Edificio o pieza','Umbral','Ancho m','Recorrido m','Desnivel al centro cm','Desnivel máximo cm','Pendiente máx. %','Posición X local m','Posición Z local m','Cota Y local m','Apoyo 1 cm','Apoyo 2 cm','Sentido X','Sentido Z','Guía']]
 for id,val in r.items():
  q=val['solar'];ext=val['extremos']
  nom='Uniones/'+id+'.obj'
  txt,p,f=dibujar_obj(id,ext);kit[nom]=txt
  for v in ext:
   assert v['paso']<.10 and v['cruz']<.05 and v['union']<.000003
   x,y,z=v['origen']
   filas.append([id,q['ciudad'],q['titulo'],v['nombre'],*[fila(t)for t in (v['luz'],v['largo'],v['desnivel']*100,v['mayor']*100,v['paso']*100,x,z,y,*[100*u for u in v['extremos']],*v['hacia'])],nom])
  secciones=[]
  for u in ext:
   a={k:v for k,v in u.items()if k not in ('puntos','caras')}
   xi=np.linspace(0,u['largo'],101)
   pos=np.array(u['origen'])[::2]+xi[:,None]*np.array(u['hacia'])
   t,_,_=locales(tabla[id],h)
   y=t(pos)
   q0=u['puntos'][u['caras']]
   tr=sh.STRtree(sh.polygons(q0[:,:,::2]))
   # Interpolar la rasante central en el plano real de cada cara.
   j,np0=tr.query(sh.points(pos),predicate='dwithin',distance=.000001)
   assert len(set(j))==len(xi)
   vv=q0[np0];n=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0])
   alt=vv[:,0,1]-((pos[j]-vv[:,0,::2])*n[:,::2]).sum(1)/n[:,1]
   m=np.zeros(len(y));m[j]=alt
   assert abs(m[0]-y[0])<1e-6 and np.min(m-y)>-1.e-6
   a.update(suelo=y,guia=m)
   secciones.append(a)
  info['guias'][id]=dict(id=id,ciudad=q['ciudad'],titulo=q['titulo'],fase=q['fase'],ancho=q['ancho'],fondo=q['fondo'],xyz=q['origen'],
   notas=describir(id),pasos=secciones,ruta=nom,guia=code(txt),solar=q['guia'],vertices=p,caras=f)
  if id=='GR01':info['tabla']=rodadura(p,f,locales(tabla[id],h)[0])
 assert len(filas)==29 and len(kit)==14
 kit['Umbrales.csv']=hoja(filas)
 kit['Umbrales.json']=json.dumps(info,default=devolver,separators=(',',':'),ensure_ascii=False).encode()
 kit['Umbrales.html']=WEB.replace('TEXTO_BALTIC',kit['Umbrales.json'].decode()).encode()
 for name,b in kit.items():outdata(sitio/name,b)
 a=empaquetar_archivos(sitio/'Umbrales-Baltic.zip',kit)
 print('Umbrales',wr['wrp'],len(kit),a,flush=True)
 return a

from umbrales_n import WEB
if __name__=='__main__':emitir(*sys.argv[1:])
