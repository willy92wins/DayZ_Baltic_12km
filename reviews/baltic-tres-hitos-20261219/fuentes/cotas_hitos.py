"""Cotas locales en el enrejado triangulado de Baltic. Todos los centros en X, Z."""
from parcelario import *
from territorio import plano
import scipy.sparse as sparse
from scipy.sparse.linalg import spsolve
BASES={'B01':(5722.1,8136.5,8.35,3.8),'U01':(3030.68,8598.55,1.953,196.5),'U02':(3142.84,8813.45,8.874,90.68)}
# Contactos comprobados por separado sobre cada Roadway. La anchura se expresa entre jambas o extremos.
ENTRADAS={
 'B01':{'escala':(-10.61,-18,.81,-18),'este':(15.05,-6.57,16.3,-6.57),'rampa':(-14.71,-14.71,-14.71,-13.28)},
 'U01':{'mar':(-10.068,-10.36,-2.807,-10.36),'torre':(8.22,-10.36,11.1,-10.36),'patio':(4.23,10.36,7.93,10.36),'lateral':(-24.68,-1.02,-24.68,1.02)},
 'U02':{'sur':(-16.6,-1.33,-16.6,1.33),'norte':(16.6,-1.33,16.6,1.33),'trasera':(.185,7.9,2.815,7.9),'frente':(-3.25,-10.65,3.25,-10.65)}}
PROP={'B01':{'B-ed21','B-c4','B-cer29-0','B-cer29-1'}|{'B-cer28-'+str(i)for i in range(5)},'U01':{'U-cer38-0','U-cer38-1','U-a4','U-a12'},'U02':set()}
NIVEL={'B-cer27-4','Ba9-le','Ba9-to'}|{'Ba9-patiol-1-'+str(i)for i in range(3)}
NIVEL.update('P-cer46-'+str(i)for i in range(3))
PROP['B01'].update(s for s in NIVEL if s.startswith('B'))
PROP['U02'].update(s for s in NIVEL if s.startswith('P'))
@lru_cache(1)
def senda():return sh.LineString(plano()[2]['puntos']['P09']['plano'])
HEXAGON=np.array([[-6,0],[-6,6],[0,6],[6,0],[6,-6],[0,-6],[-6,0]])
def ubicar(k,pose=None):
 x,z,h,g=BASES[k] if pose is None else pose
 return situar([x,z],h,g)
def proyectar(p,m):return np.asarray(p)@np.reshape(m[:9],(3,3))[::2,::2]+m[9::2]
def linea(q,paso=.22):return sh.get_coordinates(sh.segmentize(q,paso))
def bordes(k,m):
 return {a:proyectar(np.linspace(b[:2],b[2:],41),m)for a,b in ENTRADAS[k].items()}
@lru_cache(1)
def fijo():
 p=REG.parents[1]/'datos/protecciones.npz'
 assert sha(p)=='b30ef7c3ca7371ef7e3a3258d8977307179343f07dc64e012d714470d08ad958'
 with np.load(p)as l:
  x=np.logical_or.reduce([l[s]for s in ('hum','situacion_agua','situacion_reserva','situacion_navegable','situacion_apoyos','litoral_wet','zonasv_agua','zonasv_orillas','zonas2_agua','situacion_tren','situacion_firme','zonas2_tren','zonas2_vial')])
 return x
def reticula(bounds,g=0):
 x,z,X,Z=bounds
 xx,zz=np.meshgrid(np.arange(int(np.floor((x-g)/6)),int(np.ceil((X+g)/6))+1),np.arange(int(np.floor((z-g)/6)),int(np.ceil((Z+g)/6))+1))
 return (2047-zz.ravel(),xx.ravel()),np.stack([xx.ravel(),zz.ravel()],-1)*6.
def toca_fijo(p,mascara=None):
 if mascara is None:mascara=fijo()
 ix,xy=reticula(p.bounds,5)
 a=xy[mascara[ix]]
 if not len(a):return False
 x,z=a.T
 return np.any(sh.intersects(sh.box(x-3,z-3,x+3,z+3),p)).item()
def interf(p,ids):
 x,z=p[:,0]/6,2047-p[:,1]/6
 j,i=np.floor(x).astype('i'),np.floor(z).astype('i');u=x-j;v=z-i
 ix=np.stack([ids[i,j],ids[i+1,j+1],ids[i+1,j],ids[i,j+1]],1)
 assert ix.min()>=0
 return ix,np.stack([1-np.maximum(u,v),np.minimum(u,v),np.maximum(v-u,0),np.maximum(u-v,0)],1)
def perimetro(k,m):
 p=casa(k,m)
 # Banda baja y puntos concretos del nivel de tránsito, excluyendo vuelos altos.
 v=sh.union_all([p['paso'],*[sh.LineString(q) for q in bordes(k,m).values()]])
 return v.convex_hull.buffer(.09)
def proteger(k,p,muebles=None):
 f=[]
 for r,o in calles(k).items():
  if r in PROP[k] or o['tipo']in TIPOS or o['vis'].distance(p)>45:continue
  t=o['tipo'];g=o['vis']
  # Conservar también el vuelo de escaleras y los vértices de las calzadas.
  margen=.5 if t in ('calle','tren','agua')else .08 if t in ('vivienda','negocio','taller','servicio','barca','carga','anexo')else .0
  f.append(g.convex_hull.buffer(margen))
 if k=='U02':f.extend([patio().buffer(.08),senda().buffer(1.25)])
 if muebles is not None:f.extend(muebles)
 return sh.union_all(f)
