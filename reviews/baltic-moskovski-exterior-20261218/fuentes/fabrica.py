"""Geometría paramétrica M01. Sistema local en metros, Z hacia arriba.
Las caras de autor miran hacia fuera. La exportación a DayZ cambia el eje vertical."""
import math,collections
import numpy as np
from math import sin,cos,pi,sqrt,hypot
A=np.asarray
def unit(a):
 m=math.sqrt(float(np.dot(a,a)))
 if m<1.e-9:raise ValueError(('dirección nula',a))
 return A(a)/m
def cross(a,b):
 x,y,z=a;u,v,w=b
 return np.array([y*w-z*v,z*u-x*w,x*v-y*u])
def normal(p):return unit(cross(p[1]-p[0],p[2]-p[0]))
def coords(p):return A(p,dtype=float)
Z=np.array([0.,0.,1.])
U=np.array([1.,0.,0.])
V=np.array([0.,1.,0.])
# Fracciones reales de los atlas en pixeles. La primera coordenada puede envolverse.
LAME={'piedra':(0,320,5.60,1.08),'marfil':(320,544,3.8,.74),'pino':(544,768,3.10,.55),
 'hierro':(768,896,2.52,.32),'roble':(896,1152,2.5,.4),'madera':(1152,1344,2.6,.6),
 'bronce':(1344,1440,1.60,.26),'carbon':(1440,1536,2.,.28),'ladrillo':(1536,1792,3.64,.7),
 'lino':(1792,1920,1.7,.32),'teja':(1920,2048,2.42,.39)}
OTRO={'zinc':(0,768,5.4,4.0),'boveda':(768,1280,6.,3.7),
 'losa':(1280,1792,5.12,2.56),'mosaico':(1792,1920,1.28,.25),'opaco':(1920,2048,1.65,.42)}
# Iconografía propia. Coordenadas de arriba hacia abajo. Margen interior para los mipmaps.
GRAF={'dial':(0,0,736,736),'hora':(736,0,1472,736),'horario':(1472,0,2048,736),
 'estacion':(0,736,2048,900),'taquilla':(0,900,740,1060),'nombre':(740,900,1600,1060),
 'numero':(1600,900,1880,1220),'m':(1880,900,2048,1060),'salida':(0,1060,800,1220),
 'and':(800,1060,1600,1220),'plaque':(1880,1060,2048,1220),'afiche':(0,1220,424,1812),
 'billete':(424,1220,854,1560),'hoja':(424,1560,854,2048),'puerta':(854,1220,1290,2048),
 'persiana':(1290,1220,1668,2048),'tablones':(1668,1220,2048,2048),'equipaje':(0,1812,424,2048)}
MAPAS=('revoco','vestibulo','dameros','molduras','cubierta',
 'carteles','oficio','alero','pabellon')
VIAS=('muelle','viajero')
SUPERFICIES=MAPAS+VIAS
ART={'yeso':(0,0,2048,672),'caseton':(0,672,2048,970),'cuarteron':(0,970,768,1428),'talla':(768,970,1544,1428),
     'rejilla':(1544,970,2048,1428),'telegrama':(0,1428,356,1952),'tarifa':(356,1428,704,1952),
     'tapa':(704,1428,1112,1664),'cuero':(1112,1428,1510,1664),'fichero':(704,1664,1510,2048),'libro':(1510,1428,1752,1742),
     'sello':(1752,1428,2048,1742),'billetes':(1510,1742,2048,1900),'placa':(1510,1900,2048,2048),'hueso':(0,1952,704,2048)}
def uvficha(tex):
 x,y,X,Y=ART[tex]
 return coords([(x+5,Y-5),(X-5,Y-5),(X-5,y+5),(x+5,y+5)])/2048.
