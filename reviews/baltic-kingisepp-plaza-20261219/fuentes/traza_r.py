"""Firme y paseos en coordenadas de las dos parcelas. Recorte en las aristas del terreno real."""
import plaza as base
from anexos_k import *
from borde_calle_k import labio
from shapely import affinity
import asiento_r as apoyo
def puente(pts):
 return sh.Polygon(pts)
def arco(p):
 # Tramos lineales conservados en el borde de una pieza de acera rota.
 g=puente(p)
 assert g.is_valid
 return g
def forma_local(k,geom):
 return sh.set_coordinates(geom,calle(k,sh.get_coordinates(geom)))
def a_metros(k,geom):
 return sh.set_coordinates(geom,taller(k,sh.get_coordinates(geom)))
def portal(k):
 # x de apoyo, límites de la boca, z del umbral, y inferior y superior de la rampa.
 if k=='K01':return [
  (-13.885,-13.277,-10.65,-10.043,.078,-17.85,-19.314),
  (-10.043,-9.41,-7.72,-7.018,.184,-17.74,-19.214),
  (2.751,3.396,4.987,5.584,-.074,-21.722,-22.79)]
 return []
def labranza(k):
 for X,x,u,U,h,y,Y in portal(k):
  e=np.array([[X,y],[U,y],[U,Y],[X,Y]])
  yield sh.Polygon(e)
@lru_cache(None)
def manzanas(k):
 orig=[puente(a)for a in baldosas(k)]
 if k=='K01':
  # Orden de los límites tomado del escalón, curva de la carretera y postes.
  red=sh.LineString([(0,11.31),(1.72,11.27),(2.89,10.795),(3.36,9.847),(4.14,9.232),(5.292,8.982),(6.829,8.879),(7.412,8.94)])
  rev=sh.LineString([(-.64,11.185),(-2.693,11.25),(-3.384,10.649),(-3.922,9.426),(-5.4,8.91),(-7.614,8.882)])
  area=[
    arco([(-15.53,-9.633),(-14.691,-9.918),(-12.871,-9.891),(-10.92,-9.827),(-10.74,-9.757),(-8.235,-9.715),(-5.97,-9.666),(-5.97,-6.212),(-12.15,-6.212),(-12.23,-4.019),(-14.33,-4.019),(-14.671,-4.493),(-14.666,-4.923),(-15.225,-5.511),(-15.155,-6.687),(-15.689,-7.128),(-15.684,-8.859)]),
    arco([(5.28,-9.277),(8.362,-9.277),(10.235,-9.36),(13.012,-9.463),(14.826,-9.321),(15.503,-8.896),(15.498,-7.27),(15.146,-7.259),(15.1,-6.708),(14.57,-6.29),(13.248,-6.216),(13.22,-5.32),(12.715,-4.873),(12.04,-4.88),(12.024,-6.21),(5.28,-6.21)]),
    arco([(-15.87,-18.761),(-15.944,-17.827),(-15.43,-17.766),(-15.014,-16.936),(-14.62,-16.934),(-14.602,-16.516),(-13.978,-16.26),(-10.812,-16.128),(-7.744,-16.027),(-5.495,-15.954),(1.744,-16.161),(8.71,-16.157),(12.723,-16.302),(13.585,-16.731),(13.5,-17.365),(12.925,-17.682),(12.938,-17.957),(8.106,-18.085),(7.965,-20.47),(7.391,-20.432),(7.434,-21.984),(6.784,-22.017),(6.776,-22.553),(5.149,-22.59),(4.986,-22.775),(3.31,-22.774),(2.727,-22.631),(.75,-22.62),(.72,-21.272),(-.109,-21.247),(-.055,-19.396),(-.432,-19.022),(-2.14,-19.028),(-13.87,-19.321),(-14.209,-19.306),(-14.22,-18.876)]),
    red.buffer(.683,quad_segs=5),rev.buffer(.659,quad_segs=4),
    arco([(3.871,7.86),(6.825,7.65),(6.879,8.314),(7.392,8.416),(7.325,9.445),(4.044,9.828)]),
    arco([(-7.918,8.01),(-6.481,8.014),(-6.444,7.784),(-5.225,7.821),(-5.175,9.28),(-7.88,9.302)])]
  g=sh.union_all(orig+area+list(labranza(k)),grid_size=.0001)
  g=g.difference(sh.box(-1.966,6,1.966,10.47))
 else:
  # Playa de hormigón en el pie del muelle. Las rodadas entran por la franja central de grava.
  area=[
   arco([(-11.68,6.21),(-11.68,8.253),(-11.394,8.812),(-10.651,8.91),(-10.48,9.274),(-9.959,9.314),(-9.476,9.563),(-9.183,9.623),(-7.448,9.635),(-6.716,9.557),(-5.703,9.704),(-5.248,9.872),(-4.433,9.843),(-4.271,9.761),(-3.593,10.011),(-2.755,10.125),(-2.156,10.227),(-1.859,10.403),(-1.253,10.445),(-.766,10.328),(-.281,10.351),(.161,10.259),(.675,10.316),(1.145,10.181),(2.271,10.159),(2.703,10.054),(3.174,9.832),(3.922,9.767),(4.311,9.608),(4.514,9.386),(5.282,9.302),(6.296,9.343),(6.837,9.247),(7.409,9.029),(7.873,8.993),(8.459,8.826),(9.344,8.913),(9.643,8.828),(9.984,8.852),(10.34,8.693),(10.536,8.49),(11.642,8.414),(11.875,8.267),(12.291,8.289),(12.35,7.408),(11.79,6.16),(1.756,6.28),(1.717,9.133),(-1.714,9.133),(-1.734,6.28),(-4.009,6.281),(-4.349,8.134),(-11.127,8.103),(-11.3,6.195)]),
   arco([(-10.97,8.265),(-10.819,9.013),(-4.32,9.085),(-4.32,7.987),(-4.95,7.937),(-4.95,7.737),(-10.923,7.737)]),
   arco([(12.034,19.213),(12.18,18.547),(12.73,18.487),(12.943,17.963),(15.267,18.16),(15.267,18.6),(16.54,18.736),(16.429,19.75)]),
   arco([(-20.18,2.973),(-19.89,3.039),(-19.726,2.614),(-14.259,2.614),(-14.183,2.983),(-13.578,2.997),(-13.578,5.078),(-17.841,4.221),(-19.581,4.342),(-20.183,4.174)])]
  g=sh.union_all(orig+area,grid_size=.0001)
  g=apoyo.terraplen(g.difference(sh.box(-1.725,5.00,1.725,9.123)))
 # Cerrar únicamente las rendijas internas del dibujo.
 g=sh.union_all([sh.Polygon(a.exterior)for a in sh.get_parts(g) if a.area>.02])
 assert g.is_valid
 return g
