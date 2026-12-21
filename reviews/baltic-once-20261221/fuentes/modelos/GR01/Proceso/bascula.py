"""Geometría en metros, ejes Blender. Una pieza agrupa sus caras visibles y su colisión."""
from math import sin,cos,pi
import numpy as np
from materia import roles
unit=lambda v:v/np.linalg.norm(v)
def build(level=1):
 pieces=[];road=[]
 def mesh(n,k,v,f,phys=False,detail=4,uv=None):
  if level>detail:return
  v=np.asarray(v,float); f=list(map(tuple,f))
  pieces.append((n,k,v,f,phys,uv))
 def prism(n,k,q,d,phys=False,detail=4):
  q=np.asarray(q,float);d=np.array(d,float);l=len(q)
  if np.dot(np.cross(q[1]-q[0],q[2]-q[0]),d)<0:q=q[::-1]
  f=[list(reversed(range(l))),list(range(l,2*l))]+[[i,(i+1)%l,(i+1)%l+l,i+l] for i in range(l)]
  mesh(n,k,np.vstack((q,q+d)),f,phys,detail)
 def box(n,k,x,X,y,Y,z,Z,phys=False,detail=4):
  assert X>x and Y>y and Z>z,(n,x,X,y,Y,z,Z)
  prism(n,k,[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z)],(0,0,Z-z),phys,detail)
 def beam(n,k,a,b,w,h=None,phys=False,detail=4,sides=4):
  a,b=np.array(a),np.array(b);d=b-a;t=unit(d);e=unit(np.cross(t,[0,0,1] if abs(t[2])<.9 else [0,1,0]));v=np.cross(t,e);h=h or w
  if sides==4:q=[a+e*w*i/2+v*h*j/2 for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  else:q=[a+w/2*cos(i*2*pi/sides)*e+h/2*sin(i*2*pi/sides)*v for i in range(sides)]
  # Caps of round members need triangles in MLOD.
  prism(n,k,q,d,phys,detail)
 # Las dos cuñas siguen la triangulación medida en la ficha.
 import json
 from pathlib import Path
 info=json.loads((Path(__file__).parent/'cunas.json').read_text(encoding='utf-8-sig'))
 vs=np.asarray(info['v'])[:,[0,2,1]]
 def surface(n,k,pts):
  if np.cross(pts[1]-pts[0],pts[2]-pts[0])[2]<0:pts=pts[::-1]
  mesh(n,k,pts,[range(len(pts))]);road.append(pts)
 for f in info['f']:
  if abs(vs[f,0].mean())>3.6:surface('Cuña de llegada','tablero',vs[f])
 for lo,hi in zip([-1.6,-.85,0,.85],[-.85,0,.85,1.6]):
  surface('Tablero pesado','tablero',np.array([[-3.6,lo,0],[3.6,lo,0],[3.6,hi,0],[-3.6,hi,0]]))
 # The outer footplates and timber ends sit beside or below the running face.
 for side in (-1,1):
  y=side*1.656
  box('Zuncho longitudinal','estria',-3.6,3.6,y-.056,y+.056,-.045,-.002)
  box('Alma bajo el zuncho','hierro',-3.6,3.6,y-.010,y+.010,-.115,-.045)
  for x in np.linspace(-3.39,3.39,11):
   box('Testa de traviesa','madera',x-.09,x+.09,side*1.69-.033,side*1.69+.033,-.145,-.045)
   if level<3:
    for dx in [-.028,.028]:beam('Tornillo de borde','hierro',(x+dx,y,-.002),(x+dx,y,.001),.025,sides=8)
 box('Bastidor de pesaje','hierro',-3.59,3.59,-1.59,1.59,-.14,-.037,True)
 # Instrument narrow along Y. All structural projections lie outside clear width.
 box('Zapata independiente','hierro',-.26,.26,1.604,1.724,-.14,.026,True)
 box('Brida de anclaje','pintura',-.23,.23,1.608,1.721,.026,.05,True)
 outline=[(-.166,.05),(.166,.05),(.158,.10),(.125,.14),(.112,.55),(.088,.77),(.144,.83),(.130,.89),(-.13,.89),(-.144,.83),(-.088,.77),(-.112,.55),(-.125,.14),(-.158,.10)]
 prism('Columna de fundición','pintura',[(x,1.620,z) for x,z in outline],(0,.082,0))
 box('Núcleo columna','pintura',-.088,.088,1.626,1.696,.05,.88,True)
 for x in [-.194,.194]:
  for y in [1.627,1.70]:
   beam('Arandela','hierro',(x,y,.05),(x,y,.056),.033,sides=12)
   beam('Tuerca de anclaje','hierro',(x,y,.056),(x,y,.075),.024,sides=6)
 def pill(n,x,w,z,h,y,d,k,det=4):
  a=min(w,h)*.12
  q=[(x-w/2+a,z-h/2),(x+w/2-a,z-h/2),(x+w/2,z-h/2+a),(x+w/2,z+h/2-a),(x+w/2-a,z+h/2),(x-w/2+a,z+h/2),(x-w/2,z+h/2-a),(x-w/2,z-h/2+a)]
  prism(n,k,[(x,y,z) for x,z in q],(0,d,0),detail=det)
 pill('Registro de ajuste',0,.159,.43,.349,1.613,.007,'hierro')
 pill('Tapa de registro',0,.142,.43,.333,1.607,.007,'pintura')
 for x in [-.055,.055]:
  for z in [.290,.568]:beam('Pernos del registro','hierro',(x,1.609,z),(x,1.604,z),.015,sides=6,detail=2)
 hz=1.106
 n=[64,40,28,16][level-1]
 beam('Caja circular','pintura',(0,1.618,hz),(0,1.714,hz),.590,sides=n,phys=True)
 beam('Embellecedor del cristal','hierro',(0,1.61,hz),(0,1.62,hz),.560,sides=n)
 v=[[0,1.6095,hz]]+[[.265*sin(i*2*pi/n),1.6095,hz+.265*cos(i*2*pi/n)] for i in range(n)]
 mesh('Escala esmaltada','esfera',v,[[0,(i+1)%n+1,i+1] for i in range(n)])
 prism('Aguja y contrapeso','hierro',[(-.008,1.606,hz-.062),(.010,1.606,hz-.063),(.005,1.606,hz+.121),(-.003,1.606,hz+.224),(-.007,1.606,hz+.12)],(0,.002,0))
 beam('Eje central','hierro',(0,1.603,hz),(0,1.609,hz),.027,sides=16)
 # Folded sheet visor with a thin edge and curved top.
 seg=[28,22,14,9][level-1]
 angles=np.linspace(-1.82,1.82,seg+1)
 for a,b in zip(angles,angles[1:]):
  q=[(sin(t)*r,1.6015,hz+cos(t)*r)for t,r in [(a,.294),(b,.294),(b,.302),(a,.302)]]
  prism('Visera de chapa curvada','pintura',q,(0,.1215,0))
 return pieces,road

def mapped(k,v,f,uv=None):
 p=v[list(f)];n=unit(np.cross(p[1]-p[0],p[2]-p[0]))
 if k=='esfera':return np.column_stack((.5+p[:,0]/.53,.5-(p[:,2]-1.106)/.53))
 if k=='tablero':return np.column_stack(((p[:,0]+5)/10,(1.6-p[:,1])/3.2))
 axis=np.argmax(np.abs(n));a=p[:,[1,2] if axis==0 else [0,2] if axis==1 else [0,1]].copy()
 a[:,1]*=-1
 return a/roles[k][1]