def papel(pared,x,z):
 # Ocho paños orientados en coordenadas del edificio. 157 y 105 texeles por metro.
 return np.column_stack([(.5+(x+.0)/13.)*.5+(pared%2)*.5,((pared//2)+1-(z+.22)/9.77)*.25])
def muro(xyz,n):
 a,b,c=xyz.mean(0)
 if abs(n[1])>.9:
  if a>6.25:return None
  idx=(0 if b<0 else 1) if a>-6.21 else (5 if b<0 else 6)
  x=xyz[:,0]+(12.35 if idx in [5,6]else 0)
 else:
  if a>6.0:return None
  idx=2 if a>0 else 7 if a<-11 else 4 if a<-6.05 else 3
  x=xyz[:,1]-.175
 return papel(idx,x,xyz[:,2])
def atlas(k):
 if k in SUPERFICIES:return k
 if k in ART:return 'oficio'
 if k in GRAF:return 'carteles'
 if k in LAME:return 'molduras'
 if k in OTRO:return 'cubierta'
 if k in ('revoco','vestibulo','dameros','vidrio','calado'):return k
 raise KeyError(k)
def rectuv(key):
 x,y,X,Y=GRAF[key];g=5
 return np.array([[x+g,Y-g],[X-g,Y-g],[X-g,y+g],[x+g,y+g]])/2048.
def uvlocal(tex,p,n,seed=0):
 # La segunda coordenada va de la parte superior de la imagen a la inferior.
 k=int(np.abs(n).argmax());sgn=1 if n[k]>=0 else -1
 if k==2:x=p[:,0];h=p[:,1]*sgn
 elif k==1:x=p[:,0]*(-sgn);h=p[:,2]
 else:x=p[:,1]*sgn;h=p[:,2]
 w=float(np.ptp(x));hh=float(np.ptp(h))
 if tex in ART:return uvficha(tex)
 if tex in GRAF:
  if len(p)!=4:raise ValueError(tex)
  return rectuv(tex)
 if tex in ('revoco','vestibulo'):
  if tex=='revoco':
   tramo=h-8.89 if k!=2 and h.min()>=9.3 else h
   return np.column_stack([x/14.4+.5+seed,1-(tramo+.30)/10.80])
  a0=muro(p,n)
  if a0 is not None:return a0
  return papel(1,np.mod(x+5.9,11.8)-5.9,h)
 if tex=='dameros':return np.column_stack([.5+(p[:,0]+6.20)/26.56,.5-p[:,1]/13.28])
 if tex=='vidrio':return np.column_stack([x/2.54,(3-h)/2.54])
 a,b,wrap,span=(LAME if tex in LAME else OTRO)[tex]
 if tex in ('piedra','ladrillo')and k!=2:
  h=np.clip((h-h.min())/max(hh,span*.7),0,1)
  return np.column_stack([x/wrap+seed,(b-6-h*(b-a-12))/2048.])
 # Bandas repetibles a lo largo del eje mayor de una pieza.
 if hh>w*1.35 and tex not in ('zinc','losa','boveda'):
  x,h=h,-x;w,hh=hh,w
 amp=min((b-a-10)/max(hh,.0001),(b-a-10)/span)
 off=(a+b)*.5+((sin(float(p[0]@[5.,7.,3.])))*.4)*(b-a-10-hh*amp)
 return np.column_stack([x/wrap+seed,(off-(h-(h.min()+h.max())*.5)*amp)/2048.])
class Mesh:
 def __init__(self,lod):
  self.lod=lod
  self.group='Estructura'
  self.faces=[]
  self.bloques=[]
  self.macizos=[]
  self.solids=[]
  self.road=[]
  self.shadows=[]
  self.uvshift=0.
 def face(self,points,tex,expected=None,uv=None,seed=None):
  if not tex:return
  p=coords(points)
  if len(p)not in (3,4):raise ValueError(len(p))
  n=normal(p)
  if expected is not None and float(n@expected)<0:
   p=p[::-1];n=-n
   if uv is not None:uv=A(uv)[::-1]
  if uv is None:uv=uvlocal(tex,p,n,self.uvshift if seed is None else seed)
  if len(p)!=len(uv):raise ValueError((tex,p,uv))
  self.faces.append((self.group,tex,p,coords(uv)))
 def solid(self,p,faces,tex=None,phys=None,shade=False,seed=None):
  p=coords(p);c=p.mean(0)
  fs=[]
  if tex and len(p)==8 and all(len(set(np.round(v,6)))==2 for v in p.T):
   self.bloques.append((p.min(0),p.max(0)))
  for j,inds in enumerate(faces):
   ij=list(inds);q=p[ij]
   if normal(q)@(q[0]-c)<0:ij.reverse();q=q[::-1]
   fs.append(ij)
   if tex:
    self.face(q,tex[j]if isinstance(tex,(tuple,list))else tex,seed=seed)
  if self.lod==1 and tex and (not isinstance(tex,(tuple,list))or all(tex)):
   self.macizos.append((p,fs))
  if phys and self.lod==1:self.solids.append((self.group,phys,p,fs))
  if shade and self.lod==1:self.shadows.append((self.group,'',p,fs))
 def prism(self,ring,delta,tex=None,phys=None,shade=False,seed=None):
  p=coords(ring);n=len(p)
  if n>4:raise ValueError('máximo 4 lados en la base')
  self.solid(np.concatenate([p,p+delta]),[list(range(n)),list(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],tex,phys,shade,seed)
 def box(self,a,b,tex=None,phys=None,shade=False,seed=None):
  lo=np.minimum(a,b);hi=np.maximum(a,b)
  if np.min(hi-lo)<.00001:raise ValueError((lo,hi))
  x,y,z=lo;X,Y,H=hi
  self.prism([[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]],[0,0,H-z],tex,phys,shade,seed)
 def roadface(self,points,tex='ceramic_tiles_int'):
  if self.lod>1:return
  p=coords(points)
  if normal(p)[2]<0:p=p[::-1]
  self.road.append((self.group,tex,p))
 def beam(self,a,b,width,height,tex,up=Z,phys=None,ends=True,shade=False):
  p=coords(a);q=coords(b);d=unit(q-p)
  if abs(float(d@up))>.999:up=V if abs(d@V)<.999 else U
  u=unit(cross(d,up))*(width*.5);v=unit(cross(u,d))*(height*.5)
  ring=coords([p-u-v,p+u-v,p+u+v,p-u+v])
  self.prism(ring,q-p,tex if ends else [None,None,tex,tex,tex,tex],phys,shade)
 def tube(self,a,b,r,tex,n=8,r2=None,close=True,up=V):
  a=coords(a);b=coords(b);w=unit(b-a)
  if abs(w@up)>.95:up=Z if abs(w@Z)<.9 else U
  u=unit(cross(w,up));v=cross(w,u)
  r2=r if r2 is None else r2
  ring=coords([cos(t)*u+sin(t)*v for t in np.arange(n)*2*pi/n])
  low=a+ring*r;high=b+ring*r2
  for i in range(n):
   j=(i+1)%n
   uv=None
   if tex in LAME:
    a0,b0,wl,hl=LAME[tex]
    x0=i*2*pi*r/(n*wl);x1=(i+1)*2*pi*r/(n*wl)
    uv=[[x0,(b0-7)/2048],[x1,(b0-7)/2048],[x1,(a0+7)/2048],[x0,(a0+7)/2048]]
   self.face([low[i],low[j],high[j],high[i]],tex,ring[i],uv)
   if close:
    self.face([a,low[j],low[i]],tex,-w)
    self.face([b,high[i],high[j]],tex,w)
 def counts(self):
  return dict(nivel=self.lod,caras=len(self.faces),tris=sum(len(p)-2 for _,_,p,_ in self.faces),
   materiales=dict(collections.Counter(atlas(tex) for _,tex,_,_ in self.faces)),
   grupos=dict(collections.Counter(part for part,*_ in self.faces)),
   colision=len(self.solids),sombras=len(self.shadows),suelo=len(self.road))
 def bundle(self):
  def serial(pol):return [(g,k,np.round(v,6).tolist(),f)for g,k,v,f in pol]
  return dict(info=self.counts(),caras=[(g,k,np.round(v,6).tolist(),np.round(uv,7).tolist())for g,k,v,uv in self.faces],
   contacto=serial(self.solids),sombras=serial(self.shadows),suelo=[(g,t,p.round(6).tolist())for g,t,p in self.road])
class Frame:
 """Plano de fachada (u horizontal al mirar de frente, z vertical, v hacia dentro)."""
 def __init__(self,m,base=(0.,0.,0.),u=U):
  self.m=m
  self.o=coords(base)
  self.u=unit(coords(u))
  self.v=cross(Z,self.u)
  assert abs(self.u[2])<1e-6
 def pt(self,x,y,z):return self.o+x*self.u+y*self.v+z*Z
 def p(self,pts):
  v=coords(pts)
  return self.o+v@A([self.u,self.v,Z])
 def sub(self,x=0.,y=0.,z=0.,a=0.):
  return Frame(self.m,self.pt(x,y,z),self.u*cos(a)+self.v*sin(a))
 def face(self,pts,tex,side=-1,uv=None,seed=None):
  self.m.face(self.p(pts),tex,self.v*side if side else None,uv,seed)
 def panel(self,x,X,z,H,y,tex,side=-1,uv=None,seed=None):
  self.face([[x,y,z],[X,y,z],[X,y,H],[x,y,H]],tex,side,uv,seed)
 def box(self,x,X,y,Y,z,H,tex=None,phys=None,shadow=False,seed=None):
  if X<x:x,X=X,x
  if Y<y:y,Y=Y,y
  if H<z:z,H=H,z
  if min(X-x,Y-y,H-z)<.00001:raise ValueError((x,X,y,Y,z,H,tex,self.m.group))
  self.m.prism(self.p([[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]]),Z*(H-z),tex,phys,shadow,seed)
 def section(self,pts,y,Y,tex,phys=None,shade=False):
  self.m.prism(self.p([[x,y,z] for x,z in pts]),self.v*(Y-y),tex,phys,shade)
 def beam(self,a,b,width,height,tex,up=Z,phys=None,ends=True,shade=False):
  self.m.beam(self.pt(*a),self.pt(*b),width,height,tex,up,phys,ends,shade)
 def tube(self,a,b,r,tex,n=8,r2=None,close=True):
  self.m.tube(self.pt(*a),self.pt(*b),r,tex,n,r2,close,self.v)
 def ribbon(self,x,z,r,R,y,Y,tex,n=14,a=0,b=pi,edge=True,side=-1):
  """Banda de moldura con cara vista y canto interior y exterior. Evita caras internas."""
  t=np.linspace(a,b,n+1)
  def pt(i,k,h):return [x+cos(t[i])*k,h,z+sin(t[i])*k]
  for i in range(n):
   j=i+1
   def arco(esp):
    if tex not in LAME:return None
    h1,h2,wl,hl=LAME[tex];h0=(h1+h2)/2
    b0=(h2-h1-14.)*.5*min(1.,esp/hl)
    u0=(t[i]-t[0])*(r+R)*.5/wl;u1=(t[j]-t[0])*(r+R)*.5/wl
    return coords([[u0*2048,h0+b0],[u0*2048,h0-b0],[u1*2048,h0-b0],[u1*2048,h0+b0]])/2048.
   self.face([pt(i,r,y),pt(i,R,y),pt(j,R,y),pt(j,r,y)],tex,side,arco(R-r))
   if edge and abs(y-Y)>1.e-5:
    d=self.u*cos((t[i]+t[j])/2)+Z*sin((t[i]+t[j])/2)
    for k,f in [(R,1),(r,-1)]:
     uv=arco(abs(y-Y))
     self.m.face(self.p([pt(i,k,y),pt(j,k,y),pt(j,k,Y),pt(i,k,Y)]),tex,d*f,None if uv is None else uv[[0,3,2,1]])
 def circle(self,x,z,r,y,tex,n=20,side=-1,a=0.,b=2*pi):
  ang=np.linspace(a,b,n+1)
  for t,k in zip(ang,ang[1:]):
   q=np.array([[0,0],[cos(t),sin(t)],[cos(k),sin(k)]])
   uv=None
   if tex in GRAF:
    rect=rectuv(tex)
    uv=rect[0]+(q+1)*.5*(rect[2]-rect[0])
   self.face([[x+u*r,y,z+v*r]for u,v in q],tex,side,uv)