@lru_cache(None)
def pavimento(k):
 g=manzanas(k)
 for q in labranza(k):g=g.difference(q)
 return g
def fundir(k,x,y):
 z=altura_k(k,[x,y])
 if sh.contains_xy(manzanas(k),x,y):
  z=z+(.025 if k=='K01' else float(apoyo.realce(np.array([x,y]),manzanas(k))))
  for X,a,b,U,h,lo,hi in portal(k):
   if X<=x<=U and hi<=y<=lo:
    return float(z+(h-z)*min((lo-y)/(lo-hi),(x-X)/(a-X),(U-x)/(U-b)))
 return float(z)
def adoquines(m):
 k=m.k
 t='ceramic_tiles_ext'if k=='K01'else 'concrete_ext'
 g=pavimento(k)
 ww=forma_local(k,g)
 dist=ww.distance(huella('pavement'if k=='K01'else 'rail'))
 assert dist>(.025 if k=='K01'else 3.1),dist
 shapes=planos(ww) if k=='K01' else np.concatenate([planos(forma_local(k,mz))for mz in apoyo.cintura(g)[:2]])
 tr=sh.get_parts(sh.constrained_delaunay_triangles(shapes))
 assert abs(sh.area(tr).sum()-g.area)<.002
 pts=sh.get_coordinates(tr).reshape(-1,4,2)[:,:3]
 xy=taller(k,pts)
 pt=np.dstack([xy,cota(pts)-POSE[k][2]+(.025 if k=='K01'else apoyo.realce(xy,g))])
 m.group='Losas de acceso · mercado'if k=='K01'else 'Contramuelle · planchas de hormigón'
 for p in pt:
  if np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))<.00027:continue
  if k=='K01':Mesh.face(m,p,'acera',UP,p[:,:2]/[8.54,-8.54])
  else:m.face(p,'muelleK',UP)
  m.roadface(p,t)
 if k=='K02':
  assert not portal(k)
  apoyo.pestana(m,pt,g)
  return
 # Canto de las losas de la plaza.
 for j,part in enumerate(sh.get_parts(manzanas(k))):
  ring=sh.get_coordinates(part.exterior)
  e=sh.is_ccw(part.exterior)
  for u,v in pairwise(ring):
   if np.linalg.norm(v-u)<.005:continue
   b=np.linspace(u,v,max(2,int(math.ceil(np.linalg.norm(v-u)/1.32))+1))
   z=altura_k(k,b)+.025
   for A,B in pairwise(np.c_[b,z]):
    n=np.cross(B-A,UP)
    m.face([A,B,B-.144*UP,A-.144*UP],'sillarK',n if e else -n)
 for i,(X,a,b,U,h,y,Y)in enumerate(portal(k)):
  z=float(altura_k(k,[a,y]))+.025
  r=np.array([[X,y,z],[U,y,z],[U,Y,z],[X,Y,z],[a,Y,h],[b,Y,h]])
  m.group='Vado de portal '+str(i+1)
  for ids in ((0,1,5),(0,5,4),(4,3,0),(1,2,5)):
   q=r[list(ids)]
   m.face(q,'muelleK',UP);m.roadface(q,'concrete_ext')
  # Cubrir el testero bajo el umbral incluso si la puerta está abierta.
  m.face([r[4],r[5],r[5]-[0,0,.39],r[4]-[0,0,.39]],'sillarK',-V)
