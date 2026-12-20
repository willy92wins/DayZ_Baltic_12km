"""Mercado de Kingisepp. Mostradores in situ, cajones, balanza de aguja y obrador."""
from enseres_k import *
from uso_k import encimera
def pesa(f):
 m=f.m
 f.box(-.255,.255,-.188,.174,0,.139,'verdeK')
 if m.lod==1:
  f.box(-.227,.219,-.201,.19,.119,.172,'molduraK')
  f.box(-.174,.158,.057,.146,.17,.48,'aceroK')
  f.tube((0,-.071,.167),(0,-.071,.288),.044,'aceroK',16,.072)
  f.tube((0,-.071,.26),(0,-.071,.346),.114,'aceroK',28,.226,False)
  f.tube((0,-.071,.349),(0,-.071,.36),.221,'huesoK',32,.239)
  disco(f,0,.008,.587,.225,'dialK','verdeK',40,.166)
  for s in (-1,1):
   f.tube((.184*s,-.193,.066),(.184*s,-.218,.066),.025,'grafitoK',7)
 elif m.lod==2:disco(f,0,.029,.425,.215,'dialK','verdeK',12,.144)
def frigorifico(f,w):
 a=w*.5;m=f.m
 f.box(-a,a,.0,.93,.039,.672,'baldosaK','iron',True)
 f.box(-a-.026,a+.026,-.036,.949,.666,.74,'molduraK',None,True)
 f.box(-a,a,.859,.944,.736,1.097,'aceroK')
 if m.lod>2:return
 for x in (-a+.023,0.,a-.023):
  viga(f,(x,.074,.707),(x,.286,1.279),.049,.057,'aceroK')
  f.box(x-.023,x+.024,.288,.944,1.222,1.274,'aceroK')
 f.box(-a,a,.253,.309,1.231,1.284,'huesoK')
 f.box(-a,a,.921,.956,1.192,1.293,'aceroK')
 for j in range(2):
  x=(j-1)*a
  if j==0:
   p=f.p([[x,.064,.741],[x+a,.064,.741],[x+a,.284,1.248],[x,.284,1.248]])
   for side in (-1,1):m.face(p,'vidrio',side*f.v)
  p=f.p([[x,.288,1.245],[x+a,.288,1.245],[x+a,.932,1.245],[x,.932,1.245]])
  for side in (-1,1):m.face(p,'vidrio',side*UP)
 f.box(-a,a,-.061,.014,.101,.18,'hierroK')
 f.box(-a,a,.111,.906,.744,1.24,None,'glass_house')
 if m.lod==1:
  for x in np.linspace(-a+.351,a-.351,4):
   f.box(x-.302,x+.302,.176,.789,.739,.774,'aceroK')
   f.box(x-.276,x+.276,.197,.765,.773,.776,'azulejoK')
  for j in range(9):f.box(-a+.118,-a+.71,-.012,.013,.21+j*.038,.231+j*.038,'hierroK')
  placa(f,a-.407,-.028,.393,.414,.157,'pesaje','colaK',.03)
def toldo(f,w,z,roto=False):
 m=f.m
 if m.lod>=4:return
 a=w*.5
 for x in [-a,a]:
  f.box(x-.047,x+.047,.856,.963,0,z+.049,'verdeK','iron',True)
  f.box(x-.083,x+.083,.819,.986,.012,.162,'aceroK')
  viga(f,(x,.9,z-.731),(x,-.215,z-.217),.067,.099,'aceroK')
 f.box(-a-.08,a+.08,.823,.972,z-.067,z+.061,'colaK',None,True)
 if roto:
  viga(f,(-a,-.309,z-.25),(.38,.24,z-1.397),.074,.095,'aceroK')
  viga(f,(.38,.24,z-1.397),(a,-.309,z-.25),.074,.095,'aceroK')
 else:
  f.box(-a-.069,a+.069,-.368,-.239,z-.288,z-.187,'verdeK',None,True)
 if m.lod<=2:
  xs=np.linspace(-a-.076,a+.076,33 if m.lod==1 else 11)
  def pt(u,j):
   sep=(max(.0,1.-abs(u-.38)/(a+.42)) if roto else 0.)
   if j==0:return [u,.97,z+.083]
   ripple=.018*cos(7.91*u+.43)+.013*sin(12.81*u+.113)
   if j==1:return [u,.38+ripple,z-.111-.37*sep-.08*cos(pi*.472*u/a)+ripple]
   return [u,-.379+.59*sep+.53*ripple,z-.207-1.27*sep-.027*sin(u*3.1)+ripple]
  for i,(u,v)in enumerate(pairwise(xs)):
   if roto and i in ((14,15,18,19,20,21) if m.lod==1 else (4,6)):continue
   def tela(p,q):
    for side in (-1,1):m.face(f.p(p),'lonaK',side*UP,q)
   def uv(p,q):
    return banda_uv('lonaK',np.array([u,v,v,u])/4.7+.17,np.array([p,p,q,q]))
   for j in (0,1):
    p=f.p([pt(u,j),pt(v,j),pt(v,j+1),pt(u,j+1)])
    for side in (-1,1):m.face(p,'lonaK',side*UP,uv(.38*j,.38*(j+1)))
   a0,b0=np.array(pt(u,2)),np.array(pt(v,2))
   def fin(q):
    t=q[0]
    return q-[0,.026+.021*sin(5.81*t),.201+.034*cos(12.16*t)+.011*sin(2.873*t)]
   p=f.p([a0,b0,fin(b0),fin(a0)])
   for side in (-1,1):m.face(p,'lonaK',f.v*side,uv(.76,1.))
 else:
  m.prism(f.p([[-a,-.369,z-.227],[a,-.369,z-.227],[a,.94,z+.064],[-a,.94,z+.064]]),UP*.046,'lonaK')
