from taller20 import *
def cubierta(m):
 f=m.en('Faldones de cinc galvanizado')
 for s in (-1,1):
  a,b=sorted([0.,5.142*s]);al=lambda x:5.86-.385*abs(x)
  v=np.array([[a,-6.18,al(a)],[b,-6.18,al(b)],[b,7.194,al(b)],[a,7.194,al(a)]])
  m.prism(v,[0.,0.,-.094],'zincK','metalplate',True)
  if m.lod>=4:continue
  t=5.093*s;y=al(t)-.117
  f.box(t-.044,t+.044,-6.161,7.18,y-.115,y+.066,'huesoK',None,True)
  for z in (-6.14,7.153):
   f.beam((0,z,5.72),(5.186*s,z,3.737),.134,.197,'colaK',shade=True)
  if m.lod>2:continue
  for z in np.linspace(-5.96,6.918,10):
   f.beam((.174*s,z,5.86-.385*.174+.003),(5.14*s,z,al(5.14)+.006),.035,.037,'aceroK')
  f.tube((t+s*.104,-6.185,y-.068),(t+s*.104,7.19,y-.068),.09,'aceroK',9)
  z=6.01 if s==1 else -5.041
  f.tube((t+s*.104,z,y-.094),(4.81*s,z,3.21),.074,'hierroK',8)
  f.tube((4.81*s,z,3.224),(4.81*s,z,-.022),.072,'hierroK',8)
  f.tube((4.81*s,z,.0),(5.*s,z,-.11),.072,'hierroK',8)
  if m.lod==1:
   for j in [1.32,2.77]:
    f.box(4.773*s-.147,4.773*s+.147,z-.047,z+.047,j,j+.044,'aceroK')
   for k in range(13):
    z=-6.+k*1.061
    f.beam((t,z,y+.025),(t+s*.153,z,y-.116),.046,.044,'hierroK')
   if s>0:
    for x,z,w,h in [(.9,-3.49,1.22,1.26),(3.69,2.71,1.,1.16)]:
     v=np.array([[x,z,al(x)],[x+w,z,al(x+w)],[x+w,z+h,al(x+w)],[x,z+h,al(x)]])
     m.prism(v+[0,0,.026],[0.,0.,-.022],'hierroK')
 f.box(-.133,.133,-6.22,7.24,5.779,5.893,'aceroK'if m.lod<4 else 'zincK')
 # El sentido de la onda de la chapa sigue la pendiente y desagua hacia el alero.
 for j,(g,k,p,u)in enumerate(m.faces):
  if k!='cinc' or np.ptp(p[:,0])<.9 or np.ptp(p[:,1])<.9:continue
  uv=np.stack([p[:,1]/3.08+.063,np.abs(p[:,0])*1.0715/3.52+.019],1)
  m.faces[j]=(g,k,p,uv)
  if id(u)in m.respaldo:m.respaldo[id(uv)]=m.respaldo[id(u)]
def interior(m):
 f=m.en('Cerchas del taller')
 if m.lod==4:return
 for z in (-5.172,-1.32,2.32,6.171):
  f.box(-4.428,4.428,z-.073,z+.073,3.791,3.996,'maderaK',None,True)
  if m.lod>2:continue
  f.box(-.076,.076,z-.079,z+.079,3.98,5.68,'maderaK')
  for s in (-1,1):
   f.beam((s*4.5,z,3.949),(0,z,5.656),.164,.196,'maderaK',shade=True)
   f.beam((s*.106,z,3.962),(s*2.186,z,4.856),.104,.146,'maderaK')
   f.beam((s*4.245,z,2.99),(3.33*s,z,3.832),.121,.122,'maderaK')
   if m.lod==1:
    f.box(3.21*s-.183,3.21*s+.183,z-.083,z+.082,3.789,4.017,'hierroK')
    for x in (3.125*s,3.295*s):f.tube((x,z-.103,3.89),(x,z+.105,3.89),.027,'aceroK',6)
 if m.lod>=3:return
 for x in [-3.27,-1.5,1.5,3.27]:
  b=5.718-.385*abs(x);f.box(x-.048,x+.048,-5.735,6.74,b-.139,b-.026,'colaK')
 f=m.en('Monorraíl para izar quillas')
 for h in (3.467,3.651):f.box(-.042,.118,-5.427,6.51,h,h+.033,'hierroK',None,True)
 f.box(.018,.058,-5.419,6.51,3.486,3.678,'aceroK')
 for z in (-5.17,-1.32,2.32,6.17):f.box(-.084,.161,z-.09,z+.09,3.671,3.862,'hierroK')
 f.box(-.133,.204,-.84,-.477,3.241,3.49,'burdeosK')
 f.tube((-.161,-.65,3.265),(.22,-.65,3.265),.149,'hierroK',10)
 if m.lod==1:
  for x in (-.11,.171):
   f.tube((x,-.65,3.201),(x,-.65,2.282),.014,'hierroK',6)
  f.tube((-.143,-.65,2.29),(.204,-.65,2.29),.105,'burdeosK',10)
  for i in range(9):
   t=1.623+i*.58;a=np.array([.043,-.641,2.108])
   v=lambda q:a+np.array([.09*cos(q),0.,.09*sin(q)])
   f.tube(v(t),v(t+.58),.023,'hierroK',6,close=False)
  for z in (2.326,-1.32):
   for x in (-2.19,2.19):
    f.tube((x,z,3.81),(x,z,3.45),.017,'hierroK',6)
    f.tube((x,z,3.52),(x,z,3.304),.069,'verdeK',14,.297)
    f.tube((x,z,3.314),(x,z,3.277),.103,'huesoK',10)
def bancos(m):
 # Balda de piezas, plantillas curvas y estiba de tablones bajo el alero.
 f=m.en('Banco de cuadernas',-3.671,-1.12,.112,90)
 f.box(-2.01,2.01,-.426,.41,.812,.929,'maderaK',None,True)
 f.box(-1.949,1.949,-.33,.357,.026,.909,None,'wood_desk')
 for a in [-1.851,0.,1.852]:
  for y in (-.312,.298):
   f.box(a-.071,a+.071,y-.064,y+.064,-.015,.818,'colaK')
 if m.lod>=3:return
 f.box(-1.939,1.939,-.362,.347,.183,.245,'maderaK')
 for j in range(7):
  x=-1.674+.448*j
  f.box(x-.165,x+.171,-.28,.302,.249,.432+.034*(j%3),'verdeK'if j%3==1 else 'colaK')
  if m.lod==1:f.box(x-.094,x+.09,-.287,-.257,.292,.36,'huesoK')
 for j in range(4):
  f.box(-1.927+j*.03,1.41,.016+j*.083,.073+j*.083,.934,.981,'colaK')
 if m.lod>1:return
 for j in range(3):
  x=.97+.33*j
  f.tube((x,-.17,.933),(x,-.17,1.167+.12*abs(cos(j))),.099,'burdeosK'if j==1 else 'verdeK',12)
 f.box(-1.474,-1.231,-.532,-.114,.911,1.058,'hierroK')
 f.box(-1.511,-1.21,-.328,-.16,1.04,1.174,'hierroK')
 f.tube((-1.368,-.623,.998),(-1.368,-.185,.998),.038,'aceroK',8)
 f.tube((-1.368,-.594,.718),(-1.368,-.594,1.036),.015,'aceroK',7)
def nave(m):
 firme(m);costados(m);testero(m,1);testero(m,-1);cubierta(m);interior(m);bancos(m)
