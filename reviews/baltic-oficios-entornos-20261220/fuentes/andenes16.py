from taller16 import *
def vruda(m):
 i=m.lod;l=m.l
 # La losa de la marquesina acaba 55–58 mm por encima del arcén.
 # Rampa cosida al Roadway inclinado y al terreno, sin invadir la pista.
 m.group='Umbral de la marquesina'
 xs=[-3.49,-2.36,-1.28,-.09,1.14,2.38,3.54]
 def cara(x,b):
  if b:return [x,-1.6215,float(piso(l,[x,-1.589]))-.0018]
  z=-2.244-.046*sin(x*3.1)
  return [x,z,float(l.h([x,z]))+.0035]
 for j,(a,b)in enumerate(pairwise(xs)):
  p=np.array([cara(a,0),cara(b,0),cara(b,1),cara(a,1)])
  m.roadface(p,'concrete_ext')
  if i<=2:
   p[0:4:3]+=[.003,0,0];p[1:3]-=[.003,0,0]
  for tri in [[0,1,2],[0,2,3]]:
   m.face(p[tri],'muelleK',ARRIBA)
  for n,o in ((0,1),(3,0),(1,2)):
   if i>2 and n!=0:continue
   v=p[[n,o,o,n]].copy();v[2:,2]-=.154
   m.face(v,'sillarK',np.cross(v[1]-v[0],ARRIBA))
 f=arranque(m,'Poste de autobús de dos caras',4.38,-1.63,-19.)
 f.box(-.184,.184,-.166,.16,-.209,.151,'sillarK','concrete',True)
 f.box(-.048,.048,-.045,.045,.093,2.68,'verdeK','iron',True)
 f.box(-.285,.285,-.062,.062,2.021,2.64,'verdeK','metalplate',True)
 if i<4:
  for a in (0,pi):
   t=f.sub(a=a)
   t.box(-.254,.254,-.077,-.061,2.058,2.603,'huesoK')
   for s in (-1,1):
    t.beam((.151*s,-.088,2.133),(.022*s,-.088,2.521),.015,.057,'verdeK')
   t.box(-.111,.111,-.097,-.078,2.235,2.286,'verdeK')
  f.box(-.053,.053,-.05,.05,.22,.69,'huesoK')
  if i<3:
   f.box(-.145,.145,-.079,-.04,1.12,1.527,'verdeK')
   cartel(f,0,-.106,1.327,.249,.348,'hoja')
   for h in (.18,.69,.76,1.082,1.551):f.box(-.056,.056,-.052,.052,h,h+.026,'cobreK')
   tornillos(f,.232,-.077,[2.332,.235])
 for j,(x,z,g,w)in enumerate([(-5.71,-.86,5.,1.16),(-4.54,-.74,9.,1.12),(5.21,-.81,-9.,1.37),(6.31,-1.38,-27.,.74)]):
  f=arranque(m,'Restos del bordillo de llegada',x,z,g)
  f.box(-w/2,w/2,-.103,.103,-.24,.148-.022*j,'muelleK','concrete',True)
  if i==1 and j!=2:f.panel(-w*.4,w*.34,-.037,.122-.023*j,-.105,'salitre')
 grava(m,[(-4.23,-1.03,.39,6),(4.62,-1.27,.31,5),(-3.9,-2.2,.26,4)])
