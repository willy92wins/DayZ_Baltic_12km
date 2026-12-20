"""Begunitsy. Mobiliario de la explanada, aparcabicis y utilería de la sala."""
from mobiliario import *
def afiches(m):
 f=m.sitio('Cartelera bajo cubierta',-13.41,-16.24,8)
 # Dos postes de fundición y un tejadillo de zinc plegado a dos aguas.
 letrero(f,2.38,1.31,2.047,'programa','esmalte',2,'lamas')
 t=m.lod
 for i in [-1,1]:
  f.box(1.16*i-.043,1.16*i+.043,-.092,.104,.697,2.088,'esmalte',shadow=True)
 for j in [0,1]:
  s=f.sub(a=j*pi)
  s.beam((-1.317,-.34,2.139), (1.317,-.34,2.139),.049,.07,'esmalte',shade=True)
  s.m.prism(s.p([[-1.31,-.34,2.163],[1.31,-.34,2.163],[1.31,0,2.288],[-1.31,0,2.288]]),UP*.036,'azulmar',shade=True)
  if t<=2:
   for x in [-1.17,1.17]:
    s.beam((x,0,1.997),(x,-.289,2.152),.041,.051,'esmalte')
   if t==1:
    for x in np.linspace(-1.28,1.28,9):s.beam((x,-.35,2.195),(x,0,2.325),.017,.02,'cal')
    for z in (.738,2.059):s.box(-1.18,1.18,-.116,-.036,z-.032,z+.032,'esmalte')
 if t<=2:
  f.tube((-1.337,0,2.327),(1.337,0,2.327),.031,'herrumbre',7)
  for x in [-1.15,1.15]:
   f.box(x-.015,x+.015,-.121,-.091,.75,2.05,'herrumbre')
   for z in [.825,1.83]:f.tube((x,-.123,z),(x,-.132,z),.015,'negro',6)
  # Una pequeña ventanilla rasgada, separada de la superficie impresa.
  f.face([(.242,-.053,1.002),(.485,-.053,1.002),(.485,-.053,1.17),(.242,-.053,1.17)],'folio')
  f.face([(.242,-.129,.925),(.485,-.109,.952),(.485,-.053,1.002),(.242,-.053,1.002)],'cal')
def luz_calle(m,x,y,ang,rotura):
 f=m.sitio('Farola de la rampa'if rotura else'Farola del tilo',x,y,ang)
 t=m.lod;h=3.31
 p=m.asentado(f,0,0,.112)
 f.box(-.188,.188,-.188,.188,p,.115,'cantera','concrete',True)
 if t<=2:
  perfil(f,0,0,[(.108,.158),(.16,.158),(.201,.132),(.654,.113),(.72,.131),(.79,.076),(h-.19,.05),(h-.14,.077),(h-.064,.077),(h,.049),(h+.162,.041),(h+.235,.011)],['negro','esmalte','esmalte','negro','herrumbre','esmalte','negro','cal','esmalte','negro','cal'],11 if t==1 else 8)
 else:perfil(f,0,0,[(.10,.14),(.76,.11),(.81,.074),(h+.145,.063)],'esmalte',6)
 f.box(-.107,.107,-.107,.107,.116,.76,None,'castiron',True)
 f.box(-.051,.051,-.051,.051,.76,h,None,'castiron',True)
 if t==1:
  f.box(-.069,.069,-.138,-.114,.242,.53,'negro')
  f.panel(-.06,.06,.252,.52,-.141,'esmalte')
  for z in (.281,.496):f.tube((0,-.139,z),(0,-.159,z),.009,'herrumbre',5)
 for j in range(2):
  r=f.sub(a=j*pi)
  r.beam((0,0,h-.107),(.525,0,h+.075),.064,.066,'esmalte',shade=True)
  if t<=2:
   arco_tubo(r,[(.044,0,h-.386),(.121,0,h-.211),(.218,0,h-.113),(.41,0,h+.036)],.019,'negro',5,up=r.v)
   perfil(r,.524,0,[(h-.012,.048),(h+.117,.069),(h+.133,.105),(h+.177,.127)],'negro',9)
  if rotura and j==0:
   if t<=2:
    r.tube((.524,0,h+.168),(.524,0,h+.278),.037,'herrumbre',7)
    r.tube((.524,0,h+.20),(.461,0,h+.304),.007,'goma',5)
   continue
  if t==1:pro=[(.168,.095),(.21,.149),(.312,.197),(.39,.202),(.466,.169),(.512,.11),(.533,.019)]
  else:pro=[(.166,.098),(.30,.201),(.437,.184),(.53,.047)]
  perfil(r,.524,0,[(h+z,d)for z,d in pro],'cal',12 if t<=2 else 6)
  r.box(.377,.663,-.121,.121,h+.215,h+.477,None,None,True)
  if t<=2:
   perfil(r,.524,0,[(h+.487,.148),(h+.509,.152),(h+.558,.04)],'esmalte',10)
