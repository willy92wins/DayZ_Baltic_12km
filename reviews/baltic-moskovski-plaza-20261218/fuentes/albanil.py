"""Piezas originales del patio. Bastidores en la misma base que el modelo M01."""
from ornato import *
from fabrica import Frame,Mesh,normal,unit,cross,U,V,Z as UP,coords
from collections import Counter
import parque
def placa(k,invertida=False):
 x,y,b,d=ETIQUETAS[k]
 if invertida:x,b=b,x
 return A([(x,d),(b,d),(b,y),(x,y)])/2048.
def tira(k,p,sem):
 # Girar el hilo de la madera y de las piezas metálicas con el lado largo del polígono.
 v=np.roll(p,-1,axis=0)-p
 eje=unit(v[np.argmax((v*v).sum(1))]);vv=cross(normal(p),eje)
 t=(p-p.mean(0))@eje;h=(p-p.mean(0))@vv
 if k=='lamas' or k=='tablilla':
  ranura=(sem%3 if k=='lamas' else 3)
  u=512+1024*((sem//2)%2)+t*min(445.,984./max(np.ptp(t),.012))
  v=ranura*68+34+h*min(405.,56./max(np.ptp(h),.018))
  return np.stack((u,v),axis=1)/2048.
 lo,hi,L,H=BANDAS[k]
 wl=min(2014./L,2013./max(np.ptp(t),.02))
 wy=min((hi-lo-14)/H,(hi-lo-14)/max(np.ptp(h),.02))
 f=(2013.-np.ptp(t)*wl)*.49
 u=1024+sin(.8981*sem)*f+t*wl
 v=(lo+hi)*.5+cos(7.352*sem)*(hi-lo-14-np.ptp(h)*wy)*.485+h*wy
 return np.stack((u,v),axis=1)/2048.
class Barrio(Mesh):
 def __init__(self,lod,parte):
  super().__init__(lod);self.parte=parte
 def face(self,points,tex,expected=None,uv=None,seed=None):
  if not tex:return
  p=coords(points)
  material=tex if tex in ('brotes','lonja','ornato')else 'ornato'
  if uv is None:
   if tex in ETIQUETAS:uv=placa(tex)
   else:uv=tira(tex,p,int(seed)if seed is not None else len(self.faces))
  super().face(p,material,expected,uv)
 def info(self):
  return dict(nivel=self.lod,caras=len(self.faces),tris=sum(len(p)-2 for _,_,p,_ in self.faces),
   materiales=dict(Counter(k for _,k,_,_ in self.faces)),grupos=dict(Counter(g for g,*_ in self.faces)),
   colision=len(self.solids),sombras=len(self.shadows),suelo=len(self.road))
 def counts(self):return self.info()
 def en(self,pose,z=None):
  x,y,ang=pose[:3];t=math.radians(ang)
  return Frame(self,[x,y,cota(x,y)if z is None else z],A([cos(t),sin(t),0]))
def pieza_cil(f,x,y,perfil,tex,n=10,tapas=True):
 # Piel continua de revolución, UV cilíndrica sin tapas internas.
 ang=np.linspace(0,2*pi,n+1)
 pg=[f.p([[x+r*cos(a),y+r*sin(a),h]for a in ang]) for h,r in perfil]
 for j,((z,r),(b,w))in enumerate(pairwise(perfil)):
  k=tex[j]if isinstance(tex,(list,tuple))else tex
  lo,hi,L,H=BANDAS[k]
  u=ang*.5*(w+r)/L+.531
  d=min((hi-lo)*.5-6.,hypot(z-b,w-r)*(hi-lo-12)/H*.50)
  c0=(lo+hi)*.5
  for i,t in enumerate((ang[1:]+ang[:-1])*.5):
   q=pg[j];r0=pg[j+1]
   uv=np.array([(u[i],(c0+d)/2048),(u[i+1],(c0+d)/2048),(u[i+1],(c0-d)/2048),(u[i],(c0-d)/2048)])
   f.m.face([q[i],q[i+1],r0[i+1],r0[i]],k,(cos(t)*f.u+sin(t)*f.v)*(b-z)+UP*(r-w),uv)
 if tapas:
  for j,dir in [(0,-UP),(-1,UP)]:
   k=tex[j]if isinstance(tex,(list,tuple))else tex
   for a,b in pairwise(pg[j]):f.m.face([a,b,f.pt(x,y,perfil[j][0])],k,dir)
def solera(m):
 for k in PARTES[m.parte]:
  m.group='Pavimento '+k
  pts,f,edges,g=panel(k,m.lod)
  uv=np.array(papelUV(k,*pts[:,:2].T)).T/4096.
  assert uv.min()>0 and uv.max()<1
  ab=pts[f,:2].mean(1)
  calles=sh.contains_xy(planta()['rodada'],ab[:,0],ab[:,1])
  for j,t in enumerate(f):
   p=pts[t];m.face(p,'lonja',UP,uv[t])
   if m.lod==1:m.roadface(p,'asphalt_ext' if calles[j] else 'concrete_ext')
  # Faldón sólo al exterior. Las dos costuras entre piezas se comparten exactamente.
  m.group='Cantos '+k
  arcos=Counter((i,j)for e in f for i,j in zip(e,np.roll(e,-1)))
  for v,w in edges:
   a,b=pts[[v,w]] if arcos[v,w]else pts[[w,v]]
   if max(abs(a[0]+17.5),abs(b[0]+17.5))<.0001:continue
   if k=='lonja' and max(abs(a[1]+24.34),abs(b[1]+24.34))<.0001:continue
   if min(a[0],b[0])>18.45 and max(abs(a[1]-b[1]),min(abs(a[1]-6.1),abs(a[1]+5.84)))<.0001:continue
   m.face([a,b,b-UP*.173,a-UP*.173],'canto',cross(b-a,UP))
 if m.parte=='plazoleta':remate(m)
def remate(m):
 m.group='Tapajuntas · madera'
 pts,_,_,_=panel('lonja',m.lod)
 p=pts[np.abs(pts[:,1]+24.34)<.0001]
 p=p[np.argsort(p[:,0])]
 r=planta()['plataforma']
 # La chapa sigue todos los vértices del lado de piedra y los tres cambios de sección en la madera.
 assert abs(p[0,0]-r[0,0])<.135 and abs(p[-1,0]-r[-1,0])<.135
 xs=np.unique(np.r_[p[:,0],r[:,0]])
 xs=xs[np.r_[True,np.diff(xs)>.009]]
 borde=np.column_stack([xs,xs*0-24.34,np.interp(xs,p[:,0],p[:,2])])
 ab=np.column_stack([xs,np.interp(xs,r[:,0],r[:,1])-.025])
 nivel1=np.interp(xs,r[:,0],r[:,2])
 z=np.maximum(nivel1+.0041,rasante(ab)+.008)
 fin=np.c_[ab,z]
 # Reducir el ancho en los últimos centímetros. Nunca dejar el canto afilado al aire.
 fin[0,0]=r[0,0]-.023;fin[-1,0]=r[-1,0]+.023
 fin[0,2]=max(fin[0,2],float(rasante([fin[0,:2]])[0])+.008)
 def franja(p,q,k):
  for i in range(len(p)-1):
   a=np.array([p[i],q[i],q[i+1],p[i+1]])
   for ij in [[0,1,2],[0,2,3]]:
    t=a[ij]
    uv=np.column_stack((.08+(t[:,0]+5.5)/2.97,(452-(t[:,1]+24.34)*314)/2048))
    m.face(t,'ornato',UP,uv)
    m.roadface(t,'concrete_ext')
 a0=borde+(fin-borde)*.11+UP*.002
 a1=borde+(fin-borde)*.89+UP*.002
 for a,b in pairwise([borde,a0,a1,fin]):franja(a,b,'herrumbre')
 for c,d in ((0,-U),(-1,U)):
  a=borde[c];b=fin[c]
  m.face([a,b,b-UP*.06,a-UP*.06],'negro',d)
 for a,b in pairwise(fin):m.face([a,b,b-UP*.061,a-UP*.061],'negro',-V)
 if m.lod==1:
  for i in [1,3,6,9,len(xs)-2]:
   if i>=len(xs)-1:continue
   for t in (a0[i],a1[i]):
    m.tube(t-UP*.002,t+UP*.0034,.014,'negro',6)
# Accesorios apoyados exactamente sobre el plano triangular correspondiente.
def altura_modelo(k,ab,det=1):
 return nivel_local(k,det)(ab)
@lru_cache(16)
def nivel_local(k,det):
 pts,f,_,g=panel(k,det)
 tri=pts[f]
 centro=tri[:,:,:2].mean(1);tree=cKDTree(centro)
 def comprobar(ab):
  idx=tree.query(np.asarray(ab),k=min(62,len(tri)))[1]
  t=tri[idx];q=t[:,0];s=t[:,1]-q;u=t[:,2]-q
  x,y=(np.asarray(ab)-q[:,:2]).T
  de=s[:,0]*u[:,1]-u[:,0]*s[:,1]
  alpha=(x*u[:,1]-y*u[:,0])/de
  beta=(s[:,0]*y-s[:,1]*x)/de
  a=np.flatnonzero((alpha>=-.00001)&(beta>=-.00001)&(alpha+beta<=1.00001))
  if not len(a):return float(rasante([ab])[0])
  j=a[0]
  return q[j,2]+alpha[j]*s[j,2]+beta[j]*u[j,2]
 return comprobar
def clave(x,y):
 return 'calle'if x<-17.5 else 'fondo'if y>6.1 else 'costado'if y>-5.84 else 'lonja'
def nivel(x,y,det=1):
 return altura_modelo(clave(x,y),(x,y),det)
def rejas(m):
 if m.lod>1:return
 m.group='Sumideros y aros'
 for x,y,g in IMBORNALES:
  if clave(x,y) not in PARTES[m.parte]:continue
  t=math.radians(g);d=np.array([[cos(t),sin(t)],[-sin(t),cos(t)]])
  def barra(a,b,c,h):
   tt=A([[a,c],[b,c],[b,h],[a,h]])@d+[x,y]
   zz=np.array([nivel(*u) for u in tt])
   # Se asientan las barras a una fracción de centímetro por encima del dibujo de fundición.
   q=np.c_[tt,zz+.006]
   m.face(q[[0,1,2]],'herrumbre',UP);m.face(q[[0,2,3]],'herrumbre',UP)
   for i in range(4):
    p=q[i];u=q[(i+1)%4]
    m.face([p,u,u-UP*.014,p-UP*.014],'negro',cross(u-p,UP))
  for j in range(10):barra(-.235+j*.051,-.219+j*.051,-.141,.141)
  barra(-.258,.258,-.168,-.142);barra(-.258,.258,.142,.168)
  barra(-.286,-.258,-.168,.168);barra(.258,.286,-.168,.168)
