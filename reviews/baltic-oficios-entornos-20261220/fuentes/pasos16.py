from taller16 import *
def mga(m):
 i=m.lod;f=arranque(m,'Inflador del turno de noche',-3.142,-.621,-11.)
 f.box(-.25,.25,-.214,.196,-.137,.034,'muelleK','concrete',True)
 f.box(-.199,.204,-.154,.128,.03,.096,'hierroK',None,True)
 f.box(-.087,.085,-.067,.067,.067,.934,None,'iron')
 n=[14,9,7,5][i-1]
 f.tube((0,0,.074),(0,0,.905),.081,'burdeosK',n)
 f.tube((0,0,.902),(0,0,1.126),.032,'aceroK',n)
 f.tube((-.269,0,1.12),(.268,0,1.12),.036,'hierroK',n)
 if i<4:
  for h in (.101,.822):f.tube((0,0,h),(0,0,h+.075),.091,'aceroK',n)
  for s in (-1,1):
   f.tube((.119*s,0,1.122),(.259*s,0,1.122),.043,'colaK',8)
  f.tube((0,-.041,.765),(0,-.133,.765),.079,'hierroK',n)
  if i<=2:
   f.panel(-.064,.064,.701,.829,-.134,'dialK')
   for p,q in pairwise([(.037,.013,.141),(.214,0,.173),(.331,0,.251),(.362,0,.465),(.301,0,.791),(.227,0,.853),(.145,0,.841),(.092,0,.763)]):f.tube(p,q,.017,'grafitoK',6,close=False)
   f.tube((.097,0,.811),(.077,0,.692),.028,'cobreK',6)
 f=arranque(m,'Soporte de rueda y carril de amarre',-3.636,.873,-84.)
 for s in (-1,1):
  f.box(.608*s-.037,.608*s+.037,-.036,.036,-.142,.981,'aceroK','iron',True)
  if i<=2:
   f.box(.608*s-.114,.608*s+.114,-.106,.102,-.135,.038,'sillarK')
   f.box(.608*s-.044,.608*s+.044,-.047,.047,.764,.895,'huesoK')
 f.box(-.647,.646,-.047,.047,.924,1.01,'verdeK','iron',True)
 if i<4:aro(f,-.09,-.057,.608,.337,.026,'grafitoK',True,22)
 if i==1:
  cuerda(f,(-.29,-.06,.891),(.136,-.06,.898),.27,.009,'cobreK')
  f.box(-.096,-.045,-.081,-.032,.588,.657,'aceroK')
 for j in range(3):
  f=arranque(m,'Antigua canaleta de aguas',-.811+.921*j,1.659)
  f.box(-.456,.456,-.143,.143,-.112,.022,'muelleK')
  if i<=2:
   f.box(-.433,.433,-.102,.102,.017,.024,'grafitoK')
   for x in np.linspace(-.421,.421,11 if i==1 else 6):f.box(x-.015,x+.015,-.115,.115,.019,.032,'hierroK')
 grava(m,[(-3.64,-.91,.37,4),(2.58,1.29,.34,4)],'muelleK')
def cine_verano(m):
 # Taquilla ligera al extremo del paseo, fuera de las visuales al cartel de la casa de cultura.
 i=m.lod;f=arranque(m,'Ventanilla de entradas',-6.588,.86,13.)
 f.box(-.817,.817,-.517,.517,-.178,.157,'colaK','wood',True)
 f.box(-.737,.742,-.425,.419,.146,.956,'puertaK','wood',True)
 f.box(-.814,.814,-.603,.469,.952,1.023,'maderaK','wood',True)
 for s in (-1,1):
  x=.709*s
  for z in (-.371,.372):
   f.box(x-.048,x+.048,z-.047,z+.047,1.022,2.127-.1*z,'verdeK','wood',True)
  if i<3:
   for j in range(4):
    z=-.297+j*.199
    f.box(x-.052,x+.052,z-.087,z+.087,.179,.898,'puertaK')
   for h in (1.147,1.944):f.box(x-.029,x+.029,-.355,.354,h,h+.038,'maderaK')
 f.box(-.741,.746,.353,.408,1.03,1.991,'puertaK','wood',True)
 f.beam((0,-.794,2.189),(0,.62,2.04),1.898,.087,'zincK',phys='metalplate',shade=True)
 f.box(-.952,.951,-.802,-.761,2.016,2.235,'verdeK',None,True)
 if i<4:
  f.box(-.956,.956,-.805,-.788,2.036,2.066,'huesoK')
  for s in (-1,1):
   f.beam((s*.704,-.382,1.722),(s*.704,-.751,2.127),.062,.062,'colaK')
  f.box(-.663,.663,-.432,-.362,1.708,2.097,'colaK',None,True)
  for x in (-.63,-.501,-.372,.372,.501,.63):
   f.box(x-.012,x+.012,-.411,-.389,1.022,1.74,'aceroK')
  if i<=2:
   for x in np.linspace(-.665,.665,9):
    f.box(x-.015,x+.015,-.444,-.424,.171,.931,'verdeK')
   for j in range(5):f.box(-.651,.658,-.448,-.433,1.73+.069*j,1.78+.069*j,'puertaK')
   cartel(f,.42,-.467,.684,.264,.321,'hoja','colaK')
   f.panel(-.726,-.084,.238,.905,-.448,'salitre')
   f.box(-.502,-.219,-.222,.106,1.018,1.195,'burdeosK',None,True)
   if i==1:
    f.box(-.51,-.211,-.229,.112,1.194,1.21,'hierroK')
    f.box(-.43,-.315,-.228,-.21,1.069,1.113,'aceroK')
    for x in [-.804,-.403,0,.406,.802]:f.beam((x,-.793,2.235),(x,.626,2.083),.03,.026,'aceroK')
    f.box(.126,.285,-.349,-.151,1.023,1.072,'lonaK')
 f=arranque(m,'Apoyo lateral de la cola',-7.908,-.802,-74.)
 for x in (-.755,.755):
  f.box(x-.042,x+.042,-.043,.043,-.166,.89,'hierroK','iron',True)
  if i<=2:f.box(x-.102,x+.102,-.103,.103,-.126,.077,'sillarK')
 f.box(-.81,.81,-.051,.051,.837,.902,'verdeK','iron',True)
 tarima(m,-6.29,-.109,1.414,.814,13.,'colaK',5,.025)