def jardinera(m,x,y,ang,n,sem):
 f=m.sitio(n,x,y,ang)
 t=m.lod
 # Alero biselado con tierra vista. Las plantas se acumulan en un extremo.
 fo=(-1.128,1.128,-.415,.415);alto=.427
 z=m.asentado(f,0,0,.074)
 f.box(-.915,.915,-.313,.313,z,.12,'canto','concrete',True)
 f.box(-1.05,1.05,-.36,.36,.10,.316,'cantera','concrete',True)
 if t>=3:
  f.box(-1.105,1.105,-.395,.395,.273,alto,'cantera')
  return
 for j in range(2):
  r=f.sub(a=j*pi)
  r.box(-1.101,1.101,-.412,-.322,.233,alto,'cantera',shadow=True)
  r.box(1.004,1.101,-.32,.32,.231,alto,'canto')
  r.box(-1.13,1.13,-.439,-.31,alto-.046,alto+.012,'canto')
  r.box(.985,1.13,-.31,.31,alto-.044,alto+.012,'cantera')
  if t==1:
   for a in range(14):
    u=-1.01+.155*a
    if sem==71 and j==0 and a in (2,3):continue
    r.box(u-.036,u+.036,-.435,-.409,.255,.37,'canto')
 f.box(-1,1,-.324,.324,.307,.36,'tierra')
 f.box(-1.08,1.08,-.41,.41,.32,.43,None,'concrete',True)
 rg=np.random.default_rng(sem)
 for j in range(62):
  X=rg.uniform(-.936,.936);Y=rg.uniform(-.278,.278)
  H=rg.uniform(.132,.435)*(1.+.18*math.sin(4.5*X))*(.85 if sem==71 else 1.05)
  id=int(rg.choice([0,2,3,7,10,12,14,15]if X>.48 or sem==71 else [1,3,4,5,6,8,11,13,14]))
  az=rg.uniform(0,pi)
  if t==1 or j%3==0:brote(m,*f.pt(X,Y,.32),H*1.03,H,az,id,2 if t==1 else 1)
def asiento(f):
 # La parte de atrás se ensancha sobre dos muelles. Cuero vuelto bajo la nariz.
 a=[(-.145,.0),(-.132,-.064),(-.095,-.083),(-.042,-.079),(.029,-.043),(.113,-.031),(.144,-.016),(.148,0)]
 p=a+[(x,-y) for x,y in a[1:-1][::-1]]
 niveles=[(.879,.79),(.895,1.),(.922,.941),(.935,.765)]
 v=[f.p([(-.168+x*s,y*s,z-.016*max(0,x/.151))for x,y in p])for z,s in niveles]
 c=f.pt(-.168,0,.904)
 for i in range(len(p)):
  j=(i+1)%len(p)
  for u,w in pairwise(v):
   cara=np.asarray([u[i],u[j],w[j],w[i]])
   f.m.face(cara,'goma',cara.mean(0)-c)
  for t,d in [(0,-1),(-1,1)]:
   f.m.face([v[t][i],v[t][j],f.pt(-.168,0,niveles[t][0]+.003*d)],'goma',UP*d)
 if f.m.lod==1:
  for s in (-1,1):
   f.tube((-.161,0,.828),(-.236,.047*s,.839),.009,'negro',6)
   perfil(f,-.236,.047*s,[(.831,.018),(.848,.021),(.858,.015),(.876,.019),(.883,.018)],'herrumbre',7)
