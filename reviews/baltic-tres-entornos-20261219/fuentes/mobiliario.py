"""Útiles de modelado de los tres solares en sus propios ejes. X y fondo horizontales."""
from soleras import *
from carteleras import LIT,LISTA
from material_patio import COLORES,PIEZAS,pareja,PREFIJO,SUB
from fabrica import Mesh,Frame,normal,unit,cross,Z as UP,U,V
from albanil import tira,placa as ficha
from ornato import BANDAS,ETIQUETAS
from ajardinar import brote
from math import hypot,pi,sin,cos,radians,sqrt
CENTROS={'B01':np.array([-2.,-3.,1.85]),'U01':np.array([-3.,-.3,1.96]),'U02':np.array([-3.,-10.4,1.94])}
def ubicar_patio(k):
 v=MAT[k].copy()
 v[9:]+=CENTROS[k][[0,2,1]]@v[:9].reshape(3,3)
 return v.astype('<f4')
def uvletrero(tex):
 x,y,a,b=LIT[tex]
 return np.array([[x,b],[a,b],[a,y],[x,y]])/2048.
def laminas(k,p,i):
 v=np.roll(p,-1,axis=0)-p
 eje=unit(v[np.argmax((v*v).sum(1))]);gc=normal(p)
 perfil=cross(gc,eje);a=p-p.mean(0)
 t=a@eje;h=a@perfil
 lo,hi,L,H=LISTA[k]
 wl=min(2014./L,2013./max(np.ptp(t),.012))
 wy=min((hi-lo-14)/H,(hi-lo-14)/max(np.ptp(h),.012))
 f=(2013.-np.ptp(t)*wl)*.49
 u=1024+sin(.8981*i+.7)*f+t*wl
 v=(lo+hi)*.5+cos(7.352*i+.29)*(hi-lo-14-np.ptp(h)*wy)*.485+h*wy
 return np.stack((u,v),axis=1)/2048.
class Barrio(Mesh):
 def __init__(self,lod,k):
  super().__init__(lod);self.k=k;self.sitios={};self.anclajes=[]
 def face(self,points,tex,expected=None,uv=None,seed=None):
  if not tex:return
  p=np.asarray(points,float)
  idx=int(seed)if seed is not None else len(self.faces)
  if tex in LIT:
   material='oficios'
   if uv is None:uv=uvletrero(tex)
  elif tex in LISTA:
   material='oficios'
   if uv is None:uv=laminas(tex,p,idx)
  elif tex in COLORES:
   material=tex
   assert uv is not None,(tex,self.group)
  else:
   material='ornato'
   if uv is None:uv=ficha(tex)if tex in ETIQUETAS else tira(tex,p,idx)
  assert np.max(uv)<1.001 and np.min(uv)>-.001,(tex,uv)
  super().face(p,material,expected,uv)
 def sitio(self,n,x,y,g=0,cota=None):
  self.group=n
  if cota is None:cota=vivo(self.k,x,y)
  self.sitios[n]=[x,y,cota,g]
  a=radians(g)
  return Frame(self,[x,y,cota],np.array([cos(a),sin(a),0]))
 def info(self):
  return dict(nivel=self.lod,caras=len(self.faces),tris=sum(len(p)-2 for _,_,p,_ in self.faces),
   materiales=dict(Counter(k for _,k,_,_ in self.faces)),grupos=dict(Counter(g for g,*_ in self.faces)),
   colision=len(self.solids),sombras=len(self.shadows),suelo=len(self.road),anclajes=self.anclajes)
 def asentado(self,f,x,y,prof=.028):
  X,Y,Z=f.pt(x,y,0.)
  z=vivo(self.k,X,Y)
  self.anclajes.append(dict(grupo=self.group,xy=[X,Y],superficie=z,prof=prof))
  return z-Z-prof
def colocar_suelo(m):
 k=m.k
 for n in list(pav(k))+(['huella']if k=='U02'and m.lod<=2 else []):
  m.group='Suelo de '+n
  a,t,f,p,v=placa(n,m.lod)
  tierra=n=='huella'
  for b in t:
   m.face(a[b],'rodera'if tierra else'baldosa',UP,v[b])
   if not tierra:m.roadface(a[b],'ceramic_tiles_ext'if n=='foro' else 'concrete_ext')
  if tierra:continue
  m.group='Canto de '+n
  for i,j in f:
   u=a[i];w=a[j]
   m.face([u,w,w-.12*UP,u-.12*UP],'canto',cross(w-u,UP))
