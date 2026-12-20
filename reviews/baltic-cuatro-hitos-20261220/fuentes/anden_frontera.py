"""Utilería fija de inspección y de equipajes a escala del jugador."""
from anden20 import *
def rodillos(m):
 # El mostrador queda al lado de la garita. La banda de paso central no desemboca en una colisión invisible.
 x,y=-3.672,-12.17
 z=suelo(OES,[x,y])-OES.y
 f=m.en('Mesa de inspección de paquetería',x,y,z,89.7)
 for a in (-.94,.94):
  f.box(a-.071,a+.071,-.326,.326,-.129,.798,None,'iron')
  for b in (-.299,.299):
   f.box(a-.038,a+.038,b-.037,b+.037,-.106,.833,'verdeK',None,True)
   if m.lod<3:f.box(a-.078,a+.078,b-.062,b+.062,-.064,.047,'hierroK')
  f.box(a-.042,a+.042,-.323,.323,.187,.246,'verdeK')
 f.box(-1.307,1.308,-.409,.406,.755,.91,None,'metalplate')
 for a in (-.376,.376):
  f.box(-1.31,1.314,a-.031,a+.031,.738,.937,'verdeK',None,True)
  if m.lod<3:
   f.box(-1.212,-.953,a-.032,a+.032,.811,.877,'huesoK')
   for k in (-1.25,-.94,.94,1.23):f.tube((k,a-.039,.769),(k,a+.039,.769),.017,'hierroK',7)
 f.box(-1.309,-.518,-.352,.352,.813,.91,'aceroK',None,True)
 f.box(-1.266,1.251,-.331,.331,.236,.28,'grafitoK')
 if m.lod>=3:f.box(-.526,1.292,-.35,.35,.817,.91,'aceroK')
 else:
  for i in range(13):
   x=-.451+i*.139
   f.tube((x,-.355,.847),(x,.355,.847),.061,'aceroK'if i not in (4,7)else 'hierroK',12 if m.lod==1 else 7)
  f.beam((-.938,.299,.246),(-.362,.299,.741),.041,.051,'verdeK')
  f.beam((.938,.299,.246),(.362,.299,.741),.041,.051,'verdeK')
 # Maleta olvidada orientada hacia la calzada, con cantoneras y broches.
 maleta(f,m,-.897,.022,.911)
def maleta(f,m,a,b,z):
 f.box(a-.297,a+.297,b-.208,b+.208,z,z+.185,'burdeosK','wood',True)
 if m.lod<3:
  f.box(a-.3,a+.3,b-.212,b+.212,z+.128,z+.151,'colaK')
  for s in (-1,1):
   x=a+s*.206
   f.box(x-.023,x+.023,b-.214,b+.214,z+.004,z+.189,'maderaK')
   if m.lod==1:
    f.box(x-.017,x+.017,b-.224,b-.213,z+.1,z+.168,'aceroK')
    for s2 in (-1,1):
     f.box(a+s*.279-.025,a+s*.279+.025,b+s2*.189-.026,b+s2*.189+.026,z+.15,z+.192,'hierroK')
    f.box(a+s*.071-.013,a+s*.071+.013,b-.252,b-.198,z+.078,z+.098,'hierroK')
  f.box(a-.079,a+.079,b-.262,b-.241,z+.073,z+.102,'colaK')
def equipajes(m):
 # Carro de cuatro ruedas. El tirador plegado queda dentro del aparcamiento, lejos de los escalones.
 x,y=-8.689,1.183
 z=suelo(EST,[x,y])-EST.y-.018
 f=m.en('Carro portaequipajes',x,y,z,84.6)
 f.box(-1.204,1.203,-.577,.581,.381,.498,'hierroK','iron',True)
 f.box(-1.042,1.042,-.53,.53,-.01,.428,None,'iron')
 for a in (-.811,.811):
  for b in (-.514,.514):
   f.tube((a,b-.073,.228),(a,b+.073,.228),.231,'grafitoK',[18,12,9,7][m.lod-1])
   if m.lod<=2:
    f.tube((a,b-.076,.228),(a,b+.076,.228),.157,'verdeK',12)
    f.tube((a,b-.089,.228),(a,b+.089,.228),.065,'hierroK',10)
    if m.lod==1:
     for i in range(5):
      u=.111*math.cos(i*math.tau/5);v=.111*math.sin(i*math.tau/5)
      f.tube((a+u,b-.08,.228+v),(a+u,b+.08,.228+v),.017,'aceroK',5)
  f.tube((a,-.524,.236),(a,.524,.236),.061,'aceroK',8)
 for j in range(6 if m.lod<=2 else 1):
  a=-.535+j*.178
  f.box(-1.137,1.134,a,a+(.166 if m.lod<=2 else 1.064),.487,.561,'maderaK',None,True)
 for s in (-1,1):
  x=1.168*s
  f.box(x-.04,x+.04,-.54,.54,.495,1.124,None,'iron')
  for y in (-.511,.511):f.tube((x,y,.465),(x,y,1.136),.036,'verdeK',9)
  f.tube((x,-.544,1.133),(x,.544,1.133),.038,'verdeK',9)
  if m.lod<=2:
   f.box(x-.034,x+.034,-.527,.527,.808,.903,'maderaK')
   f.box(x-.034,x+.034,-.527,.527,.651,.746,'maderaK')
 f.box(-1.043,-.402,-.335,.385,.562,.898,'maderaK','wood',True)
 if m.lod<=2:
  for x in (-.934,-.526):f.box(x-.023,x+.023,-.34,.392,.565,.902,'verdeK')
  f.box(-.843,-.624,-.344,-.334,.657,.787,'huesoK')
  if m.lod==1:
   for j in range(3):f.box(-.825,-.672+j*.012,-.347,-.344,.681+.035*j,.689+.035*j,'grafitoK')
 if m.lod<=2:
  f.box(-.317,.771,-.406,.273,.561,.717,'colaK','wood',True)
  for x in (-.16,.437):f.box(x-.019,x+.019,-.408,.279,.564,.721,'huesoK')
