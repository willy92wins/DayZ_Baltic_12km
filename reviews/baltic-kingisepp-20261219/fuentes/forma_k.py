"""Autoría en metros, z arriba. Objetos independientes de los edificios ya instalados."""
from kingisepp import E,read
from fabrica import Mesh,Frame,U,V,Z as UP,normal,cross,unit
from paleta_k import *
from revestir_k import muestra_vanilla,base_de,LIGA
from math import sin,cos,pi,sqrt,hypot,radians,atan2
from itertools import pairwise
from collections import Counter
import math
REP=read(E/'replanteo.json')
CEN={'K01':np.array([0.,.5,2.50]),'K02':np.array([0.,1.4,2.15])}
# Equivalentes métricos, nunca se estira la junta de ladrillo para llenar un hueco.
def plano(t,p,n,idx):
 mat,a,b,wrap,alto=BANDA[t];f=abs(n[2])>.68
 if mat=='ladrillo':
  u=p[:,0] if abs(n[1])>=abs(n[0])else p[:,1]+2.7
  if f:
   v=p[:,1];v=.5-(v-v.mean())/max(alto,np.ptp(v)*1.01)
  else:
   v=1-(p[:,2]+.025)/alto
   if v.min()<-.01 or v.max()>1.1:
    v=.50-(p[:,2]-p[:,2].mean())/max(alto,np.ptp(p[:,2])*1.03)
  u=u/wrap+.371+idx
 elif mat=='lonja':
  x,y=p[:,0],p[:,1]
  if not f and abs(n[0])>.68:x=y;y=p[:,2]
  elif not f:y=p[:,2]
  elif t=='zincK':y=np.sign(y.mean()+1.e-6)*y
  ancho=np.ptp(y)
  v=.5+(y-(y.min()+y.max())*.5)/max(ancho*1.005,alto)
  return banda_uv(t,x/wrap+.31+idx,v)
 else:
  if t in ('baldosaK','azulejoK','sillarK')and not f and abs(n[2])<.01:
   u=(p[:,0]if abs(n[1])>=abs(n[0])else p[:,1])/wrap+idx+.18
   v=-p[:,2];v=.5+(v-(v.min()+v.max())*.5)/max(alto,np.ptp(v)*1.005)
   return banda_uv(t,u,v)
  e=np.roll(p,-1,axis=0)-p
  if t in ('puertaK','lonaK')and abs(n[2])<.99:d=unit(cross(UP,n))
  elif t=='lonaK':d=U
  else:d=unit(e[int(np.argmax(np.sum(e*e,axis=1)))])
  v0=unit(cross(d,n))
  u=p@d/wrap+.157+idx
  v=p@v0
  vv=np.ptp(v)
  v=.5+(v-(v.min()+v.max())*.5)/max(alto,1.005*vv)
  v+=(1.-min(1.,vv/alto))*.391*sin(421.9*idx+float(p.mean(0)@[12.3,17.4,44.1]))
 return banda_uv(t,u,v)
class Villa(Mesh):
 def __init__(self,lod,k):
  super().__init__(lod)
  self.k=k;self.sitios={};self.anclajes=[];self.respaldo={}
 def face(self,points,tex,expected=None,uv=None,seed=None):
  if not tex:return
  p=np.asarray(points,float);n=normal(p)
  if tex in BANDA:
   mat=BANDA[tex][0]
   if uv is None:uv=plano(tex,p,n,self.uvshift if seed is None else seed)
  elif tex in GRAFICA or tex in MANCHA:
   mat='huellas'if tex in MANCHA else 'cartel'
   if uv is None:uv=rect(tex)
  elif tex=='vidrio':
   mat=tex
   if uv is None:uv=np.array([[0,1],[1,1],[1,0],[0,0]])[:len(p)]
  else:
   mat=tex
   assert uv is not None and tex in ('brotes','ornato','rodera','taller','lonja','ladrillo','cartel','huellas','devanado'),(tex,self.group)
  assert np.max(np.abs(uv))<40 and np.isfinite(uv).all(),(self.group,tex,p,uv)
  super().face(p,mat,expected,uv)
  g,k,v,u=self.faces[-1]
  if tex not in BANDA:return
  usar=muestra_vanilla(tex,v,normal(v),g,self.k,self.lod)
  if usar:
   key,q=usar
   assert k==base_de(key),(tex,g,k,key)
   self.respaldo[id(q)]=u
   self.faces[-1]=(g,key,v,q)
 def visual(self):
  return [(g,k,np.round(v,6).tolist(),np.round(uv,7).tolist(),np.round(self.respaldo[id(uv)],7).tolist()if k in LIGA else None)for g,k,v,uv in self.faces]
 def solid(self,p,faces,tex=None,phys=None,shade=False,seed=None):
  # El filtro de caras interiores también opera sobre los modelos lejanos. No se exportan colisiones extra.
  if self.lod>=2 and tex and (not isinstance(tex,(tuple,list))or all(tex)):
   self.lod,j=1,self.lod
   try:super().solid(p,faces,tex,None,False,seed)
   finally:self.lod=j
  else:super().solid(p,faces,tex,phys,shade,seed)
 def counts(self):
  return dict(nivel=self.lod,caras=len(self.faces),tris=sum(len(p)-2 for _,_,p,_ in self.faces),
   materiales=dict(Counter(k for _,k,_,_ in self.faces)),grupos=dict(Counter(g for g,*_ in self.faces)),
   colision=len(self.solids),sombras=len(self.shadows),suelo=len(self.road))
 def en(self,grupo,x=0.,y=0.,z=0.,g=0.):
  self.group=grupo
  return Frame(self,(x,y,z),[cos(radians(g)),sin(radians(g)),0])