def guardabarros(f,x,z,trasero):
 a,b=(-.394,2.733) if trasero else (1.14,3.54)
 # La chapa abraza el neumático sin atravesarlo.
 sec=[(-.032,.349),(-.022,.364),(.022,.364),(.032,.349)]
 arcos=np.linspace(a,b,17 if trasero else 13)
 perfiles=[f.p([(x+r*cos(t),y,z+r*sin(t)) for y,r in sec])for t in arcos]
 for t,u,v in zip(arcos,perfiles,perfiles[1:]):
  for j in range(3):
   q=np.array([u[j],v[j],v[j+1],u[j+1]])
   d=f.u*cos(t)+UP*sin(t)
   f.m.face(q,'esmalte',d)
   f.m.face(q-.002*d,'herrumbre',-d)
 for s in (-1,1):
  a=2.997 if trasero else 3.362
  f.tube((x,.049*s,z),(x+.358*cos(a),.026*s,z+.358*sin(a)),.004,'cal',4)
def ciclista(f):
 m=f.m;t=m.lod
 for j in (0,1):
  x=-.53+j*1.088;X,Y,_=f.pt(x,0,0);base=vivo(m.k,X,Y)-f.o[2];z=.341+base
  n=32 if t==1 else 16
  pts=[(x+.319*cos(v),0,z+.319*sin(v)) for v in np.arange(n)*2*pi/n]
  arco_tubo(f,pts,.024,'goma',6 if t==1 else 5,True,f.v)
  if t==1:
   arco_tubo(f,[(x+.293*cos(v),0,z+.293*sin(v))for v in np.arange(n)*2*pi/n],.009,'cal',4,True,f.v)
   for k in range(16):
    a=k*pi/8
    f.beam((x,.035*(-1)**k,z),(x+cos(a)*.292,0,z+sin(a)*.292),.003,.003,'herrumbre')
   guardabarros(f,x,z,not j)
  f.tube((x,-.062,z),(x,.062,z),.03,'goma',8)
  for s in (-1,1):
   pata=(x,.049*s,z)
   if not j:
    arco_tubo(f,[pata,(-.138,.043*s,.301),(-.08,0,.297)],.011,'esmalte',5,False,f.v)
    arco_tubo(f,[pata,(-.217,.044*s,.69),(-.139,0,.761)],.012,'esmalte',5,False,f.v)
   else:arco_tubo(f,[pata,(.493,.047*s,z+.057),(.413,.047*s,.707),(.395,0,.745)],.014,'esmalte',6,False,f.v)
 for a,b in [((-.08,0,.297),(-.164,0,.894)),((-.142,0,.765),(.388,0,.797)),((-.08,0,.297),(.407,0,.713)),((.401,0,.705),(.349,0,1.02))]:
  f.tube(a,b,.021,'esmalte',7 if t==1 else 5)
 asiento(f)
 arco_tubo(f,[(.197,-.264,1.01),(.312,-.223,.992),(.37,-.115,.992),(.37,.115,.992),(.312,.223,.992),(.197,.264,1.01)],.014,'cal',6)
 f.tube((.363,0,.984),(.367,0,1.01),.025,'negro',8)
 if t==1:
  f.tube((-.08,-.08,.297),(-.08,.08,.297),.029,'negro',7)
  f.tube((-.08,-.065,.297),(-.08,-.051,.297),.096,'herrumbre',14)
  for s in (-1,1):
   f.tube((.30,.228*s,.994),(.174,.272*s,1.015),.022,'goma',7)
   f.tube((-.08,.066*s,.297),(.088*s-.08,.092*s,.297+s*.112),.012,'negro',5)
   f.box(.088*s-.129,.088*s-.031,.086*s,.177*s,.28+s*.112,.312+s*.112,'goma')
   f.tube((.31,.221*s,.983),(.344,.302*s,.942),.007,'negro',6)
  for h in (.202,.392):f.beam((-.526,-.057,.325),(-.08,-.057,h),.009,.008,'negro')
  # Foco delantero, cable de freno y pata de cabra que carga contra la tierra.
  f.tube((.386,0,.845),(.471,0,.847),.018,'negro',6)
  f.tube((.433,0,.86),(.523,0,.86),.032,'herrumbre',9,.054)
  f.tube((.523,0,.86),(.533,0,.86),.048,'cal',9)
  arco_tubo(f,[(.314,.225,.984),(.423,.211,.96),(.51,.139,.929),(.518,.073,.816),(.469,.051,.747),(.405,.041,.691)],.005,'negro',4,False,f.v)
  z=m.asentado(f,-.238,.191,.014)
  f.tube((-.122,.026,.29),(-.238,.191,z),.013,'negro',6)
  f.box(-.268,-.211,.172,.209,z,z+.034,'goma')
