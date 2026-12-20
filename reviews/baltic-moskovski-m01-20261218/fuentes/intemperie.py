"""Remates de la estación. Bajantes, lámparas, calefacción, ménsulas y número del andén."""
from ajuar import *
def bajante(f,x,rota=False):
 l=f.m.lod
 n=6 if l==1 else 4
 y=-.177
 tramo=[(x,-.412,6.),(x,-.412,5.576),(x,y,5.282),(x,y,1.81)]
 if rota:tramo+=[(x+.032,-.21,1.457),(x+.145,-.361,1.128)]
 else:tramo+=[(x,y,.552),(x,-.439,.297)]
 for i,(a,b)in enumerate(zip(tramo,tramo[1:])):
  f.tube(a,b,.073,'teja' if i==3 else 'pino',n,close=False)
 if l!=1:return
 for x,y,z in tramo[2:-1]:
  f.tube([x,y,z-.063],[x,y,z+.065],.085,'hierro',n,close=False)
 x,y,z=tramo[3]
 for a in (4.72,2.24):
  f.box(x-.081,x+.081,y,.004,a-.022,a+.022,'hierro')
  f.tube([x,y,a-.033],[x,y,a+.033],.091,'hierro',7,close=False)
 f.tube([x,-.412,5.798],[x,-.412,5.966],.078,'pino',8,.172,False)
def canalon(m):
 m.group='Exterior · canalones y bajantes'
 for side in (-1,1):
  for back in (False,True):
   f=Frame(m,[0,NORTE,0],-U)if back else Frame(m,[0,ALA,0])
   o=-side if back else side
   f.box(6.204*o,18.901*o,-.464,-.347,5.878,6.008,'pino')
   bajante(f,17.386*o,not back and side==-1)
   if m.lod==1 and not back:
    for x in np.linspace(6.619,18.769,6):
     f.box(o*x-.021,o*x+.021,-.469,-.309,5.853,6.015,'hierro')
  f=Frame(m,[0,SUR,0])
  if m.lod==1:
   # Reparaciones con chapa y arista levantada, anclada en ambos remates.
   f.box(side*8.367,side*8.521,-1.92,-1.836,3.719,4.116,'hierro')
   f.box(side*8.304,side*8.495,-1.968,-1.831,3.612,3.736,'pino')
   f.box(side*8.288,side*8.515,-1.982,-1.811,3.682,3.74,'bronce')
def luz(f,x,z,y):
 f.box(x-.071,x+.071,y-.035,y+.018,z-.209,z+.132,'hierro')
 f.beam([x,y-.025,z-.127],[x,y-.313,z+.031],.053,.06,'hierro')
 y-=.324
 f.tube([x,y,z],[x,y,z+.079],.088,'carbon',6,.118,False)
 f.tube([x,y,z+.079],[x,y,z+.361],.11,'lino',6,.151,False)
 f.tube([x,y,z+.361],[x,y,z+.457],.2,'hierro',6,.036,False)
 f.tube([x,y,z+.439],[x,y,z+.531],.041,'bronce',6,.016,False)
 for a in np.linspace(0,2*pi,7)[:-1]:
  p=cos(a);q=sin(a)
  f.beam([x+p*.118,y+q*.118,z+.057],[x+p*.154,y+q*.154,z+.389],.026,.028,'hierro',ends=False)
def senal(m):
 m.group='Marquesina · andén 1'
 f=Frame(m,[-3.873,-7.664,0],-V).sub(a=-.069)
 f.box(-.285,.285,-.029,.029,2.862,3.516,'hierro','metalplate')
 for d in (-1,1):
  lamina(f,-.269,.269,d*.032,2.878,3.5,'numero',d>0)
  f.box(d*.164-.014,d*.164+.014,-.015,.016,3.512,4.108,'hierro')
 if m.lod==1:
  m.box([-8.466,-8.29,3.775],[8.46,-8.194,3.892],'pino')
  for x in (-5.852,-1.921,1.925,5.87):
   for j in (2.43,3.57):m.box([x-.132,-6.788,j-.041],[x+.132,-6.666,j+.043],'bronce')
  for x in (-5.877,5.877):luz(Frame(m,[0,SUR,0]),x,2.382,-.211)
  luz(Frame(m,[-LARGO,0,0],-V),-3.016,2.396,0)
  # Chapa de reposición en el extremo de equipajes, vencida después del último cabio.
  m.beam([7.152,-8.223,3.855],[7.963,-8.168,3.626],.092,.047,'teja')
  m.beam([7.968,-8.168,3.628],[8.416,-7.979,3.811],.091,.045,'pino')
  for x in (-6.567,3.827):lampara(m,x,-7.569,4.116,3.657,.176)
def radiador(f,x):
 f.box(x-.693,x+.693,-.204,-.052,.211,.824,None,'castiron')
 for z in (.273,.753):
  f.tube([x-.896,-.113,z],[x+.811,-.113,z],.042,'hierro',6,close=False)
  f.tube([x-.893,-.113,z],[x-.893,.015,z],.034,'pino',6,close=False)
 for a in np.linspace(x-.663,x+.663,11):f.box(a-.044,a+.044,-.202,-.054,.211,.827,[None,'pino','pino','pino',None,'pino'])
 for a in (x-.586,x+.57):f.box(a-.035,a+.035,-.171,-.074,.078,.279,'hierro')
 f.tube([x+.797,-.111,.762],[x+.797,-.111,.893],.023,'bronce',6,close=False)
 f.box(x+.74,x+.852,-.156,-.076,.889,.933,'teja')
def remates(m):
 if m.lod>2:return
 canalon(m);senal(m)
 if m.lod==1:
  m.group='Sala · radiadores'
  radiador(Frame(m,[0,ALA+MURO,0],-U),10.94)
  radiador(Frame(m,[0,NORTE-MURO,0],U),.071)
  radiador(Frame(m,[0,SUR+MURO,0],-U),3.857)
