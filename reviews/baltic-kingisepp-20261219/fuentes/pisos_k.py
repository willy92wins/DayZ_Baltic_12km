"""Marcas de grava y aceras. Los cambios de plano se cortan sobre los triángulos reales de 6 m."""
from senda_k import *
from forma_k import Villa,UP
from fabrica import Mesh
from itertools import pairwise
from scipy.interpolate import CubicSpline
from despiece_k import implantar
RUTAS=tuple('C%02d'%j for j in range(1,9))
def baldosas(k):
 if k=='K01':
  return [
   [(-5.97,-9.285),(-5.97,-6.18),(-12.255,-6.18),(-12.255,-1.98),(-14.059,-1.98),(-14.059,-4.88),(-14.625,-4.88),(-14.625,-8.266),(-15.53,-8.266),(-15.53,-9.633),(-11.374,-9.633),(-11.374,-9.477),(-6.07,-9.477),(-6.07,-9.285)],
   [(5.28,-9.277),(8.362,-9.277),(8.362,-9.491),(13.083,-9.491),(13.083,-8.866),(14.351,-8.866),(14.351,-7.631),(13.818,-7.631),(13.818,-5.24),(12.98,-5.24),(12.98,-3.18),(12.026,-3.18),(12.026,-6.21),(5.28,-6.21)],
   [(-12.88,-16.643),(-12.88,-18.462),(-1.135,-18.462),(-1.135,-18.907),(.632,-18.907),(.632,-21.45),(7.47,-21.45),(7.47,-17.335),(12.684,-17.335),(12.684,-16.432),(.276,-16.432),(.276,-16.643)],
   [(-2.23,10.47),(1.975,10.47),(1.975,11.739),(1.631,11.739),(1.631,12.25),(-1.682,12.25),(-1.682,11.73),(-2.23,11.73)]]
 return [
   [(-11.951,5.905),(-10.897,5.905),(-10.897,7.823),(-4.627,7.823),(-4.627,5.912),(-1.728,5.912),(-1.728,8.953),(-6.567,8.953),(-6.567,9.341),(-10.995,9.341),(-10.995,8.722),(-11.99,8.722)],
   [(1.722,5.902),(12.136,5.902),(12.136,6.419),(13.16,6.419),(13.16,7.62),(9.312,7.62),(9.312,8.07),(3.8,8.07),(3.8,8.64),(1.722,8.64)]]
@lru_cache(None)
def suelo_metro(k):
 return sh.union_all([sh.Polygon(calle(k,pts))for pts in baldosas(k)])
def planos(pts):
 # El mapa interpola por la diagonal x+z constante. No se promedia la altura en cambios de pendiente.
 x,z,X,Z0=pts.bounds
 pp=[]
 for a in range(int(x//6)*6,int(X)+1,6):
  for b in range(int(z//6)*6,int(Z0)+1,6):
   t=[(a,b),(a+6,b),(a+6,b+6),(a,b+6)]
   pp.extend([sh.Polygon([t[j]for j in ix]) for ix in ((0,1,3),(1,2,3))])
 tr=sh.intersection(pp,pts)
 pol=sh.get_parts(tr)
 return pol[sh.area(pol)>1.e-7]
def losetas(m,k):
 for i,rec in enumerate(baldosas(k)):
  m.group='Losas de acceso '+str(i+1)
  g=sh.Polygon(calle(k,rec))
  assert g.is_valid
  if k=='K01':assert g.distance(huella('pavement'))>.020,(i,g.distance(huella('pavement')))
  else:assert g.distance(huella('rail'))>3.1
  partes=planos(g)
  tris=sh.get_parts(sh.constrained_delaunay_triangles(partes))
  assert abs(sh.area(tris).sum()-g.area)<.001
  a=sh.get_coordinates(tris).reshape(-1,4,2)[:,:3]
  q=taller(k,a)
  vv=np.concatenate([q,(cota(a)-POSE[k][2]+.025)[:,:,None]],axis=-1)
  for t in vv:
   Mesh.face(m,t,'acera',UP,t[:,:2]/[8.54,-8.54])
   m.roadface(t,'concrete_ext' if k=='K02'else'ceramic_tiles_ext')
  # Sección de 14 cm por debajo de rasante. Los quiebros se conservan en el canto.
  ring=np.array(rec+[rec[0]])
  e=sh.is_ccw(sh.LinearRing(ring))
  for u,v in pairwise(ring):
   b=np.linspace(u,v,max(2,int(math.ceil(np.linalg.norm(v-u)/.95))+1))
   z=altura_k(k,b)+.025
   for A,B in pairwise(np.c_[b,z]):
    n=np.cross(B-A,UP)
    m.face([A,B,B-.144*UP,A-.144*UP],'sillarK',n if e else -n)
@lru_cache(None)
def curva():
 pt=senda();s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pt,axis=0),axis=1))]
 return CubicSpline(s,pt),s[-1]
