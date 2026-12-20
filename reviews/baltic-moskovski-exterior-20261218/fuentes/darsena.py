"""Los dos tramos de embarque. Perfil, puntos de espera y sus volúmenes de contacto."""
from cabecera import *
from fabrica import Frame
from losas_anden import LIMITES,uv
RECT={'inscripcion':(11,1786,1429,2037),'via':(1451,1786,1698,2037),'banda':(1740,1784,4082,2040)}
def rotulo(k,reves=False):
 a,b,c,d=RECT[k]
 if reves:a,c=c,a
 return coords([(a,d),(c,d),(c,b),(a,b)])/[4096,2048]
def estria(p,tex,seed):
 # Tiras paralelas al canto de cada perfil. Los ejes se miden en el propio plano.
 lados=np.roll(p,-1,axis=0)-p
 u=unit(lados[np.argmax(np.linalg.norm(lados,axis=1))])
 v=cross(normal(p),u)
 a=(p-p.mean(0))@u;b=(p-p.mean(0))@v
 if tex in ('asiento','durmiente','tarima','espaldar'):
  i={'asiento':12+seed%6,'durmiente':seed%5,'tarima':5+seed%7,'espaldar':18+seed%6}[tex]
  # Clavos sólo en el paño superior, veta sin distorsión en las testas.
  full=tex=='tarima'and normal(p)[2]>.93
  return np.stack((i%4*1024+512+a*min(1006/max(np.ptp(a),.02),545 if full else 447),
                    960+(i//4)*112+56+b*min(101/max(np.ptp(b),.02),477 if full else 404)),1)/[4096,2048]
 z={'oxido':0,'pulido':1,'patina':2,'hierro':3}[tex]
 return np.stack((2921+np.sin(seed*3.112)*368+a*min(335,1494/max(np.ptp(a),.02)),
                  1632+z*36+18+b*min(205,25/max(np.ptp(b),.02))),1)/[4096,2048]
class Taller(Mesh):
 def __init__(self,lod,n):
  super().__init__(lod)
  self.n=n
  self.group=n+' · Inicio'
 def pieza(self,g):self.group=self.n+' · '+g
 def face(self,points,tex,expected=None,uv=None,seed=None):
  if not tex:return
  p=coords(points)
  if uv is None:
   uv=estria(p,tex,len(self.faces)if seed is None else int(seed))
  if tex!='muelle':tex='viajero'
  super().face(p,tex,expected=expected,uv=uv)
 def lona(self,p,n,st):
  for f in [[0,1,2],[0,2,3]]:
   self.face(coords(p)[f],'muelle',n,st[f])
def plataforma(m):
 q,s=tablero()
 a,b=(0,21)if m.n==MUELLE else (21,42)
 # Puntos del perfil. La losa vuela sobre el paramento retranqueado 62 mm.
 perfil=[(.025,0),(0,.022),(0,.151),(.022,.174),(.062,.178),(.062,.213),(.046,.221),(.046,1.173),(.046,2.77)]
 if m.lod==2:perfil=[(.025,0),(0,.022),(0,.158),(.054,.192),(.054,1.17),(.054,2.77)]
 if m.lod==3:perfil=[(0,0),(0,.204),(.046,2.77)]
 def vert(i,k,h):return q[i,0]+(q[i,1]-q[i,0])*(k/3.18)-Z*h
 m.pieza('Andén • enlosado')
 for i in range(a,b):
  j=int(np.searchsorted(LIMITES,i,side='right')-1)
  # Misma diagonal que el plano físico de cada pareja de triángulos.
  e=perfil[0][0]
  ids=[i,i,i+1,i+1]
  pos=np.array([e,3.18-e,3.18-e,e])
  p=[vert(r,w,0.)for r,w in zip(ids,pos)]
  m.lona(p,Z,uv(j,s[ids],pos))
 m.pieza('Andén • cantil y fajines')
 def fascia(h):
  return h if h<=1.17 else 1.17+(h-1.17)*.179
 for side in range(2):
  def distancia(k):return 3.18-k if side else k
  for i in range(a,b):
   j=int(np.searchsorted(LIMITES,i,side='right')-1)
   ids=[i,i+1,i+1,i]
   afuera=unit(q[i,side]-q[i,1-side])
   for (k,h),(w,z) in pairwise(perfil):
    p=[vert(r,distancia(t),v)for r,t,v in zip(ids,(k,k,w,w),(h,h,z,z))]
    n=afuera*(z-h)+Z*(k-w)
    m.lona(p,n,uv(j,s[ids],coords([fascia(h),fascia(h),fascia(z),fascia(z)]),True))
 m.pieza('Andén • testero')
 i=0 if m.n==MUELLE else 42
 outward=unit(q[i].mean(0)-q[1 if not i else -2].mean(0))
 for (k,h),(w,z) in pairwise(perfil):
  pos=coords([k,3.18-k,3.18-w,w])
  top=coords([h,h,z,z])
  p=[vert(i,v,r)for v,r in zip(pos,top)]
  m.lona(p,outward,uv(0,pos+7.13,coords([fascia(t)for t in top]),True))
def marco(m,d,ancho):
 q=posicion(d)
 u=unit(np.cross(q[0]-q[1],Z))
 # X local en dirección a la estación, Y positivo hacia el campo.
 u=-u
 f=Frame(m,q[0]+(q[1]-q[0])*(ancho/3.18),u)
 assert f.v@(q[1]-q[0])>3.
 return f
def banco(m,d,est):
 m.pieza('Espera • asiento y patas')
 f=marco(m,d,2.78)
 # Banqueta de doble pie en fundición, respaldar ligeramente inclinado.
 h=f.m.lod
 f.box(-1.014,1.014,-.224,.216,-.004,.468,None,'banco')
 f.box(-1.014,1.014,.14,.302,.451,.91,None,'respaldo')
 for k in (-.67,.67):
  if h<3:
   f.box(k-.067,k+.067,-.218,.222,-.014,.044,'hierro')
   f.box(k-.035,k+.035,-.207,.207,.359,.409,'patina')
   for i in (-1,1):
    f.beam((k,i*.162,.028),(k,i*.073,.39),.057,.059,'patina')
   f.beam((k,.149,.369),(k,.268,.903),.043,.044,'patina')
   if h==1:
    f.beam((k,-.173,.382),(k,-.114,.638),.031,.033,'patina')
    f.beam((k,-.131,.629),(k,.207,.639),.044,.034,'patina')
    for j in [-.166,.164]:
     f.tube((k,j,.043),(k,j,.056),.018,'oxido',6)
  else:
   f.box(k-.057,k+.057,-.167,.174,-.005,.415,'hierro')
  if h==1:
   f.beam((k,.009,.372),(k,.004,.186),.039,.038,'hierro')
   f.box(k-.028,k+.028,-.138,.138,.176,.214,'hierro')
 if h==1:f.box(-.67,.67,-.024,.027,.175,.215,'hierro')
 if h==3:
  f.box(-1.02,1.02,-.209,.181,.4,.455,'asiento')
  f.box(-1.02,1.02,.15,.25,.433,.892,'espaldar')
  return
 for j in range(5):
  y=-.213+.083*j
  f.box(-1.02,1.02,y,y+.074,.407,.452,'asiento',seed=est+j)
  if h==1:
   for i in [-.67,.67]:f.tube((i,y+.037,.451),(i,y+.037,.455),.0095,'oxido',6)
 for j in range(4):
  if est and j==2:continue
  # Cada listón toca el larguero inclinado. El segundo banco perdió una tabla.
  z=.487+j*.107
  y=.106+(z-.369)*.223
  a=f.p([[-1.021,y-.017,z],[-1.021,y+.024,z],[-1.021,y+.043,z+.091],[-1.021,y+.002,z+.091]])
  m.prism(a,f.u*2.042,'espaldar',seed=j+est)
  if h==1:
   for k in [-.67,.67]:f.tube((k,y-.011,z+.045),(k,y+.005,z+.045),.009,'hierro',6)
def nombre(m,d,cartel):
 m.pieza('Rótulo de la estación')
 f=marco(m,d,2.98)
 for k in [-.99,.99]:
  f.box(k-.049,k+.049,-.054,.054,-.008,2.43,'patina','poste')
  if m.lod<=2:
   f.box(k-.123,k+.123,-.129,.129,-.014,.047,'hierro')
   f.box(k-.067,k+.067,-.071,.071,.033,.29,'patina')
   f.box(k-.058,k+.058,-.064,.064,2.419,2.482,'patina')
   if m.lod==1:
    for x in (-.084,.084):
     for y in (-.088,.088):f.tube((x+k,y,.039),(x+k,y,.067),.019,'oxido',6)
    f.beam((k,.06,1.48),(.56*k,.06,2.001),.039,.035,'patina')
 f.box(-1.318,1.318,-.131,-.052,1.968,2.455,'patina','placa')
 for side,y in ((-1,-.135),(1,-.048)):
  # Trasera esmaltada a la altura de los dos pies, sin letras invertidas.
  if side==1:
   f.box(-1.318,1.318,.05,.083,1.968,2.455,'patina')
   y=.087
  f.panel(-1.293,1.293,1.984,2.435,y,'viajero',side,rotulo('inscripcion',side>0))
 if m.lod<3:
  f.box(-1.352,1.352,-.164,.106,2.454,2.481,'patina')
  f.box(-1.33,1.33,-.148,.09,1.94,1.971,'hierro')
  f.box(-1.03,1.03,.024,.069,1.877,1.946,'oxido')
 for x in [-1.303,1.303]:
  f.box(x-.015,x+.015,-.121,.076,1.966,2.452,'patina')
 if cartel:
  # Bandera perpendicular al nombre. Visible desde los dos accesos.
  f.box(-1.023,-.956,-.49,-.021,1.235,1.704,'patina','bandera')
  for x in (-1.028,-.951):
   p=f.p([[x,-.477,1.25],[x,-.039,1.25],[x,-.039,1.687],[x,-.477,1.687]])
   m.face(p,'viajero',f.u*np.sign(x+.99),rotulo('via',x<-.99))
def espera(m):
 if m.n==MUELLE:
  banco(m,11.4,0);nombre(m,28.25,True)
 elif m.n==EXTREMO:
  banco(m,61.6,4);nombre(m,45.95,False)
