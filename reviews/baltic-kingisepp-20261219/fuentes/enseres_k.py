"""Útiles del mercado y del muelle. Las cartelas no tienen volúmenes de colisión."""
from forma_k import *
def tabla_v(f,x,X,y,Y,z,h,c='maderaK',p='wood',s=True):
 f.box(x,X,y,Y,z,h,c,p,s)
def papel(f,x,y,z,w,h,ang,t='hoja'):
 if f.m.lod!=1:return
 p=f.sub(x,y,z,radians(ang))
 f.m.face(p.p([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,.0002],[-w/2,h/2,0]]),t,UP)
def tablones(f,w,d,h,cartela='mercancia',t='maderaK',ocupar=True):
 m=f.m
 a=w/2;b=d/2
 f.box(-a,a,-b,b,.0,h,t,'wood'if ocupar else None,True,seed=sin(float(f.o[0])))
 if m.lod>=3:return
 if m.lod==2:
  for z in (.044,h-.044):f.box(-a-.016,a+.016,-b-.042,-b,z-.041,z+.041,'maderaK')
  if cartela:poster(f,a*.37,-b-.043,h*.68,min(.34,w*.5),min(.18,h*.31),cartela)
  return
 for sg in (-1,1):
  x=sg*(a-.073)
  for y in (-b,b):f.box(x-.045,x+.045,y-.036,y+.035,.012,h-.012,'colaK')
  f.box(x-.063,x+.063,-b,b,h,h+.033,'colaK')
 for z in (.044,h-.044):f.box(-a-.016,a+.016,-b-.042,-b,z-.041,z+.041,'maderaK')
 if m.lod==1:
  for j in np.arange(.192,h-.124,.176):f.panel(-a+.114,a-.114,j,j+.007,-b-.002,'colaK')
  if w>.63:
   viga(f,(-a+.11,-b-.029,.068),(a-.11,-b-.029,h-.069),.043,.093,'maderaK')
   pernos(f,[(x,y)for x in (-a+.067,a-.067)for y in (.11,h-.11)],-b-.045,.013,'hierroK')
  if cartela:placa(f,a*.37,-b-.059,h*.68,min(.34,w*.5),min(.18,h*.31),cartela,'colaK',.059)
def caja(f,w=.65,d=.38,h=.31,et=True,sol=False):
 m=f.m
 a=w*.5;b=d*.5
 if m.lod>=2:
  if m.lod<4:
   f.box(-a,a,-b,b,0,h,'maderaK')
   if m.lod==2:
    f.box(-a+.014,a-.014,-b+.014,b-.014,h,h+.0017,'colaK')
    if et:poster(f,-.09,-b-.006,h*.68,.24,.135,'etiqueta')
  return
 f.box(-a,a,-b,b,.0,.035,'colaK',None,True)
 if sol:f.box(-a,a,-b,b,0,h,None,'wood')
 for sg in (-1,1):
  x=sg*(a-.013)
  f.box(x-.014,x+.014,-b,b,.03,h,'maderaK')
  y=sg*(b-.012)
  for z in [.07,.413*h+.043,h-.044]:
   f.box(-a,a,y-.012,y+.012,z-.039,z+.039,'maderaK')
  if m.lod==1:
   for j in (-1,1):
    x=sg*(a-.033);y=j*(b-.041)
    f.box(x-.018,x+.018,y-.019,y+.019,.024,h+.007,'colaK')
 if et and m.lod==1:placa(f,-.09,-b-.009,h*.68,.24,.135,'etiqueta','maderaK',.023)
