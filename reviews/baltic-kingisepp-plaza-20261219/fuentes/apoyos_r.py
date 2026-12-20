"""Accesorios de parcela y desgaste. Las cotas de los detalles se leen del firme que los sostiene."""
from traza_r import *
import plaza as pk
from atlas_r import CAJAS,uv_de
from pasos_k import pisada
from paleta_k import MANCHA,rect
from forma_k import Frame,unit
class Solar(Villa):
 def face(self,points,tex,expected=None,uv=None,seed=None):
  if tex in CAJAS or tex=='barrio':
   Mesh.face(self,points,'barrio',expected,uv_de(tex)if uv is None else uv)
  else:super().face(points,tex,expected,uv,seed)
def punto(m,tag,x,y,g=0,dz=0.):
 f=m.en(tag,x,y,fundir(m.k,x,y)+dz,g)
 m.sitios[tag]=[x,y,float(f.o[2]),g]
 return f
def calce(f,x=0.,y=0.,enterrar=.032):
 p=f.pt(x,y,0.)
 return fundir(f.m.k,*p[:2])-p[2]-enterrar
def hierro(f,a,z,w,h,tab,marco='verdeK',esp=.062):
 f.box(a-w*.5,a+w*.5,-esp*.5,esp*.5,z-h*.5,z+h*.5,marco,None,True)
 if f.m.lod<=2:
  f.panel(a-w*.487,a+w*.487,z-h*.478,z+h*.478,-esp*.5-.004,tab)
def senal(m,tag,x,y,g,z,w,h,n,pares=True):
 f=punto(m,tag,x,y,g)
 for a in ((-w*.364,w*.364)if pares else (0.,)):
  f.box(a-.048,a+.048,.044,.138,calce(f,a,.095,.16),z+h*.41,'hierroK','iron',True)
  if m.lod<3:f.box(a-.122,a+.122,-.035,.205,calce(f,a,.095,.123),.138,'sillarK')
 hierro(f,0,z,w,h,n,esp=.091)
 if m.lod<3:
  f.box(-w*.531,w*.531,-.104,.137,z+h*.5,z+h*.5+.039,'colaK')
  for h1 in (z-.31*h,z+.31*h):f.box(-w*.482,w*.482,.129,.173,h1-.032,h1+.032,'colaK')
 f.box(-w*.5,w*.5,-.043,.044,z-h*.5,z+h*.5,None,'metalplate')
 return f
def tallo(m,x,y,h0,w,H,angulo,id,n=2):
 # Las 16 siluetas de la plaza de Moskovski son también parte del PBO padre.
 u=id%4*256;v=id//4*256
 uv=np.array([[u+3,v+252],[u+253,v+252],[u+253,v+4],[u+3,v+4]])/1024.
 for j in range(n):
  a=angulo+pi*j/n;w0=np.array([cos(a),sin(a),0])
  q=np.array([x,y,h0]);top=UP*H*(1.-.091*j)+w0*(.097*H*math.cos(id+j+angulo))
  top+=cross(UP,w0)*(.149*H*math.sin(1.25*j+id+.1*x))
  p=np.array([q-w0*w*.34,q+w0*w*.34,q+w0*w*.52+top,q-w0*w*.52+top])
  m.face(p,'brotes',None,uv)
  m.face(p[::-1],'brotes',None,uv[::-1])
def sembrar(m,fajas,seed):
 if m.lod>=3:return
 r=np.random.default_rng(seed)
 for i,(x,y,an,prof,a,c,H)in enumerate(fajas):
  m.group='Hierba nacida al abrigo '+str(i)
  for j in range(c):
   dx=r.uniform(-an*.5,an*.5);dy=prof*r.uniform(-.51,.51)
   X=x+dx*cos(a)-dy*sin(a);Y=y+dx*sin(a)+dy*cos(a)
   id=int(r.choice([0,1,1,2,2,3,7,9,12,13,14,15]))
   h=H*r.uniform(.58,1.28);g=r.uniform(0,pi)
   if m.lod>1 and j%4:continue
   if -9.875<Y<-6. and abs(X)<5.4 and m.k=='K01':continue
   # Cada mata nace en suelo expuesto. El borde de la tira inferior también queda en tierra.
   if sh.distance(sh.Point(X,Y),manzanas(m.k))<max(.04,.40*h):continue
   q=fundir(m.k,X,Y)
   tallo(m,X,Y,q-h*.102,h*1.14,h,g,id,2 if j%3==0 else 1)