def perfil(f,x,y,paleta,trama,lados=10,cerrar=True):
 # Piel sin tapas de sección interior.
 a=np.arange(lados)*(2*pi/lados)
 planos=[f.p([[x+r*cos(b),y+r*sin(b),h]for b in a])for h,r in paleta]
 for j,((z,r),(h,q))in enumerate(pairwise(paleta)):
  k=trama[j]if isinstance(trama,(tuple,list))else trama
  for i,b in enumerate(a+pi/lados):
   d=(i+1)%lados;u,v=planos[j:j+2]
   f.m.face([u[i],u[d],v[d],v[i]],k,(h-z)*(f.u*cos(b)+f.v*sin(b))+UP*(r-q))
 if cerrar:
  for j,dir in ((0,-UP),(-1,UP)):
   k=trama[j]if isinstance(trama,(tuple,list))else trama
   for i in range(lados):f.m.face([planos[j][i],planos[j][(i+1)%lados],f.pt(x,y,paleta[j][0])],k,dir)
def arco_tubo(f,pts,radio,tex,lados=5,cerrado=False,up=UP):
 # Tubo a lo largo de un arco abierto o anillo. Transportar el eje para que no gire la costura.
 q=f.p(pts);w=np.roll(q,-1,axis=0)-np.roll(q,1,axis=0)
 if not cerrado:w[0]=q[1]-q[0];w[-1]=q[-1]-q[-2]
 a=up
 base=[]
 for e in w:
  e=unit(e)
  if abs(e@a)>.998:a=V if abs(e@V)<.97 else U
  u=unit(cross(e,a));v=unit(cross(u,e))
  a=v
  base.append([radio*(u*cos(t)+v*sin(t)) for t in np.arange(lados)*2*pi/lados])
 ring=np.array(base)+q[:,None]
 for i in range(len(q)if cerrado else len(q)-1):
  j=(i+1)%len(q)
  k=tex[i] if isinstance(tex,(tuple,list))else tex
  for l in range(lados):
   d=(l+1)%lados
   g=np.array([ring[i,l],ring[i,d],ring[j,d],ring[j,l]])
   fuera=g.mean(0)-(q[i]+q[j])*.5
   f.m.face(g,k,fuera,seed=i+17*l)
def caja_embalada(f,w,d,h,cartela=None,cruz=True,base='pino',s='tablilla'):
 m=f.m
 a=w/2;b=d/2
 g=m.lod
 f.box(-a,a,-b,b,0,h,base,'wood',True)
 if g<=2:
  for t in (0,pi):
   r=f.sub(a=t)
   for x in (-a+.052,a-.052):r.box(x-.046,x+.046,-b-.042,-b+.004,-.003,h+.002,s)
   for z in (.054,h-.054):r.box(-a+.098,a-.098,-b-.039,-b+.003,z-.046,z+.046,s)
   if cruz:r.beam((-a+.094,-b-.027,.087),(a-.097,-b-.027,h-.087),.029,.073,'tablilla',up=UP)
   if g==1:
    for x in (-a+.053,a-.053):
     for z in (.05,h-.05):r.tube((x,-b-.039,z),(x,-b-.048,z),.009,'negro',5)
  for t in (-1,1):
   f.box(-a-.016,a+.016,b*t-.047,b*t+.047,h+.002,h+.039,s)
   if g==1:
    for j in range(1,4):
     z=h*j/4
     f.box(a*t-.004,a*t+.004,-b,b,z-.004,z+.004,'negro')
 if cartela and g<=3:
  w0=min(w*.81,.82);h0=min(h*.55,w0*(LIT[cartela][3]-LIT[cartela][1])/(LIT[cartela][2]-LIT[cartela][0]))
  # Placa de chapa fijada al fleje o a la cara del cajón.
  f.box(-w0/2-.012,w0/2+.012,-b-.048,-b+.004,h*.54-h0/2-.012,h*.54+h0/2+.012,'herrumbre')
  f.panel(-w0/2,w0/2,h*.54-h0/2,h*.54+h0/2,-b-.051,cartela)
def letrero(f,w,h,top,tex,palo='negro',val=1,marco='herrumbre'):
 m=f.m;a=w/2;z=top-h
 for x in ([0]if val==1 else [-.4*w,.4*w]):
  l=m.asentado(f,x,.052,.09)
  f.box(x-.039,x+.039,.012,.09,l,top-.036,palo,'metalplate',True)
  if m.lod==1:f.box(x-.087,x+.087,-.036,.14,l+.021,l+.158,'canto')
 f.box(-a,a,-.041,.012,z,top,marco,'metalplate',True)
 f.panel(-a+.016,a-.016,z+.016,top-.016,-.046,tex)
 if m.lod<=2:
  for h1 in (z,top):f.box(-a-.006,a+.006,-.066,.018,h1-.009,h1+.009,marco)
  if m.lod==1:
   for x in (-a+.067,a-.067):
    for y in (z+.065,top-.065):f.tube((x,-.045,y),(x,-.052,y),.009,'goma',5)
