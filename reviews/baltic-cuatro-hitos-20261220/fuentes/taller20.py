"""Cobertizo de carpintería de ribera con dos testeros practicables, chapa de cinc y utillaje del paquete de autor."""
from cuatro import *
from forma_k import Villa,Mesh,UP,unit
from fabrica import Frame
from solares20 import S,suelo
from math import sin,cos,pi
def firme(m):
 # Alturas locales, con el eje vertical en la última componente hasta la exportación.
 f=m.en('Losa de la carpintería')
 f.box(-4.65,4.65,-5.52,6.52,-.52,.109,'muelleK','concrete',True)
 m.roadface([[-4.65,-5.52,.112],[4.65,-5.52,.112],[4.65,6.52,.112],[-4.65,6.52,.112]],'concrete_int')
 for i,y,r,t in [(1,-5.52,-6.98,-.108),(-1,6.52,8.5,-.029)]:
  m.group='Desembarco '+str(i)
  for a,b in [(-2.39,2.39)]:
   q=np.array([[a,y,.108],[b,y,.108],[b,r,t-.004],[a,r,t-.004]])
   m.prism(q,[0.,0.,-.5],'sillarK','concrete',True);m.roadface(q+[0.,0.,.004],'concrete_ext')
 f=m.en('Zapata del cabrestante')
 f.box(-2.39,2.39,-9.17,-6.98,-.67,-.111,'sillarK','concrete',True)
 m.roadface([[-2.39,-9.17,-.108],[2.39,-9.17,-.108],[2.39,-6.98,-.108],[-2.39,-6.98,-.108]],'concrete_ext')
 if m.lod<=2:
  for x in (-2.28,2.28):
   f.box(x-.078,x+.078,-9.19,-7.10,-.113,-.012,'sillarK')
   for y in (-7.68,-8.5):f.box(x-.081,x+.081,y-.018,y+.018,-.015,.002,'aceroK')
  for x in (-.81,.81):
   for y in (-8.32,-7.21):f.tube((x,y,-.132),(x,y,-.04),.037,'hierroK',7)
def costados(m):
 # Base de ladrillo, tres huecos de trabajo y tablas de remate entre los pies derechos.
 for lado in (-1,1):
  f=m.en('Costado de tablazón '+str(lado),lado*4.44,.50,0.,90*lado)
  f.box(-5.84,5.84,-.141,.135,.091,.781,'rojo','bricks',True)
  f.box(-5.84,5.84,-.096,.074,.781,1.58,'maderaK','wood',True)
  f.box(-5.84,5.84,-.096,.074,3.015,3.996,'maderaK','wood',True)
  for x,X in [(-5.84,-4.76),(-2.48,-1.16),(1.16,2.48),(4.76,5.84)]:
   f.box(x,X,-.096,.074,1.58,3.015,'maderaK','wood',True)
  f.box(-5.84,5.84,-.132,.131,3.91,4.12,'colaK',None,True)
  for v in [-3.62,0.,3.62]:
   if m.lod==4:continue
   f.box(v-1.231,v+1.231,-.207,.128,1.511,1.592,'verdeK')
   f.box(v-1.225,v+1.225,-.139,.125,3.002,3.08,'huesoK')
   for j in [-1,0,1]:
    a=v+j*1.118;f.box(a-.043,a+.043,-.119,.104,1.585,3.02,'huesoK')
   if m.lod<3:
    f.box(v-1.11,v+1.11,-.08,.015,2.34,2.392,'huesoK')
    for j in (-1,1):
     a=v+j*.549
     f.box(a-.019,a+.019,-.076,.007,1.59,3.,'huesoK')
     if m.lod==1:
      for r in (-1,1):
       u=a+r*.269
       if (round(v*10)+j+r*lado)%7!=0:
        for s in (-1,1):f.panel(u-.243,u+.243,2.412,2.991,-.021,'vidrio',s)
   f.box(v-1.14,v+1.14,-.024,-.009,2.394,3.01,None,'glass_house')
  for x in (-5.67,-1.82,1.82,5.67):
   f.box(x-.119,x+.119,.061,.302,.115,4.04,'colaK','wood',True)
   if m.lod<3:f.box(x-.095,x+.095,-.167,-.077,.73,3.97,'puertaK')
  if m.lod>=3:continue
  f.box(-5.855,5.855,-.201,.113,.702,.764,'sillarK')
  f.box(-5.9,5.9,-.185,-.11,3.678,3.771,'huesoK')
  if m.lod==1:
   for j,x in enumerate(np.linspace(-5.54,5.54,46)):
    if min(abs(x-t)for t in [-3.62,0.,3.62])<1.17:continue
    f.box(x-.012,x+.012,-.11,-.093,.79,3.708,'colaK')
   for x in (-5.46,.92,3.15):
    f.panel(x-.368,x+.348,.13,.714,-.145,'humedad')