def prensa(m):
 i=m.lod
 # Carrito apoyado en las dos ruedas y el patín, al fondo del lateral de reparto.
 f=arranque(m,'Carro bajo de reparto',-2.508,.23,91.)
 f.box(-.533,.582,-.318,.318,.266,.327,'maderaK','wood',True)
 f.box(-.506,.55,-.36,.36,.069,.502,None,'wood')
 for s in (-1,1):
  z=.247*s
  f.box(-.54,.588,z-.026,z+.026,.22,.268,'verdeK',None,True)
  f.box(-.497,-.46,z-.023,z+.023,-.026,.22,'verdeK',None,True)
  f.beam((-.475,z,.248),(-.821,z,.881),.039,.04,'verdeK',shade=True)
  if i<=3:
   z=.356*s
   f.tube((.325,z-.038,.165),(.325,z+.038,.165),.164,'grafitoK',max(7,17//i))
   if i<3:
    f.tube((.325,z-.042,.165),(.325,z+.042,.165),.094,'aceroK',10)
    f.tube((.325,z-.053,.165),(.325,z+.053,.165),.037,'cobreK',7)
 f.beam((-.819,-.286,.879),(-.819,.286,.879),.052,.055,'colaK',shade=True)
 if i<=2:
  for j,(x,z,a,h)in enumerate([(-.251,-.036,4,.183),(.22,.011,-5,.109)]):
   t=f.sub(x,z,.327,radians(a))
   t.box(-.195,.195,-.234,.234,0,h,'lonaK',None,True)
   if i==1:
    for k in range(1,6):t.box(-.196,.196,-.236,.236,h*k/7,h*k/7+.005,'huesoK')
    m.face(t.p([[-.193,-.231,h+.001],[.193,-.231,h+.001],[.193,.231,h+.001],[-.193,.231,h+.001]]),'hoja',ARRIBA)
    for r in (-.11,.11):t.box(r-.007,r+.007,-.24,.24,0,h+.005,'colaK')
   else:t.box(-.008,.008,-.24,.24,0,h+.005,'colaK')
 else:f.box(-.472,.45,-.243,.245,.324,.491,'lonaK')
 # Plinto de la cola y alcorque en el lado de la plaza.
 for j in range(3):
  f=arranque(m,'Bordura de la hemeroteca',1.83-j*.91,2.09-j*.082,5.)
  f.box(-.445,.445,-.097,.097,-.147,.132,'muelleK','concrete',True)
  if i==1 and j==1:f.panel(-.38,.207,-.064,.131,-.099,'desconchon')
 if i<4:tarima(m,.13,-1.553,1.57,.61,-1.,'colaK',4,.024)
def gdov(m):
 i=m.lod
 f=arranque(m,'Cajón de hielo del ahumadero',1.258,.002,-9.)
 caja(f,0,0,-.012,.924,.609,.354,'maderaK')
 if i<3:
  # Cubeta interior galvanizada y pala de mango de haya.
  f.box(-.345,.345,-.211,.211,.064,.107,'aceroK')
  for s in (-1,1):
   f.box(-.339,.339,s*.198-.012,s*.198+.012,.105,.305,'aceroK')
   f.box(s*.339-.011,s*.339+.011,-.21,.21,.105,.305,'aceroK')
  f.beam((-.387,.106,.363),(.111,.029,.358),.035,.035,'colaK')
  f.box(.082,.278,-.087,.098,.334,.36,'aceroK')
  if i==1:
   for s in (-1,1):f.box(.102,.282,.088*s-.011,.088*s+.011,.36,.398,'aceroK')
   cartel(f,0,-.347,.199,.339,.122,'pescado','colaK')
 f=arranque(m,'Bandejas encajadas junto a la pared',2.338,.693,-2.)
 caja(f,0,0,-.016,.826,.46,.294,'colaK',True)
 if i<4:caja(f.sub(0,.014,.305,-.08),0,0,0,.7,.41,.243,'maderaK')
 tarima(m,-.206,-.856,1.417,.794,1.3,'maderaK',6)
def boyas(m):
 i=m.lod
 f=arranque(m,'Cabos y defensa de reparación',-1.812,.974,12.)
 f.box(-.601,.601,-.417,.417,-.073,.081,'colaK','wood',True)
 if i<3:
  for j in range(8):
   f.box(-.614,.614,-.421+j*.105,-.334+j*.105,.078,.117,'maderaK')
  for j in range(3 if i==1 else 2):
   aro(f,-.195,.021,.148+.049*j,.298-.018*j,.028,'lonaK',False,19)
  f.tube((.38,.04,.113),(.38,.04,.394),.128,'burdeosK',10)
  f.tube((.38,.04,.388),(.38,.04,.409),.134,'aceroK',10)
  if i==1:aro(f,.38,.04,.401,.12,.011,'hierroK',True,12)
 else:f.box(-.432,.501,-.28,.302,.073,.226,'maderaK')
 f=arranque(m,'Defensa de neumático y traviesa',-2.75,2.06,5)
 f.box(-.79,.784,-.109,.112,-.21,.603,'colaK','wood',True)
 if i<4:
  aro(f,-.21,-.204,.361,.284,.096,'grafitoK',True,20)
  if i<3:
   aro(f,-.21,-.273,.361,.271,.063,'grafitoK',True,16)
   f.box(.19,.708,-.121,.122,.468,.62,'huesoK')
   for x in (-.53,.1,.61):perno(f,x,-.113,.311,.027)
  for s in (-1,1):f.beam((-.21+.082*s,-.33,.554),(-.21+.068*s,.079,.631),.039,.039,'colaK')
 grava(m,[(-2.31,.26,.24,4),(-2.93,1.76,.21,4)],'muelleK')
