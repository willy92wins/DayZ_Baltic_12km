"""Anclaje por puerta y desnivel. Se conservan todos los vértices del terreno."""
from barrios_b import *
import calle_b as calle
from humedad_b import celdas,calidad
MED=read(T/'datos/tipos.json')
assert list(MED)==TIPOS
def proyeccion(a):
 a=np.radians(a);s=np.sin(a);c=np.cos(a)
 return np.stack((c,-s,s,c),axis=-1).reshape((-1,2,2))
def girar(r,p):return np.asarray(p)@r
def dist(v):return np.linalg.norm(v,axis=-1)
def unidad(v):return v/np.maximum(dist(v)[...,None],1.e-6)
def limites(k):
 tema=BARRIO[k]['tema']
 return dict(parque=(1.1,1.),costa=(1.17,1.3),bosque=(1.24,1.36),lago=(1.28,1.22),alto=(1.0,1.14),huerto=(1.14,1.22),tren=(.91,.92),cruce=(1.,.98),mercado=(.89,.94))[tema]
def bandas(s,t,lado=0,extra=False):
 """Origen, normal del camino, sentido local y retranqueo. Varios espesores de patio."""
 k=s.k;prefer=vias_para(k);tema=BARRIO[k]['tema'];of=MED[t]['ofrece']
 gen=np.random.default_rng(int(k[1:])*6031+int(t[1:])*211+(t[0]=='s')+int(extra)*107)
 arr=[]
 espacio,g=limites(k)
 for j,(n,v) in enumerate(s.vias):
  if n not in prefer or v.length<1.:continue
  # Tangente suavizada sobre varios metros para no heredar quiebros entre muestras.
  d=np.linspace(.13,v.length-.13,max(2,math.ceil(v.length/(.85 if extra==2 else 1.93 if extra else 3.27))))
  d=np.tile(d,(2 if not lado else 1)*(10 if extra==2 else 5 if extra else 3))
  z=sh.get_coordinates(sh.line_interpolate_point(v,d))
  a=sh.get_coordinates(sh.line_interpolate_point(v,np.maximum(0,d-5.8)))
  b=sh.get_coordinates(sh.line_interpolate_point(v,d+5.8))
  vector=unidad(b-a)
  sig=np.ones(len(d))*lado if lado else np.repeat([-1.,1.],len(d)//2)
  norm=vector[:,::-1]*[1.,-1.]*sig[:,None]
  azar=gen.uniform(-1,1,len(d))
  yaw=np.degrees(np.arctan2(-norm[:,0],-norm[:,1]))-of+(13. if extra==2 else 6.4 if n in ('pistas','caminos')else 4.7)*azar*g
  base=RETIRO[n];prof=np.resize(np.array([4.9,6.6,8.4,11.1,13.7,16.3,18.3,20.4,12.1,9.3]if extra==2 else[5.4,8.5,12.4,7.,10.]if extra else[5.,8.7,11.7]),len(d))
  salto=base+espacio*(prof+gen.uniform(-1.3,1.55,len(d)))
  # El punto de unión no coincide siempre con el centro de la puerta.
  ins=gen.uniform(-2.85,2.85,len(d));pos=z+norm*salto[:,None]+ins[:,None]*vector
  r=proyeccion(yaw)
  p=pos-girar(r,MED[t]['entrada'])
  dist0=dist(p-s.p)
  ok=(dist0<(130 if extra==2 else 105 if extra else 90))&(dist(vector)>.98)
  if k=='L0000':ok&=p[:,0]<2310
  if k=='L0104':ok&=p[:,0]>2547
  if k=='L0096':ok&=p[:,1]<9651
  if k=='L0164':ok&=p[:,1]>8911
  if k=='L0105':ok&=p[:,1]<11135
  if k=='L0318':ok&=p[:,0]>1266
  if k in HITOS:ok&=dist(p-HITOS[k])>23
  penal=prefer.index(n)*.91+np.abs(salto-base-7*espacio)*.29+np.abs(azar)*.35
  if tema=='tren'and k=='L2124':penal+=np.maximum(0,abs(p[:,1]-9070.)-30.)*.15
  arr.append(np.c_[p,yaw,z,norm,np.full(len(p),j),sig,salto,ins,penal,dist0][ok])
 return np.vstack(arr)if arr else np.empty((0,13))
def plano(t,l):
 """Sujetar el umbral al terreno, sin hundir el suelo interior ni dejar escalones suspendidos."""
 d=MED[t];p=l[:,:2];r=proyeccion(l[:,2])
 def alt(g):return cot(girar(r,g)+p[:,None,:],H)
 v=alt(d['area']);z=cot(p,H)
 e=np.array(d['peldaños']);e=e[e[:,2]<.03]
 j=alt(e[:,:2])
 # Las rampas y los descansillos pueden solapar la tierra. No así las habitaciones.
 pts=np.array(d['cotas']);pts=pts[pts[:,1]>=({'201':-.002,'103':.145,'107':.10}.get(t[1:],.045))]
 m=np.max(alt(pts[:,::2])-pts[:,1],axis=1)
 ng=np.array(d['soporte']);ng=ng[ng[:,1]<-.35]
 base=np.min(alt(ng[:,::2])-ng[:,1],axis=1)
 y=np.maximum(m+.019,.42*z+.58*np.mean(j,axis=1)+.003)
 rel=j-y[:,None]
 hundido=np.min(v,axis=1)-y
 dmin=m-y;dmax=np.max(v,axis=1)-y
 anclaje=base-y
 permitido=(v.min(1)>1.24)&(np.ptp(v,axis=1)<.64)&(abs(z-y)<.23)&(anclaje>.08)&(rel.min(1)>-.143)&(rel.max(1)<.14)&(hundido>-.43)&(dmax<.235)
 if t=='c108':
  # Zócalo de dos metros y rellano a 74 cm. El terreno del trasdós puede subir dentro del zócalo.
  permitido=(v.min(1)>1.24)&(np.ptp(v,axis=1)<.76)&(abs(z-y)<.24)&(anclaje>.08)&(rel.min(1)>-.143)&(rel.max(1)<.14)&(hundido>-.49)&(dmax<.37)
 if t=='s107':
  grieta=y+.14-alt([[3.93,-2.25]])[:,0]
  permitido&=(grieta<.155)&(grieta>.021)
 coste=abs(y-z)*14+np.ptp(v,axis=1)*9.+np.max(abs(rel),axis=1)*26.+np.maximum(0,1.74-v.min(1))*4.2
 return permitido,y,coste
def resguardo(s):
 fijos=list(celdas(s));pisos=list(fijos);firmes=calle.leer(s)
 for i,(tag,g)in s.fijos.items():
  b={'ribera':4.7,'fijo':4.8,'ferro':7.,'verde':.65,'calzada':2.8}[tag]
  n=N[s.row(i)['model']]
  if 'bridge'in n:b=11.
  if 'blt_vida'in n or '/hitos20/'in n:b=8.
  fijos.append(g.buffer(b,quad_segs=5))
  if i in firmes:
   bloqueo=sh.from_wkb(firmes[i]['bloqueo'])
   if not bloqueo.is_empty:pisos.append(bloqueo.buffer(.93))
  else:pisos.append(g.buffer(min(b,2.05)if tag!='verde'else .72,quad_segs=4))
 for tag,g in s.vias:
  fijos.append(g.buffer(RETIRO[tag]+(2.4 if tag in SEL[:4]else .85),quad_segs=5))
  if tag in ('playa','tren'):pisos.append(g.buffer(RETIRO[tag],quad_segs=4))
 # Conservar el acceso y el espacio del programa previsto en la propuesta.
 v=POB[s.k]
 fijos.append(sh.Point(v['p']).buffer({'Ciudad':14.,'Cabecera':11.,'Pueblo':7.,'Aldea':4.}[v['tipo']]))
 return [sh.STRtree(g)for g in (fijos,pisos)]
def invadir(a,b):
 hit=np.zeros(len(b),bool);hit[a.query(b,predicate='intersects')[0]]=True
 return hit
