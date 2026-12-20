"""Remates de la estación. Bajantes, lámparas, calefacción, ménsulas y número del andén."""
from ajuar import *
from encuentros import bajante_nueva as bajante
from sala import lampara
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

def luz(f,x,z,y):
 f.box(x-.071,x+.071,y-.035,y+.018,z-.209,z+.132,'hierro')
 f.beam([x,y-.025,z-.127],[x,y-.313,z+.031],.053,.06,'hierro')
 y-=.324
 f.tube([x,y,z],[x,y,z+.079],.088,'carbon',6,.118,False)
 for h,r,t,k in ((0,.088,-1,'carbon'),(.361,.2,-1,'hierro'),(.531,.016,1,'bronce')):
  for i in range(6):
   a=i*pi/3;b=a+pi/3
   f.m.face(f.p([[x,y,z+h],[x+r*cos(a),y+r*sin(a),z+h],[x+r*cos(b),y+r*sin(b),z+h]]),k,t*Z)
 f.tube([x,y,z+.079],[x,y,z+.361],.11,'lino',6,.151,False)
 f.tube([x,y,z+.361],[x,y,z+.457],.2,'hierro',6,.036,False)
 f.tube([x,y,z+.439],[x,y,z+.531],.041,'bronce',6,.016,False)
 for a in np.linspace(0,2*pi,7)[:-1]:
  p=cos(a);q=sin(a)
  a=f.pt(x+p*.111,y+q*.111,z+.063);b=f.pt(x+p*.15,y+q*.15,z+.368)
  o=p*f.u+q*f.v;v=(p*f.v-q*f.u)*.017
  for s in (-1,1):
   f.m.face([a+s*v,a+.017*o,b+.017*o,b+s*v],'hierro',o)
def senal(m):
 m.group='Marquesina · andén 1'
 f=Frame(m,[-3.873,-7.664,0],-V).sub(a=-.069)
 f.box(-.285,.285,-.029,.029,2.862,3.516,'hierro','metalplate')
 for d in (-1,1):
  lamina(f,-.269,.269,d*.032,2.878,3.5,'numero',d>0)
  f.box(d*.164-.014,d*.164+.014,-.015,.016,3.512,4.108,'hierro')
 if m.lod==1:
  for x in (-5.875,-1.94,1.94,5.875):
   for j in (2.43,3.57):m.box([x-.119,-6.756,j-.052],[x+.119,-6.666,j+.054],['hierro','hierro','hierro','hierro',None,'hierro'])
  for x in (-5.877,5.877):luz(Frame(m,[0,SUR,0]),x,2.382,-.211)
  luz(Frame(m,[-LARGO,0,0],-V),-3.016,2.396,0)
  for x in (-6.567,3.427):lampara(m,x,-7.569,4.116,3.592,.176)
def remates(m):
 if m.lod>2:return
 canalon(m);senal(m)
 if m.lod==1:
  m.group='Sala · radiadores'
  radiador(Frame(m,[0,ALA+MURO,0],-U),10.94)
  radiador(Frame(m,[0,NORTE-MURO,0],U),.071)
  radiador(Frame(m,[0,SUR+MURO,0],-U),3.857)