def macetero(f,L=1.311,W=.672,H=.519,seed=6251):
 m=f.m
 a=L*.5;b=W*.5
 x,y,z=f.o
 p=min(calce(f,i,j,.026)for i in [-.67*a,.67*a]for j in [-b*.7,b*.7])
 f.box(-a+.104,a-.104,-b+.098,b-.098,p,.113,'sillarK',None,True)
 # Cuatro faldones inclinados de hormigón prefabricado, labio y tierra.
 if m.lod>2:
  f.box(-a,a,-b,b,.106,H,'sillarK')
  return
 for sg in (-1,1):
  f.section([(sg*(a-.13),.082),(sg*a,H),(sg*(a-.109),H),(sg*(a-.174),.112)],-b,b,'sillarK',None,True)
  q=f.p([[-a,sg*b,H],[a,sg*b,H],[a-.13,sg*(b-.117),.084],[-a+.13,sg*(b-.117),.084]])
  m.prism(q,-sg*.079*f.v,'sillarK',None,True)
  if m.lod==1:f.box(-a-.014,a+.014,sg*b-.057,sg*b+.047,H-.041,H+.015,'molduraK')
 f.box(-a+.106,a-.106,-b+.1,b-.1,.102,H-.085,'colaK')
 f.box(-a+.06,a-.06,-b+.057,b-.057,p,H,None,'concrete')
 r=np.random.default_rng(seed)
 for j in range(24 if m.lod==1 else 8):
  x1,y1,v=f.pt(r.uniform(-a+.147,a-.147),r.uniform(-b+.121,b-.121),H-.11)
  h=r.uniform(.162,.427)
  tallo(m,x1,y1,v,h*1.19,h,r.uniform(0,pi),int(r.choice([1,4,5,7,8,11,12,13,14])),2 if j%2==0 else 1)
@lru_cache(1)
def anden():
 with np.load(DAT/'rail.npz')as f:
  a=f['19399463_paso']
 a[:,:,:2]=taller('K02',a[:,:,:2]);a[:,:,2]-=POSE['K02'][2]
 return a[a[:,:,2].max(1)>-.3]
def nivel_muelle(x,y):
 h=pisada(anden(),np.array([[x,y]]))[0]
 assert -.078<h<.08,(x,y,h)
 return float(h)
@lru_cache(None)
def pasos_viejos(k):
 key=k+'_paso'
 with np.load(pk.CALLE/'caras.npz')as f:t=f[key]
 t[:,:,:2]=taller(k,t[:,:,:2]);t[:,:,2]-=POSE[k][2]
 return t
def superficies_r(m,modo):
 if modo=='anden':return anden()
 if modo=='rampa':return pasos_viejos(m.k)
 if modo=='baldosa':return m.pisos
 raise ValueError(modo)
def huella_en(m,modo,n,x,y,l,a,g=0.,eps=.008,lejos=2):
 if m.lod>lejos:return
 m.group='Uso diario · '+modo
 r=rot(g);p=np.array([x,y])
 ring=(np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*[l*.5,a*.5])@r+p
 d=sh.Polygon(ring)
 uu=uv_de(n)if n in CAJAS else rect(n)
 def capa(t):
  uv=((t[:,:2]-p)@r.T)/[l,a]+.5
  vv=uu[:1]+(uu[2]-uu[0])*uv
  Mesh.face(m,t+UP*eps,'barrio'if n in CAJAS else 'huellas',UP,vv)
 if modo=='tierra':
  if m.k=='K02':d=d.difference(apoyo.patio(manzanas(m.k)))
  if d.is_empty:return
  s=forma_local(m.k,d)
  v=sh.get_parts(sh.constrained_delaunay_triangles(planos(s)))
  if not len(v):return
  q=sh.get_coordinates(v).reshape(-1,4,2)[:,:3]
  for t in np.dstack([taller(m.k,q),cota(q)-POSE[m.k][2]]):
   if abs(cross(t[1]-t[0],t[2]-t[0])[2])>.00021:capa(t)
  return
 tri=superficies_r(m,modo)
 xy=tri[:,:,:2]
 ok=(xy.max(1)>=ring.min(0)).all(1)&(xy.min(1)<=ring.max(0)).all(1)
 for q in tri[ok]:
  pol=sh.Polygon(q[:,:2])
  if pol.area<.000045:continue
  cut=pol.intersection(d)
  if cut.area<.00024:continue
  v=sh.get_parts(sh.constrained_delaunay_triangles(cut))
  if not len(v):continue
  cors=sh.get_coordinates(v).reshape(-1,4,2)[:,:3]
  b=np.linalg.solve(np.c_[q[:,:2],np.ones(3)],q[:,2])
  for c in cors:
   if abs(np.linalg.det(c[1:,:2]-c[0,:2]))<.00032:continue
   capa(np.c_[c,c@b[:2]+b[2]])
def rejilla(f,w=.76,a=.38):
 m=f.m
 if m.lod>2:return
 p=f.p([[-w/2,-a/2,.006],[w/2,-a/2,.006],[w/2,a/2,.006],[-w/2,a/2,.006]])
 m.face(p,'grafitoK',UP)
 if m.lod!=1:return
 f.box(-w/2,w/2,-a/2,-a/2+.033,.002,.013,'cobreK')
 f.box(-w/2,w/2,a/2-.033,a/2,.002,.013,'aceroK')
 for x in np.linspace(-w/2+.026,w/2-.026,12):
  q=f.p([[x-.016,-a/2,.012],[x+.017,-a/2,.012],[x+.017,a/2,.012],[x-.016,a/2,.012]])
  m.face(q,'aceroK',UP)