def caminos(k):
 if k=='K03':return [([[-19.885,-10.185],[-19.472,-8.991],[-19.428,-6.34],[-19.881,-3.184],[-19.867,-1.082],[-19.584,-.178]],2.076)]
 return [
  ([[-23.66,-.153],[-25.941,.831],[-27.381,3.139],[-27.03,5.345],[-24.491,7.726],[-19.462,9.318],[-13.214,10.74],[-7.421,11.005],[-3.063,11.773],[-1.402,12.891],[-.575,14.692],[.031,17.3]],2.14),
  ([[23.57,-.171],[26.142,1.001],[27.318,3.111],[26.879,5.5],[24.48,7.739],[19.736,9.373],[14.07,10.844],[9.032,10.979],[5.071,11.345],[2.588,12.184],[.604,14.089],[.183,16.3]],2.03),
  ([[14.642,18.814],[14.983,16.3],[14.67,13.3],[13.828,11.019],[12.099,10.481]],1.78)]
def rodadas_r(m,k):
 # Preservar el centro de las losas. Desvanecer cada empalme sobre la huella teórica.
 for j,(pts,w)in enumerate(caminos(k)):
  p=np.array(pts);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
  cur=CubicSpline(s,p,bc_type='natural')
  t=np.linspace(0,s[-1],1+int(np.ceil(s[-1]/[.77,1.29,1.91,2.824][m.lod-1])))
  a=cur(t);n=cur(t,1)
  v=np.stack([-n[:,1],n[:,0]],1)/np.linalg.norm(n,axis=1)[:,None]
  w=w*(1.+.043*np.cos(t*1.12+j)+.046*np.sin(t*.711+.581))[:,None]
  if k=='K04'and j!=2:w*=1.-.328*np.clip((t[:,None]-s[-1]+4.3)/4.3,0.,1.)
  lado=w*v
  m.group='Grava · giro de reparto '+str(j)
  for i in range(len(t)-1):
   ring=np.array([a[i]-lado[i],a[i+1]-lado[i+1],a[i+1]+lado[i+1],a[i]+lado[i]])
   d=puente(ring)
   if not d.is_valid: d=d.buffer(0)
   if k=='K04' and d.bounds[3]>5.84:d=d.difference(apoyo.patio(manzanas(m.k)))
   if d.is_empty:continue
   ll=forma_local(m.k,d)
   qq=planos(ll)if m.lod<4 else [ll]
   tr=sh.get_parts(sh.constrained_delaunay_triangles(qq))
   if not len(tr):continue
   vw=sh.get_coordinates(tr).reshape(-1,4,2)[:,:3]; vvv=taller(m.k,vw)
   v0=a[i+1]-a[i];d0=lado[i];dd=lado[i+1]-d0
   A=vvv-a[i]
   num=A[:,:,0]*d0[1]-A[:,:,1]*d0[0]
   den=v0[0]*d0[1]-v0[1]*d0[0]
   u=np.clip(num/den,0,1)
   for _ in range(3):
    left=d0+dd*u[:,:,None]
    u=np.clip((A[:,:,0]*left[:,:,1]-A[:,:,1]*left[:,:,0])/(v0[0]*left[:,:,1]-v0[1]*left[:,:,0]),0,1)
   du=vvv-a[i]-u[:,:,None]*v0
   vlat=(du*left).sum(2)/(left*left).sum(2)
   uv=np.stack([(t[i]+u*(t[i+1]-t[i]))/22.793+j*.332+.089,(vlat+1.)*.5],-1)
   tris=np.dstack([vvv,cota(vw)-POSE[m.k][2]+.010+.0029*j])
   for v1,q in zip(tris,uv):
    if abs(cross(v1[1]-v1[0],v1[2]-v1[0])[2])<.00026:continue
    Mesh.face(m,v1,'camino',UP,q)
if __name__=='__main__':
 for k,j in ADIC.items():
  m=Villa(1,j);adoquines(m);rodadas_r(m,k)
  print(k,manzanas(j).area,len(m.faces),len(m.road),len(m.solids))