def bicicleta(m):
 f=m.sitio('Aparcabicis del ala baja',-18.42,-12.63,5)
 l=m.lod
 for i in range(3):
  x=-1.05+1.05*i
  for s in (-1,1):
   y=s*.43
   z=m.asentado(f,x,y,.095)
   f.tube((x,y,z),(x,y,.686),.032,'herrumbre',8 if l==1 else 5)
   f.box(x-.04,x+.04,y-.04,y+.04,z,.689,None,'metalplate',True)
   if l<=2:f.tube((x,y,z),(x,y,.084),.066,'cantera',8)
  f.tube((x,-.44,.68),(x,.44,.68),.032,'esmalte',7)
  f.box(x-.036,x+.036,-.435,.435,.62,.707,None,'metalplate',True)
 if l<=2:
  g=f.sub(x=.238,y=-.024,a=radians(-86.5))
  ciclista(g)
  # Linga rodeando tanto el tubo horizontal del cuadro como el arco del soporte.
  arco_tubo(f,[(-.043,.089,.709),(-.029,.084,.646),(.068,.081,.597),(.2,.07,.622),(.283,.044,.687),
   (.288,.027,.77),(.263,.015,.805),(.222,.014,.818),(.132,.031,.765),(.033,.06,.722),(-.008,.076,.723)],.011,'negro',6,True)
  f.tube((.118,.076,.609),(.173,.072,.617),.025,'cal',7)
 f.box(.114,.334,-.922,.875,.062,.827,None,'metalplate',True)
def bultos(m):
 f=m.sitio('Cajas del escenario',6.26,13.835,176)
 f=f.sub(z=-.009)
 caja_embalada(f,1.77,.68,.78,'bodega')
 if m.lod<=2:
  g=f.sub(.22,.011,.819,.029)
  caja_embalada(g,1.10,.64,.44,None,False)
 f=m.sitio('Bastidores del teatro',8.23,13.96,-175)
 # Bastidores recostados sobre la bancada de sus pies.
 f.box(-.67,.67,-.23,.23,m.asentado(f,0,0,.053),.128,'pino','wood',True)
 f.box(-.579,.579,-.126,.21,.128,1.394,None,'wood',True)
 for j in range(2 if m.lod<=2 else 1):
  x0=-.54-j*.03;y0=-.16+.096*j;d=1.1-.12*j;b=1.405+.137*j
  for x in (x0,x0+d):f.beam((x,y0,.11),(x,y0+.26,b),.046,.048,'tablilla')
  for t in (0.,.35,1.):
   f.beam((x0,y0+t*.26,.12+t*(b-.12)),(x0+d,y0+t*.26,.12+t*(b-.12)),.056,.048,'pino')
  if m.lod==1:f.beam((x0,y0,.12),(x0+d,y0+.26,b),.028,.051,'lamas')
def sala(m):
 afiches(m)
 luz_calle(m,-11.59,-17.726,1,True)
 luz_calle(m,1.412,-18.483,-2,False)
 jardinera(m,-14.53,-21.035,-4,'Macetero de la parada',71)
 jardinera(m,3.285,-18.456,2,'Macetero del tilo',72)
 bicicleta(m);bultos(m)
 f=m.sitio('Señal del paso del huerto',16.937,-4.291,64)
 letrero(f,1.07,.343,1.87,'puerta','esmalte')
if __name__=='__main__':
 for i in range(1,5):
  m=Barrio(i,'B01')
  colocar_suelo(m);sala(m)
  print(i,m.info()['tris'],len(m.solids),len(m.shadows))