def rasar(k,m,verbose=False):
 p=perimetro(k,m)
 assert not toca_fijo(p),(k,'zona')
 ix,xy=reticula(p.bounds,44)
 ids=np.full(suelo().shape,-1,dtype='i')
 ids[ix]=np.arange(len(xy));a=suelo()[ix].astype(float)
 dist=sh.distance(sh.points(xy),p);ang=sh.polygons(xy[:,None,:]+HEXAGON)
 intocable=proteger(k,p)
 bloq=fijo()[ix]|sh.intersects(ang,intocable)
 if k=='U01':
  # Proteger toda la estrella de los nodos húmedos, y la zona de varada incluso con marea.
  hum=fijo()|(suelo()<=1.66)
  for dy,dx in [(0,0),(-1,0),(1,0),(0,1),(0,-1),(-1,1),(1,-1)]:bloq|=hum[ix[0]+dy,ix[1]+dx]
  bloq|=(a<=1.8)
 limite={'B01':22,'U01':14,'U02':32}[k]
 libres=np.flatnonzero((dist<limite)&~bloq)
 M=[];V=[];I=[]
 def cond(ind,pes,val,fac):
  n=len(ind);w=np.broadcast_to(fac,n)
  M.append(np.broadcast_to(pes,ind.shape)*w[:,None]);I.append(ind)
  V.append(w*np.broadcast_to(val,n))
 def plan(q,peso):
  ii,w=interf(q,ids);cond(ii,w,m[10]+.001,peso)
 # Resolver mínimos cuadrados de nivel y curvatura. Fuera del perímetro cerrado, tendencia de la ladera original.
 peso=.115 if k=='U02' else .18
 cond(ids[ix][:,None],1.,a,peso+np.minimum(dist/limite,1)**2*.54)
 cen=np.flatnonzero(dist<limite+9);y,x=ix[0][cen],ix[1][cen]
 for j,t in [(1,0),(0,1),(1,-1),(1,1)]:
  L=ids[y-j,x-t];B=ids[y+j,x+t]
  mult=1.85/(abs(t)+abs(j))
  assert np.all(L>=0) and np.all(B>=0)
  cond(np.c_[L,cen,B],[1.,-2.,1.],(a[L]+a[B]-2*a[cen])*np.clip(dist[cen]/limite,.03,1.),mult)
  cond(np.c_[L,cen],[1.,-1.],(a[L]-a[cen])*np.clip(dist[cen]/limite,.0,1.),mult*.27)
 plan(linea(p.exterior,.41),44)
 interiores=xy[dist==0]
 plan(interiores,89)
 for nm,r in bordes(k,m).items():
  plan(r,125.)
  ext=sh.LineString(r).buffer(.48)
  plan(linea(ext.exterior,.20),22)
 inicios=np.cumsum([0]+[len(z) for z in M[:-1]])
 filas=np.concatenate([np.repeat(ii+np.arange(len(w)),w.shape[1]) for ii,w in zip(inicios,M)])
 columnas=np.concatenate([j.ravel()for j in I])
 mat=sparse.coo_matrix((np.concatenate([w.ravel() for w in M]),(filas,columnas)),shape=(sum(map(len,M)),len(a))).tocsr()
 op=mat[:,libres];rhs=np.concatenate(V)-mat@a
 dx=spsolve(op.T@op,op.T@rhs)
 ter=suelo().copy();af=a.copy();af[libres]+=dx
 af[np.abs(af-a)<.0008]=a[np.abs(af-a)<.0008]
 ter[ix]=af;alter=np.flatnonzero(ter[ix]!=a)
 assert not np.any(bloq[alter])
 dif=ter[ix]-a
 assert np.all(ter[ix][alter]>1.65)
 # Huellas húmedas y terreno que soporta el giro del camión, vías o casas quedan exactamente intactos.
 inf=sh.union_all(ang[alter])
 assert intocable.disjoint(inf)
 gr=pendientes(ter,ix,alter)
 b=coords(ter,linea(p.exterior,.09))-m[10]
 esc={s:coords(ter,l)-m[10]for s,l in bordes(k,m).items()}
 if verbose:
  print(k,'nodos',len(alter),'tierra m',round(dif.min(),3),round(dif.max(),3),'pendiente',gr,'borde mm',np.round([1000*b.min(),1000*b.max()],2),'pies mm',{s:np.round([1000*t.min(),1000*t.max()],1).tolist()for s,t in esc.items()})
 return ter,inf,dict(nodos=len(alter),min=float(dif.min()),max=float(dif.max()),inclinacion=gr,perimetro=[b.min(),b.max()],arranques={s:[t.min(),t.max()]for s,t in esc.items()},distancia_otras_superficies=inf.distance(intocable))
def pendientes(t,ix,ids):
 i,j=ix[0][ids],ix[1][ids]
 p=[]
 for r in (suelo(),t):
  y=np.r_[i,i,i-1,i-1];x=np.r_[j,j-1,j-1,j]
  a,b,c,d=r[y,x],r[y,x+1],r[y+1,x+1],r[y+1,x]
  p.append(round(float(np.max(np.r_[np.hypot(a-b,c-b),np.hypot(a-d,c-d)])/6),5))
 return p
if __name__=='__main__':
 for k in IDS:rasar(k,ubicar(k),True)
