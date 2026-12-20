"""Comprobación de espacio y perfiles de rueda. Geometría estática, sin simular suspensión."""
from rasantes import *
from catalogo import xyz
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
def posicion(geom):
 p=sh.get_coordinates(geom)
 return sh.LineString(p)
def rodaje(traza,paso=.05):
 d=distancia(traza)
 v=CubicSpline(d,traza,axis=0)
 ab=np.linspace(0,d[-1],1+int(np.ceil(d[-1]/paso)))
 t=v(ab,1);a=v(ab,2)
 mag=np.linalg.norm(t,axis=1)
 radio=mag**3/np.maximum(abs(t[:,0]*a[:,1]-a[:,0]*t[:,1]),1.e-10)
 t=t/mag[:,None]
 return v(ab),t,np.column_stack([t[:,1],-t[:,0]]),radio
def contorno(body,traza):
 p,t,n,r=rodaje(traza)
 w,h=body
 # Sobre adicional alrededor de los dos carrozados (accesorios, puertas y auxiliares).
 return np.stack([p+i*t*h+j*n*w for i,j in [(1,1),(1,-1),(-1,-1),(-1,1)]],axis=1),r
def taller():
 q=[]
 for k,h in [('sedan_02','d1e0508fd1661d88069c2cfa08337f8762928b7f0518e1c4102a3eb7a7b54289'),('offroadhatchback','db4280ee95a54952567c3b5eb0fab73ebdd06313abf8c34a52da32eeea98c9c8')]:
  m,f=modelo('dz/vehicles/wheeled/'+k+'/'+k+'.p3d')
  assert f==h
  pts=[vertices(l,np.array(xyz(m.model_info.bounding_center)))for l in [m.lods[0],nearlod(m,1.e13)]]
  v=np.vstack(pts)
  q.append(dict(nombre=k,sha=h,huella=np.ptp(v,axis=0)[[0,2]],cuerpo=np.max(abs(v),axis=0)[[0,2]]))
 return q
@lru_cache(1)
def medidas_carro():
 t=DAT/'coches.json'
 if not t.exists():save(t,taller())
 a=read(t)
 b=np.max([q['cuerpo']for q in a],axis=0)
 assert np.all(b<=[.904,2.201])
 return a,np.array([1.055,2.33])
def pasos():
 return {'paso':VIA,'calle_quiosco':GIRO}
def barridos():
 a,b=medidas_carro()
 return {k:sh.union_all(sh.polygons(contorno(b,tr)[0])).simplify(.006)for k,tr in pasos().items()}
def obstrucciones():
 d=inventario()
 return {str(i):q['geo']for i,q in d.items()if q['tipo'] not in ('calle','acera','vias') and not q['geo'].is_empty}
def espacio(ob,pr=True):
 salud={}
 for k,p in barridos().items():
  distancias=sorted((p.distance(v),ref)for ref,v in ob.items() if not v.is_empty)
  t=pasos()[k];q,tg,nn,radio=rodaje(t)
  inf=dict(radio=float(radio.min()),libre=distancias[:5],envolvente=medidas_carro()[1]*2)
  if pr:print(k,'m',round(inf['radio'],3),'margen',[(round(a,2),b)for a,b in distancias[:5]])
  salud[k]=inf
 return salud
def diseno():
 ob=obstrucciones()
 for i,a in enumerate((ABEDUL,JARDIN)):ob['tierra%d'%i]=oval(*a)
 for x,y,a,i in ESPERA:ob['banco%d'%i]=af.rotate(sh.box(x-1.11,y-.35,x+1.11,y+.35),a)
 for x,y,a,i in LUZ:ob['luz%d'%i]=sh.Point(x,y).buffer(.24)
 ob['correo']=sh.Point(BUZON[:2]).buffer(.39)
 return ob
def suelo_proj(t):
 xy=np.asarray(t).reshape((-1,2))
 z=rasante(xy)
 k=sh.contains_xy(planta()['losa'],xy[:,0],xy[:,1])
 z[k]=np.maximum(z[k],altura(xy[k]))
 return z
def perfiles(altura_local=suelo_proj):
 r={}
 for k,traza in pasos().items():
  p,t,n,r0=rodaje(traza,.04)
  u=np.vstack((p+n*.746,p-n*.746))
  z=altura_local(u).reshape((2,-1))
  dy=np.abs(np.diff(z,axis=1))
  imax=np.argmax(dy);loc=np.delete(u.reshape((2,-1,2)),-1,axis=1).reshape((-1,2))[imax]
  r[k]=dict(muestra_m=.04,salto_mm=float(1000*dy.max()),punto=loc,progreso=round(len(p)*.04,2),p99_mm=np.percentile(dy,99)*1000)
  print(k,'mm',np.round([dy.max()*1000,np.percentile(dy,99)*1000],2),'en',loc.round(2))
 return r
if __name__=='__main__':espacio(diseno());perfiles()