def inicio(k):
 f,l=curva()
 j=RUTAS.index(k)
 return l*j/len(RUTAS),l*(j+1)/len(RUTAS)
def pose_c(k):
 a,b=inicio(k);p=curva()[0]((a+b)*.5)
 return (p,0.,float(cota(p)))
def carretera(k,i):
 m=Villa(i,k)
 a,b=inicio(k);f,ma=curva()
 s=np.linspace(a,b,[39,27,17,11][i-1])
 c=f(s);n=f(s,1);u=np.stack([-n[:,1],n[:,0]],1)/np.linalg.norm(n,axis=1)[:,None]
 w=2.166+.184*np.sin(s*.279)+.11*np.sin(s*.082+1.6)+.202*np.cos(.36+s*.47)
 u*=w[:,None]
 ref=pose_c(k)
 m.group='Tierra y grava, sin colisión'
 filas=np.stack((c-u,c+u),axis=1)
 for j,(A,B)in enumerate(pairwise(filas)):
  pol=sh.Polygon([*A,*B[::-1]])
  assert pol.is_valid
  # Cada segmento conserva su proyección lateral y el desarrollo longitudinal.
  partes=planos(pol) if i<4 else [pol]
  vs=sh.get_parts(sh.constrained_delaunay_triangles(partes))
  q=sh.get_coordinates(vs).reshape(-1,4,2)[:,:3]
  cv=q.reshape(-1,2)
  av=c[j+1]-c[j]
  t=np.clip((cv-c[j])@av/np.dot(av,av),0,1)
  v1=u[j+1]-u[j]
  for _ in range(3):
   v=u[j]+t[:,None]*v1
   t=np.clip(((cv-c[j])[:,0]*v[:,1]-(cv-c[j])[:,1]*v[:,0])/(av[0]*v[:,1]-av[1]*v[:,0]),0,1)
  vert=cv-(c[j]+t[:,None]*av)
  v=u[j]+t[:,None]*v1
  b0=np.sum(vert*v,axis=1)/np.sum(v*v,axis=1)
  uv=np.stack([(s[j]+t*(s[j+1]-s[j]))/22.793,(b0+1.)*.5],1).reshape(-1,3,2)
  pt=np.stack([cv[:,0]-ref[0][0],cv[:,1]-ref[0][1],cota(cv)-ref[2]+.017],-1).reshape(-1,3,3)
  for v,qv in zip(pt,uv):
   if np.linalg.norm(np.cross(v[1]-v[0],v[2]-v[0]))<.000045:continue
   Mesh.face(m,v,'camino',UP,qv)
 return m
if __name__=='__main__':
 for k in KM:
  m=Villa(1,k);losetas(m,k)
  print(k,len(m.road),len(m.faces),suelo_metro(k).area)
 for k in RUTAS:print(k,[len(carretera(k,j).faces)for j in range(1,5)])