def estante(f,w,d,h,n=4,t='maderaK'):
 m=f.m;a=w/2
 if m.lod>3:return
 f.box(-a,a,0,d,.012,h,None,'wood')
 if m.lod==3:f.box(-a,a,.012,d,.23,h,'colaK');return
 for x in (-a+.031,a-.031):
  for y in (.036,d-.036):f.box(x-.033,x+.033,y-.026,y+.026,0.,h+.049,'verdeK',None,True)
 for j,z in enumerate(np.linspace(.21,h,n)):
  f.box(-a,a,0,d,z-.054,z,t,None,True)
  if m.lod==1:
   f.box(-a,a,-.012,.011,z-.057,z+.004,'colaK')
   if j==1:poster(f,-a+.28,-.015,z-.021,.171,.043,'libro')
 viga(f,(-a,d,.216),(a,d,h-.03),.033,.043,'aceroK')
def mesa(f,w,d,h=.835,arriba='maderaK'):
 a=w*.5;b=d*.5
 f.box(-a,a,-b,b,h-.079,h,arriba,None,True)
 f.box(-a+.018,a-.018,-b+.018,b-.018,0,h,None,'wood_desk')
 if f.m.lod>=4:return
 for x in (-a+.087,a-.087):
  for y in (-b+.078,b-.078):
   f.box(x-.036,x+.036,y-.035,y+.035,.0,h-.078,'colaK')
   if f.m.lod==1:f.box(x-.042,x+.042,y-.04,y+.041,0,.112,'aceroK')
 f.box(-a+.06,a-.06,-b+.04,-b+.089,h-.18,h-.067,'maderaK')
def banqueta(f,esp=True):
 m=f.m
 f.box(-.219,.219,-.19,.19,.397,.445,'maderaK',None,True)
 if esp:
  f.box(-.212,.212,.232,.267,.681,.851,'maderaK')
 if m.lod>2:return
 for x in (-.166,.166):
  for y in (-.163,.163):
   a=(x,y,.026);b=(x,y,.401)
   f.tube(a,b,.021,'hierroK',5,close=False)
  if esp:linea(f,x,.163,.41,x,.241,.834,.021,'hierroK')
  linea(f,x,-.16,.19,x,.17,.19,.013,'aceroK')
def esmalte(f,w=.4,rota=0):
 m=f.m
 if m.lod>3:return
 alto=f.o[2];bajo=-.57-.044*sin(alto*9)+rota
 if m.lod==3:
  f.box(-.08,.08,-.08,.08,bajo,bajo+.16,'molduraK')
  return
 linea(f,0,0,.041,rota*.22,0,bajo+.18,.012,'grafitoK')
 f=f.sub(rota*.22,0,bajo)
 f.tube((0,0,.185),(0,0,.068),.055,'grafitoK',7,.083)
 f.tube((0,0,.125),(0,0,.0),.081,'verdeK',20 if m.lod==1 else 12,w*.5,False)
 f.tube((0,0,-.013),(0,0,.116),w*.49,'huesoK',20 if m.lod==1 else 12,.074,False)
 if m.lod==1:
  f.tube((0,0,.0),(0,0,-.023),.5*w,'cobreK',20,w*.49,False)
  f.tube((0,0,.07),(0,0,-.027),.024,'molduraK',7,.052,False)
  f.tube((0,0,-.027),(0,0,-.067),.052,'huesoK',7,.024,True)
def foco(f,x,y,z,long=1.38):
 m=f.m
 f.box(x-long*.5,x+long*.5,y-.133,y+.133,z,z+.104,'verdeK',None,True)
 if m.lod<3:
  for u in (-1,1):
   a,b=x-.5*long+.055,x+.5*long-.055
   f.tube((a,y+u*.068,z-.018),(b,y+u*.068,z-.018),.034,'huesoK',6,close=False)
   f.box(x+u*long*.43-.017,x+u*long*.43+.017,y-.02,y+.02,z+.09,z+.464,'hierroK')
def papeles(f,x,y,cc=5):
 if f.m.lod>1:return
 for j in range(cc):
  papel(f,x+.61*sin(67.9*j),y+.45*cos(j*22.2)+.18*cos(j),.005+j*.0014,.221,.275,71*j-31,'libro'if j%3==0 else'hoja')
