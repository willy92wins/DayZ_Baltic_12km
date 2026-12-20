"""Molduras interiores, reloj suspendido, lámparas y suelo de la sala de espera."""
from bovedas import *
def interiores(m):
 l=m.lod
 if l>3:return
 yeseria(m)
 mosaico(m)
 if l<=2:
  suspendido(m)
  luces(m)
def suspendido(m):
 l=m.lod;m.group='Reloj de sala · 18 h 12'
 u=unit([.35,-.937,0])
 f=Frame(m,[-.213,.252,4.642],u)
 for x in (-.268,.268):
  f.box(x-.015,x+.015,-.015,.015,.498,4.212,[None,None,'hierro','hierro','hierro','hierro'])
  f.box(x-.037,x+.037,-.061,.061,.469,.558,'bronce')
 # Pletina de anclaje en la cara inferior de la bóveda.
 f.box(-.343,.343,-.072,.072,4.117,4.207,['hierro',None,'hierro','hierro','hierro','hierro'])
 f.box(-.416,.416,-.074,.074,.457,.504,'hierro')
 n=18 if l==1 else 12
 f.tube([0,-.116,0],[0,.116,0],.512,'pino',n,close=False)
 for a in (0,pi):
  g=f.sub(a=a)
  g.circle(0,0,.49,-.116,'hora',n)
  g.ribbon(0,0,.463,.513,-.148,-.115,'bronce',n,0,2*pi)
 if l==1:f.box(-.322,.322,-.106,.106,-.40,.41,None,'metalplate')
def lampara(m,x,y,h,z,r):
 # Varilla de suspensión y roseta recibida en el techo, sin dejarla al aire.
 n=12 if m.lod==1 else 7
 m.tube([x,y,z+.065],[x,y,h+.046],.012,'carbon',6,close=False)
 if m.lod==1:
  m.tube([x,y,h-.104],[x,y,h+.058],.012,'hierro',6,r*.56,False)
  m.tube([x,y,z+.058],[x,y,z+.152],r*.372,'bronce',6,.010,False)
 # Casquete y plato comparten la circunferencia de asiento. La proyección polar
 # cierra por delante y por detrás, sin vértices repetidos en la costura.
 def copa(perfil,k):
  lo,hi,_,_=LAME[k]
  u0=.26+.119*x+.061*y
  def punto(i,j):
   alto,radio,uv=perfil[i];t=2*pi*(j%n)/n
   a,b=cos(t),sin(t)
   return [x+r*radio*a,y+r*radio*b,z+alto*r],[u0+a*uv/2048,((lo+hi)*.5+b*uv)/2048]
  for i in range(len(perfil)-1):
   for j in range(n):
    q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
    if not perfil[i][1]:q.pop(1)
    vv,st=zip(*(punto(a,b) for a,b in q))
    m.face(vv,k,uv=st)
 vidrio=[(-1.,0.,0),(-.887,.438,19),(-.643,.727,35),(-.354,.83,47),(-.103,.772,56)]
 plato=[(-.103,.772,41),(-.103,.95,35),(-.038,1.,32),(.024,.9834,29),(.317,.272,6)]
 if m.lod!=1:
  vidrio=[vidrio[j]for j in (0,2,4)]
  plato=[plato[0],plato[2],(.317,.039,6)]
 copa(vidrio,'lino')
 copa(plato,'bronce')
def luces(m):
 m.group='Iluminación · opalinas'
 for x,y,z in [(-3.82,-2.59,5.608),(-3.82,3.386,5.599),(3.82,3.386,5.581),(3.82,-2.59,5.588)]:
  lampara(m,x,y,vuelta(y),z,.267)
 for x,y in [(-15.148,.219),(-9.554,.219)]:lampara(m,x,y,5.544 if x<-12 else 5.631,3.719,.237)