def vallado(m,x,z,g,L,tag='Cerca de dacha',h=1.05,rotos=(5,),tono='puertaK',uno=1):
 i=m.lod;f=arranque(m,tag,x,z,g)
 r=np.random.default_rng(m.l.i*13+int(10*L))
 for j in range(uno):
  a,b=j*L/uno-L*.5,(j+1)*L/uno-L*.5
  c,d=nivel(f,a,0),nivel(f,b,0)
  for t,u in [(a,c)]:
   f.box(t-.062,t+.062,-.069,.069,u-.24,u+h+.08,'colaK','wood',True)
   if i<3:f.box(t-.078,t+.078,-.084,.084,u+h+.075,u+h+.119,'maderaK')
  if j==uno-1:f.box(b-.062,b+.062,-.069,.069,d-.24,d+h+.051,'colaK','wood',True)
  for y in (.282,.785):f.beam((a,0,c+h*y),(b,0,d+h*y),.067,.093,'maderaK',shade=True)
  f.beam((a,-.04,c+h*.52),(b,-.04,d+h*.52),.104,h*.92,None,phys='wood')
  n=int(round((b-a)/.156));ancho=min(.066,(b-a)/n*.388)
  for k in range(n):
   if k in rotos:continue
   u=(k+.5)/n;q=a+(b-a)*u;v=c+(d-c)*u;top=h+v+r.uniform(-.041,.032)
   incl=r.uniform(-.015,.015)
   if k+1 in rotos:top-=.211;incl+=.052
   t=tono if r.random()>.17 else 'maderaK'
   if i==1:
    f.section([(q-ancho,v+.065),(q+ancho,v+.063),(q+ancho+incl,top-.066),(q-ancho+incl,top-.066)],-.087,-.053,t,None,True)
    f.section([(q-ancho+incl,top-.066),(q+ancho+incl,top-.066),(q+incl,top)],-.087,-.053,t)
    for y in (.29,.8):
     if v+y*h<top-.058:
      u1=q+incl*y;v1=v+y*h;f.panel(u1-.009,u1+.009,v1-.009,v1+.009,-.0889,'hierroK')
   elif i==2:f.box(q-ancho,q+ancho,-.087,-.053,v+.066,top-.044,t)
   else:
    # Mantener la lectura de la luz entre tablas a media distancia.
    if i==3:f.panel(q-ancho,q+ancho,v+.066,top-.048,-.073,t)
  if i==4:f.beam((a,-.034,c+h*.47),(b,-.034,d+h*.47),.048,h*.807,tono)
 return f
def dachas(m):
 i=m.lod
 vallado(m,-1.317,.992,3,6.53,rotos=(3,14),uno=3)
 vallado(m,6.473,1.621,7.,4.18,rotos=(7,),uno=2,tono='maderaK')
 # El portillo ha quedado recogido al fondo de la entrada, dejando paso por ambos sentidos.
 f=vallado(m,1.911,1.959,92.,1.536,rotos=(2,),h=.987)
 f.beam((-.695,.049,.246),(.68,.049,.762),.046,.086,'colaK',shade=True)
 if i<3:
  for h in (.244,.76):f.box(-.822,-.529,-.102,-.089,h,h+.045,'cobreK')
  f.box(.502,.829,-.118,-.098,.657,.704,'hierroK')
 f=arranque(m,'Marco del portillo de huerta',3.159,1.228,4.)
 for x in (-1.229,1.229):
  f.box(x-.072,x+.072,-.085,.087,-.229,2.376,'colaK','wood',True)
  if i<3:f.box(x-.084,x+.084,-.093,.094,-.031,.312,'maderaK')
 f.box(-1.413,1.418,-.111,.111,2.318,2.451,'maderaK','wood',True)
 if i<4:
  for x in (-1.,1.):f.beam((1.21*x,0,1.893),(.759*x,0,2.318),.079,.088,'colaK')
  f.box(-1.546,1.539,-.211,.211,2.448,2.503,'zincK')
 if i<3:
  for a in (-1.,1.):perno(f,1.228*a,-.104,2.376,.019)
 tarima(m,3.126,.668,1.21,1.6,4.,'colaK',9,.021)
