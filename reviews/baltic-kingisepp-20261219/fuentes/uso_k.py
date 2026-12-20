"""Desgaste específico de esquinas, apoyos y trayectorias. No invade Geometry ni Roadway."""
from forma_k import *
def encimera(f,x,X,y,Y,h,H,t):
 if f.m.lod!=1:
  f.box(x,X,y,Y,h,H,t,None,True);return
 f.box(x,X,y,Y,h,H,None,None,True)
 # Frente cerámico con canto de 14 mm y relieve esmaltado. Testas en la junta.
 a=.014
 for side,r in [(-1,y),(1,Y)]:
  f.face([(x,r,h),(X,r,h),(X,r,H-a),(x,r,H-a)],t,side)
  f.m.face(f.p([(x,r,H-a),(X,r,H-a),(X,r-a*side,H),(x,r-a*side,H)]),'huesoK',UP)
 for side,u in [(-1,x),(1,X)]:
  for m in [[(y,h),(Y,h),(Y,H-a),(y,H-a)],[(y,H-a),(Y,H-a),(Y-a,H),(y+a,H)]]:
   f.m.face(f.p([(u,r,z)for r,z in m]),t,side*f.u)
 for v,z,n in [(0,h,-UP),(a,H,UP)]:
  p=f.p([(x,y+v,z),(X,y+v,z),(X,Y-v,z),(x,Y-v,z)])
  f.m.face(p,t,n)
def rozamiento(m):
 if m.lod>2:return
 mk=m.k=='K01'
 f=m.en('Desgaste a ras de suelo')
 def suelo(u,v,an,prof,mat,ang,z=.0033):
  b=f.sub(u,v,z,ang)
  m.face(b.p([[-an,-prof,0],[an,-prof,0],[an,prof,0],[-an,prof,0]]),mat,UP)
 # Rastro acumulado justo en el linde, con cortes delante de cada puerta.
 for lado in (-1,1):
  Y=5.86 if mk else 3.91
  pares=[(-11.74,-1.59),(1.59,11.74)]if mk or lado>0 else[(-11.69,-6.47),(-3.16,3.16),(6.47,11.69)]
  if not mk and lado==1:pares=[(-11.68,-8.13),(-6.19,-1.61),(1.61,11.68)]
  for a,b in pares:
   n=1+int((b-a)/3.)
   for i in range(n):
    x=a+(b-a)*(i+.5)/n
    t=.23+.089*sin(473.7*x)
    suelo(x,lado*(Y-t+.03),(b-a)*.5/n,t,'humedad',0 if lado==1 else pi)
  for j in range(3):
   u=lado*(3.52+2.35*j)
   if not mk:suelo(u,1.116*lado,.851,.456,'salitre',j*5+.43,.0028)
 if not mk:
  for x in [-8.18,-4.05,.13,4.31,8.35]:
   p=np.array([[x-.006,-4.17,.0019],[x+.009,-4.17,.0019],[x+.009,4.18,.0019],[x-.006,4.18,.0019]])
   m.face(p,'colaK',UP)
  for y in [-1.908,2.127]:
   m.face([[-11.99,y-.006,.0024],[11.99,y-.006,.0024],[11.99,y+.006,.0024],[-11.99,y+.006,.0024]],'colaK',UP)
 else:
  for y in (-5.35,5.431):suelo(.3,y,.972,.643,'rotoK',y*.83,.002)
 if m.lod==1:
  # Pintura desprendida, hojas arrastradas y restos de junta en los bordes de trabajo.
  r=np.random.default_rng(10851+int(mk))
  puntos=[(-9.45,-1.97),(3.69,1.93),(-10.02,3.71),(3.93,5.73),(-3.76,-5.698)]if mk else[(-8.04,-3.39),(11.64,1.63),(2.87,-3.81),(-9.47,2.28),(-1.73,3.17),(7.81,-2.16)]
  for i,(x,y) in enumerate(puntos):
   for j in range(14):
    u=x+r.uniform(-.39,.38);v=y+r.uniform(-.41,.4)
    t=f.sub(u,v,.0029,r.uniform(-pi,pi))
    w=r.uniform(.018,.087);b=w*r.uniform(.29,.83)
    h=r.uniform(.004,.012)
    col=['huesoK','cobreK','colaK','senialK','verdeK'][(i+j*3)%5]
    m.face(t.p([[-w,-b,.0],[w,-b*.421,.001],[w*.67,b*.39,h],[-w*.57,b,.001]]),col,UP)
    if j%3==0:m.face(t.p([[-w*.57,b,.001],[w*.67,b*.39,h],[w,.69*b,.002]]),col,UP)