def puesto(f,n,s,t):
 m=f.m
 w=6.47;a=w/2
 sombra(f,0,.398,.005,w+.73,1.437)
 if n in (1,3):
  frigorifico(f.sub(-1.24),3.893)
  a0,b0=.74,a
 else:a0,b0=-a,a
 for j,(x,X)in enumerate(pairwise(np.linspace(a0,b0,4 if n in (0,2)else 2))):
  f.box(x+.004,X-.004,-.0,.786,.0,.836,t,'concrete',True)
  encimera(f,x-.005,X+.006,-.074,.896,.824,.917,'azulejoK'if n!=1 else 'molduraK')
  if m.lod<=2:
   f.box(x,X,-.054,.03,.046,.169,'verdeK')
   f.box(x,X,.786,.827,.761,.804,'colaK')
   if m.lod==1:
    f.box(x+.076,X-.076,.785,.803,.197,.727,'puertaK')
    for u in (x+.11,X-.11):f.box(u-.023,u+.023,-.026,.018,.171,.819,'verdeK')
    f.box((x+X)*.5-.096,(x+X)*.5+.096,.794,.842,.592,.636,'aceroK')
 if n in (0,2):
  toldo(f,w-.23,2.724,n==2)
  if n==2:
   a=f.sub(-1.92,-.442,1.764,radians(-4))
   placa(a,0,-.074,.0,1.73,.421,s,'colaK',.13)
   for x in [-.611,.611]:linea(a,x,0,.173,x,1.32,.96,.011,'hierroK')
  else:
   placa(f,.0,-.417,2.545,2.57,.428,s)
   for x in (-.97,.97):f.box(x-.029,x+.029,-.374,-.318,2.113,2.492,'hierroK')
 else:
  if m.lod<=3:
   placa(f,-.118,-.14,2.47,2.236,.473,s,'aceroK',.122)
   for x in (-.894,.745):
    linea(f,x,-.085,2.677,x,-.085,4.46,.013,'hierroK')
   f.box(-a-.29,a+.28,-.109,-.041,4.308,4.393,'hierroK')
   for x in (-a-.195,a+.198):
    f.box(x-.04,x+.04,-.476,.046,4.298,4.38,'aceroK')
 if m.lod>2:return
 if n==0:
  pesa(f.sub(2.24,.381,.917))
  for j,x in enumerate([-2.65,-1.908,-1.136,-.327,.369]):caja(f.sub(x,.33+j*.053,.918,radians([3,-7,4,0,-5][j])),et=j!=2)
  placa(f,1.36,-.093,1.309,.507,.718,'precios','colaK',.051)
  viga(f,(1.36,-.038,.825),(1.36,-.038,1.463),.053,.066,'colaK')
  if m.lod==1:
   papel(f,.94,.331,.922,.219,.299,21)
   caja(f.sub(-2.586,.387,1.235,.065),et=False)
   for j in range(5):f.tube((1.662,.225+j*.13,.917),(1.662,.225+j*.13,.957+.015*j),.048,'hierroK',12,.039)
 if n==1:
  pesa(f.sub(1.38,.348,.918))
  papel(f,2.36,.213,.923,.304,.243,-17,'libro')
 if n==2:
  for j in range(3):caja(f.sub(-2.614+.818*j,.364,.917,.056*j),et=False)
  for j in range(4):
   a=-1.24+.84*j
   viga(f,(a,.15,.963),(a+1.52,.667,1.04+j*.027),.149,.046,'colaK')
  viga(f,(.76,.636,.994),(2.98,.884,2.062),.084,.089,'cobreK')
 if n==3:
  papel(f,1.319,.369,.925,.204,.268,-63)
  f.tube((2.15,.473,.917),(2.15,.473,1.19),.221,'maderaK',15,.219)
  for j in range(4):
   linea(f,-2+j*.64,.91,2.071,-2+j*.64,.91,2.3,.014,'aceroK')
  f.box(-2.3,.274,.883,.956,2.288,2.346,'aceroK')
  for x in (-2.3,.274):linea(f,x,.91,1.08,x,.91,2.333,.023,'aceroK')