def fachada(t,rev=None):return [None,None,t,t,rev or t,t]
def placa(f,x,y,z,w,h,t,marco='hierroK',esp=.054,phys=None):
 f.box(x-w*.5,x+w*.5,y,y+esp,z-h*.5,z+h*.5,[marco,marco,t,marco,marco,marco],phys)
def poster(f,x,y,z,w,h,t):f.panel(x-w*.5,x+w*.5,z-h*.5,z+h*.5,y,t)
def circulo(f,x,y,z,r,t,n=24):
 u=rect(t);c=u.mean(0)
 for a,b in pairwise(np.linspace(0,2*pi,n+1)):
  xy=np.array([[0.,0.],[cos(a),sin(a)],[cos(b),sin(b)]])
  f.face([[x+r*v,y,z+r*w]for v,w in xy],t,-1,c+xy*(u[2]-c))
def disco(f,x,y,z,r,t,borde='hierroK',n=20,an=.11):
 f.tube((x,y,z),(x,y+an,z),r,borde,n,close=False)
 circulo(f,x,y-.001,z,r*.944,t,n)
 f.circle(x,z,r,y+.0002,borde,n)
 f.circle(x,z,r,y+an,borde,n,1)
def redonda(f,x,y,z,w,h,t,rad=.24):
 h0=h*.5-rad;w0=w*.5-rad
 f.panel(x-w0,x+w0,z-.5*h,z+.5*h,y,t)
 for sg in (-1,1):
  x0=x+sg*w0
  f.panel(x0,x0+sg*rad,z-h0,z+h0,y,t)
  for dy in (-1,1):
   a=atan2(dy,sg)
   f.circle(x0,z+dy*h0,rad,y,t,5,-1,a-pi/4,a+pi/4)
def canto(f,pts,esp,tex,env=False):
 v=f.p(pts);n=normal(v);p=-n*esp
 f.m.prism(v,p,tex,None,env)
def arco_tubo(f,pts,r,t,n=7):
 for a,b in pairwise(pts):f.tube(a,b,r,t,n,close=False)
def viga(f,a,b,w,h,t,p=None,s=False):f.beam(a,b,w,h,t,phys=p,shade=s)
def losa(f,x,X,y,Y,z=0.,t='ceramic_tiles_int'):
 f.m.roadface(f.p([[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]]),t)
def linea(f,x,y,z,X,Y,Z,r,t):f.tube((x,y,z),(X,Y,Z),r,t,6,close=False)
def pernos(f,pts,y,r=.021,t='cobreK'):
 if f.m.lod!=1:return
 for x,z in pts:f.circle(x,z,r,y,t,6)
def rastro(f,x,z,y,w,h,t,der=False):
 if f.m.lod<=2:
  u=rect(t)
  f.panel(x-w/2,x+w/2,z,z+h,y,t,-1,u[[1,0,3,2]]if der else u)
def sombra(f,x,y,z,w,h,d=0.):
 if f.m.lod>2:return
 p=f.sub(x,y,z,d)
 f.m.face(p.p([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]]),'sombra',UP)
