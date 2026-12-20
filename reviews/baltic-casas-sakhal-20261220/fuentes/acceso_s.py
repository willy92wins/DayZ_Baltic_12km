"""Medir el camino pisable desde cada calle usando el WRP ensamblado y los modelos de la instalación."""
from vivienda_s import *
from paquete_s import cargar_w
from trazar_s import dibujar
U,B=OBJ
RUTAS={U:[(.42,-11.6),(.4,-3.3),(.37,-1.51),(2.86,-1.50),(.38,-1.50),(-2.44,-1.51),(-4.085,-1.52),(-4.085,.45),(-4.085,2.15),(-4.085,4.7)],
 B:[(12.45,1.27),(7.85,1.39),(5.5,1.70),(1.60,1.70),(1.595,.4),(1.58,-1.49),(1.14,-2.14),(-1.66,-3.23)]}
def piso(l,q):
 p=np.asarray(q);r=p.reshape(-1,2);z=l.h(r);ts=l.suelo[l.suelo[:,:,1].max(1)<.47]
 if len(ts):
  a,b=r.min(0),r.max(0);t=ts[:,:,::2]
  for f in ts[((t.max(1)>=a)&(t.min(1)<=b)).all(1)]:
   o=f[0,::2];mx=f[1:,::2]-o
   if abs(np.linalg.det(mx))<1e-10:continue
   uv=(r-o)@np.linalg.inv(mx)
   hit=(uv.min(1)>=-1.e-6)&(uv.sum(1)<=1.000001)
   z[hit]=np.maximum(z[hit],f[0,1]+uv[hit]@(f[1:,1]-f[0,1]))
 return z.reshape(p.shape[:-1])

def holgura(c,g):
 objetos=[(z.distance(g),str(k))for k,z in {**c.vecinos,**c.proxies,**c.solid,**{'p'+str(p.i):p.en(1)for p in c.doors if p.humana}}.items() if not z.is_empty]
 plantas=[(g.distance(sh.Point(a))-r,str(u))for u,(a,r,n)in c.plantas.items()]
 return min(objetos),min(plantas)
def camino(c):
 r=RUTAS[c.uid];return r if c.uid==U else r+r[-2::-1]
def pies(c,xz):
 xz=np.asarray(xz);p=np.zeros(xz.shape[:-1]+(3,));p[...,::2]=xz;p[...,1]=piso(c,xz)
 return c.a3(p)
def prueba(c):
 anterior=Casa(c.uid,'prevpath');ruta=camino(c)
 assert c.moviles==list(range(1,5 if c.uid==U else 3))or sorted(c.moviles)==list(range(1,5 if c.uid==U else 3))
 assert len(c.doors)==len(c.moviles)+1
 assert all(p.humana==(p.i in c.moviles)for p in c.doors)
 assert not any(c.muros.intersects(g)for g in c.vecinos.values())
 edificio=c.muros.union(c.planta)
 assert not any(edificio.intersects(g)for g in c.vecinos.values())
 arbol=min((edificio.distance(sh.Point(a))-r,u)for u,(a,r,n)in c.plantas.items())
 terceros=min((edificio.distance(g),u)for u,g in c.vecinos.items() if not g.is_empty)
 assert min(terceros[0],arbol[0])>.2
 paso=sh.LineString(ruta)
 datos=[];golpes=[]
 for p in c.doors:
  if not p.humana:continue
  area=p.giro();libre=area.distance(c.muebles)
  assert libre>.05 and all(not area.intersects(g)for g in c.vecinos.values())
  assert p.en(1).distance(paso)>.46 and p.area.intersects(paso)
  assert not any(area.intersects(y.giro())for y in c.doors if y.humana and y.i!=p.i)
  # Las jambas tienen solapes pequeños en el propio ODOL. Acotar a los dos extremos.
  extremos=[sh.Point(p.pivote),sh.Point(2*np.array(p.area.centroid.coords[0])-p.pivote)]
  junta=area.intersection(c.muros)
  exterior=junta.difference(unir([v.buffer(.235)for v in extremos])).area
  print('Puerta',p.i,'mueble',round(libre,3),'jamba',round(junta.area,5),'exterior',round(exterior,5),flush=True)
  assert exterior<.0001 and junta.area<.014
  datos.append(dict(puerta=p.i,accion=c.a3(p.accion),altura=p.luz,mobiliario=libre,abierta=p.en(1).distance(paso),contacto_cerco_m2=junta.area,fuera_cerco_m2=exterior))
  golpes.append((p.i,p.area.intersection(paso).length))
 medidas=[];orden=[]
 for i,(a,b)in enumerate(zip(ruta[:-1],ruta[1:])):
  linea=sh.LineString([a,b])
  (d,n),(v,t)=holgura(c,linea)
  pts=np.linspace(a,b,math.ceil(linea.length/.02)+1);z=piso(c,pts);prev=piso(anterior,pts)
  escalon=float(abs(np.diff(z)).max())
  delta=float(np.max(abs(z-prev)))
  cruces=sorted((linea.project(p.area.intersection(linea).centroid),p.i)for p in c.doors if p.humana and p.area.intersects(linea))
  orden.extend(k for u,k in cruces)
  medidas.append(dict(indice=i+1,eje=linea.length,fijo=d,obstaculo=n,verde=v,planta=t,escalon=escalon,cambio_piso=delta,puertas=[k for u,k in cruces]))
  assert min(d,v)>.46 and escalon<.095,(i,d,v,n,t,escalon)
 esperado=[3,2,2,1,4]if c.uid==U else [1,2,2,1]
 assert orden==esperado,(c.uid,orden)
 resumen=dict(id=c.uid,lugar=c.d['localidad'],clase=c.d['clase'],referencia=c.n,origen=c.o,rotacion=c.r,apoyos=camino(c),pies=pies(c,ruta),recorrido=paso.length,orden=orden,puertas=datos,menor_holgura=min(min(m['fijo'],m['verde'])for m in medidas),mayor_peldaño=max(m['escalon']for m in medidas),cambio_piso=max(m['cambio_piso']for m in medidas),tramos=medidas,vecino=terceros,arbol=arbol,muebles=len(c.ref),muebles_antes=len(anterior.ref),sin_geometria=c.vacios,invalidacion_cerradas=golpes)
 print(resumen['lugar'],np.round([resumen[k]for k in ('recorrido','menor_holgura','mayor_peldaño','cambio_piso')],4),'vecinos',terceros,arbol,'pasos',orden,flush=True)
 return resumen
def medir(nativo):
 w=cargar_w(nativo);res=[]
 for uid in OBJ:
  c=Casa(uid,w=w).patio()
  res.append(prueba(c))
  outdata(T/f'concepto/paso-{uid}.svg',dibujar(c,13,[RUTAS[uid]]))
 assert sum(len(s['pies'])for s in res)==25
 save(T/nativo/'accesos.json',dict(mundo=code(w.buf),terreno=code(w.h.tobytes()),casas=res))
if __name__=='__main__':medir(sys.argv[1])