def testero(m,sg):
 f=m.en('Portón corredizo '+str(sg),0.,.5-5.859*sg,0,0 if sg==1 else 180)
 for s in (-1,1):
  a,b=sorted([s*2.08,s*4.58])
  f.box(a,b,-.15,.14,.109,.78,'rojo','bricks',True)
  f.box(a,b,-.102,.111,.78,3.48,'maderaK','wood',True)
  t=2.125*s
  f.box(t-.087,t+.087,-.2,.26,.115,3.54,'colaK','wood',True)
  # Hojas abiertas sobre el raíl exterior. La posterior queda ligeramente corrida.
  v=s*(3.174 if (s,sg)!=(1,-1)else 2.834)
  f.box(v-1.041,v+1.041,-.329,-.216,.164,3.455,'puertaK','wood',True)
  if m.lod<4:
   for z in (.303,1.683,3.286):f.box(v-1.052,v+1.052,-.394,-.322,z-.055,z+.055,'verdeK')
   for x in [v-.982,v+.982]:
    f.box(x-.056,x+.056,-.402,-.334,.16,3.457,'verdeK')
    if m.lod<3:
     f.box(x-.04,x+.04,-.399,-.343,3.453,3.684,'hierroK')
     f.tube((x,-.428,3.661),(x,-.346,3.661),.081,'hierroK',10)
   f.beam((v-.93*s,-.376,.354),(v+.93*s,-.376,1.612),.083,.116,'verdeK')
   f.beam((v-.93*s,-.376,1.754),(v+.93*s,-.376,3.227),.083,.116,'verdeK')
  if m.lod==1:
   x=v-.832*s
   f.box(x-.044,x+.044,-.457,-.319,1.25,1.41,'hierroK')
   f.tube((x,-.482,1.118),(x,-.482,1.451),.018,'hierroK',8)
   f.panel(v-.98,v+.98,.212,.95,-.335,'salitre')
   for x in np.linspace(a+.175,b-.2,5):f.box(x-.017,x+.017,-.125,-.099,.789,3.42,'maderaK')
 f.box(-4.58,4.58,-.106,.151,3.477,4.054,'maderaK','wood',True)
 f.box(-4.548,4.548,-.375,-.107,3.48,3.603,'hierroK',None,True)
 v=f.p([[-4.485,-.095,4.01],[4.485,-.095,4.01],[0.,-.095,5.75]])
 m.prism(v,f.p([[0,.197,0]])[0]-f.o,'maderaK','wood',True)
 if m.lod<4:f.box(-4.65,4.65,-.159,.088,3.996,4.109,'huesoK')
 if m.lod>2:return
 for x in (-2.52,-1.47,-.74,0.,.74,1.47,2.52):
  f.box(x-.039,x+.039,-.153,-.088,4.097,5.725-abs(x)*.394,'colaK')
 # Escudo de madera con ancla en relieve mirando al agua.
 if sg==1:
  f.box(-.622,.622,-.222,-.151,4.061,5.181,'verdeK')
  for x in (-.597,.597):f.box(x-.013,x+.013,-.254,-.214,4.075,5.167,'huesoK')
  for a,b in [((0,4.20),(0,4.973)),((-.247,4.775),(.247,4.775)),((-.374,4.487),(-.21,4.285)),((-.21,4.285),(0,4.211)),((0,4.211),(.21,4.285)),((.21,4.285),(.374,4.487)),((-.374,4.487),(-.239,4.452)),((.374,4.487),(.239,4.452))]:
   f.beam((a[0],-.256,a[1]),(b[0],-.256,b[1]),.058,.061,'huesoK')
  for j in range(12):
   t=j*pi/6;u=t+pi/6
   f.tube((.088*cos(t),-.26,4.993+.088*sin(t)),(.088*cos(u),-.26,4.993+.088*sin(u)),.02,'huesoK',5,close=False)
