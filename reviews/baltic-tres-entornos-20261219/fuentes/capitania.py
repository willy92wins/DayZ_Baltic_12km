"""Material de ribera y servicio. Las entradas y el paseo siguen siendo accesibles."""
from mobiliario import *
def aro(f):
 m=f.m;l=m.lod
 # Aro de salvamento, cuatro zonas reflectantes con retén y línea exterior.
 nx=[32,24,16,12][l-1];d=.335
 ang=np.arange(nx)*2*pi/nx
 tr=[(.005+d*cos(t),-.168,1.164+d*sin(t))for t in ang]
 al=['cal'if abs(cos((t+pi/nx)*2))>.903 else 'salva'for t in ang]
 arco_tubo(f,tr,.074,al,9 if l==1 else 6,True,f.v)
 if l<=2:
  pts=[(.005+.438*cos(t),-.178,1.164+.438*sin(t)-.016*sin(2*t)**2)for t in ang]
  arco_tubo(f,pts,.012,'cabo',5,True,f.v)
  for t in (0.,pi*.5,pi,pi*1.5):
   a=(.005+.335*cos(t),-.198,1.164+.335*sin(t));b=(.005+.438*cos(t),-.184,1.164+.438*sin(t))
   f.tube(a,b,.017,'cal',5)
  for x in (-.161,.171):
   f.box(x-.015,x+.015,-.246,-.05,1.318,1.354,'negro')
   f.box(x-.015,x+.015,-.265,-.24,1.318,1.427,'herrumbre')
def salvamento(m):
 f=m.sitio('Poste de salvamento',-11.42,-8.617,-14)
 for x in (-.316,.316):
  z=m.asentado(f,x,.032,.102)
  f.box(x-.041,x+.041,0.,.079,z,1.99,'cal','metalplate',True)
  f.box(x-.092,x+.092,-.041,.124,z+.032,z+.211,'cantera')
 f.box(-.489,.489,-.059,.001,.641,1.688,'azulmar','wood',True)
 f.box(-.59,.59,-.068,.022,1.742,1.963,'azulmar','metalplate',True)
 f.panel(-.576,.576,1.753,1.955,-.075,'aros')
 f.box(-.604,.604,-.172,.123,1.968,2.012,'cal',shadow=True)
 if m.lod==1:
  for x in (-.425,.425):
   for z in (.704,1.625):f.tube((x,-.068,z),(x,-.058,z),.014,'herrumbre',6)
  f.panel(-.241,.241,.947,1.401,-.062,'ancla')
 aro(f)
def amarre(f):
 l=f.m.lod
 f.box(-.38,.38,-.256,.256,-.11,.104,'canto','concrete',True)
 f.box(-.319,.319,-.199,.199,.104,.160,'negro','castiron',True)
 for j in [-1,1]:
  x=.16*j
  perfil(f,x,0,[(.157,.112),(.207,.099),(.399,.093),(.43,.139),(.48,.141),(.50,.119)],['negro','herrumbre','negro','negro','herrumbre'],10 if l<=2 else 6)
  f.box(x-.09,x+.09,-.093,.093,.162,.477,None,'castiron',True)
  if l==1:
   for s in (-1,1):f.tube((j*.248,.142*s,.153),(j*.248,.142*s,.178),.019,'herrumbre',6)
def nivelar(f,x,y,z):return f.m.asentado(f,x,y,0)+z
def cabo_recogido(f,radio=.44,n=5):
 l=f.m.lod
 if l>2:return
 pas=19 if l==1 else 13
 pts=[]
 # Los senos se apoyan en el suelo de cada lado sin atravesar la base de las bitas.
 for i in range((n if l==1 else 2)*pas):
  t=i*(2*pi/pas);r=radio-.038*i/pas
  x=r*cos(t);y=.68*r*sin(t)
  pts.append((x,y,nivelar(f,x,y,.018+.006*sin(2*t))))
 arco_tubo(f,pts,.016,'cabo',5,False)
def baranda(m):
 f=m.sitio('Defensa del paseo',.205,-14.396,-1)
 # Tramo corto donde el borde cae hacia la arena. Módulos abiertos a ambos lados.
 for j in (0,1,2):
  x=1.68*j;z=m.asentado(f,x,0,.142)
  f.box(x-.148,x+.148,-.143,.143,z,z+.267,'cantera','concrete',True)
  f.tube((x,0,z+.268),(x,0,.875),.052,'azulmar',9 if m.lod==1 else 6)
  if m.lod<=2:
   f.box(x-.11,x+.11,-.11,.11,z+.267,z+.29,'herrumbre')
   f.tube((x,0,.66),(x,0,.81),.054,'cal',8)
  f.box(x-.046,x+.046,-.048,.048,z+.254,.87,None,'metalplate',True)
 for h in (.442,.875):
  f.tube((-.093,0,h),(3.451,0,h),.059 if h>.5 else .026,'azulmar',9 if m.lod==1 else 6)
  f.box(-.066,3.407,-.037,.037,h-.034,h+.034,None,'metalplate',True)
def foco(m,x,y,t,h):
 f=m.sitio('Luz de descarga'if m.k=='U02'else'Luz del varadero',x,y,t)
 l=m.lod
 z=m.asentado(f,0,0,.171)
 base='azulmar' if m.k=='U01' else 'herrumbre'
 perfil(f,0,0,[(z,.237),(.227,.203),(.296,.158)],'canto',9)
 f.box(-.168,.168,-.168,.168,z,.277,None,'concrete',True)
 perfil(f,0,0,[(.296,.116),(.456,.116),(1.39,.097),(1.48,.069),(h,.049),(h+.102,.05)],base,9 if l==1 else 6)
 f.box(-.077,.077,-.077,.077,.28,h,None,'metalplate',True)
 if l<=2:
  for v in (.73,1.13):f.tube((0,0,v),(0,0,v+.151),.116,'cal'if m.k=='U01'else'ocre',10)
  f.box(-.12,.12,-.151,-.061,.56,.931,'azulmar'if m.k=='U01'else'negro')
  if l==1:
   f.panel(-.096,.096,.598,.783,-.153,'ancla' if m.k=='U01'else 'tablilla3')
   f.tube((-.077,-.066,.119),(-.08,-.075,.598),.023,'negro',7)
 f.beam((0,0,h-.19),(.735,0,h+.062),.058,.064,base,shade=True)
 f.beam((.735,0,h+.062),(1.225,0,h+.062),.062,.07,base,shade=True)
 if l<=2:f.tube((0,0,h-.687),(.665,0,h+.034),.018,'herrumbre',6)
 # Campana industrial y soporte de cable visible desde abajo.
 perfil(f,1.155,0,[(h-.425,.242),(h-.4,.241),(h-.289,.124),(h-.2,.09),(h-.14,.091),(h-.112,.064)],['negro',base,base,'negro','herrumbre'],10 if l<=2 else 6)
 perfil(f,1.155,0,[(h-.529,.053),(h-.448,.163),(h-.421,.163)],'cal',9)
 f.tube((1.155,0,h-.16),(1.155,0,h+.074),.036,'negro',7)
 f.box(.996,1.314,-.14,.14,h-.42,h-.242,None,None,True)
 if l==1:
  arco_tubo(f,[(0,.023,h+.072),(.18,.044,h+.14),(.792,.04,h+.111),(1.179,.035,h+.116),(1.256,.058,h-.027),(1.19,.028,h-.131)],.012,'goma')
  for a in range(5):
   u=f.sub(1.155,0,h,a*2*pi/5)
   u.tube((.208,0,-.418),(.089,0,-.543),.007,'negro',4)

def percha(m):
 # Defensas de embarcación en el tendedero de los prácticos. Una boya se desinfló.
 f=m.sitio('Tendedero de defensas',-6.57,8.361,183)
 n=9 if m.lod<=2 else 6
 for s in (-1,1):
  x=1.176*s
  z=m.asentado(f,x,0,.074)
  f.box(x-.103,x+.103,-.381,.384,z,.115,'tablilla','wood',True)
  f.box(x-.046,x+.046,-.036,.039,.114,1.719,'azulmar','metalplate',True)
  for t in (-1,1):
   f.beam((x,t*.297,.114),(x,0,.628),.053,.052,'herrumbre')
  if m.lod<=2:
   f.tube((x,-.052,1.55),(x,.042,1.55),.024,'negro',6)
 f.box(-1.301,1.301,-.051,.045,1.54,1.619,'cal','metalplate',True)
 for j,(x,cota,r,tex) in enumerate([(-.84,.311,.175,'cal'),(-.398,.479,.155,'salva'),(.343,.324,.204,'cal'),(.832,.691,.151,'azulmar')]):
  h=.641 if j!=3 else .352
  p=[(0.,.26*r),(.073,.73*r),(.159,.96*r),(h*.53,r),(h-.126,.99*r),(h-.058,.79*r),(h,.28*r),(h+.07,.25*r)]
  perfil(f,x,-.037,[(cota+z,d)for z,d in p],['azulmar',tex,tex,tex,tex,'cal','negro'],n)
  f.box(x-.78*r,x+.78*r,-.037-r*.77,-.037+r*.77,cota+.072,cota+h-.04,None,'rubber',True)
  f.tube((x,-.037,cota+h+.067),(x,-.076,1.565),.018,'cabo',5)
  if m.lod<=2:
   arco_tubo(f,[(x,-.076,1.512),(x,-.076,1.619),(x,.024,1.633),(x,.076,1.6),(x,.076,1.37),(x+.007,.108,1.302)],.017,'cabo',5,False,f.u)
   f.tube((x-.017,.108,1.319),(x+.019,.108,1.319),.028,'cabo',6)
   if m.lod==1:f.tube((x,-.037,cota+h*.46),(x,-.037,cota+h*.566),r+.004,'azulmar' if j!=3 else'cal',n)
def pertrechos(m):
 f=m.sitio('Efectos navales',-8.98,8.624,173)
 f=f.sub(z=-.012)
 caja_embalada(f,1.466,.951,.685,'numeros',False,'tablilla','azulmar')
 if m.lod<=2:
  g=f.sub(-.223,-.01,.724,.025)
  caja_embalada(g,.863,.918,.419,None,False,'pino','cal')
  if m.lod==1:
   g.box(-.174,.174,-.502,-.454,.072,.362,'azulmar')
   g.panel(-.163,.163,.078,.352,-.505,'ancla')
 g=m.sitio('Aparejo en tierra',-8.38,9.561,-132)
 cabo_recogido(g,.433,4)
 # La placa se lee al llegar desde las casas de pescadores.
 f=m.sitio('Cuadro de turnos',-12.14,9.852,-130)
 letrero(f,1.846,.981,1.981,'turnos','azulmar',2,'cal')
def servicio(m):
 # Caseta de cabos. Bita de repuesto y herrajes sobre durmientes junto a la barca.
 f=m.sitio('Herrajes del varadero',15.17,-8.541,-9)
 for x in (-.283,.266):
  z=m.asentado(f,x,0,.057)
  f.box(x-.071,x+.071,-.338,.338,z,.127,'tablilla','wood',True)
 amarre(f.sub(z=.237))
 g=m.sitio('Cabo del varadero',16.28,-8.593,8)
 cabo_recogido(g,.526)
 if m.lod<=2:
  pts=[(-.008,-.37),(-.98,-.40),(-1.34,-.51),(-1.781,-.424),(-1.85,-.129),(-1.73,.227)]
  arco_tubo(g,[(x,y,nivelar(g,x,y,.019))for x,y in pts],.017,'cabo',5)
def rada(m):
 salvamento(m)
 baranda(m)
 foco(m,-1.842,-10.117,-83,4.52)
 percha(m)
 pertrechos(m)
 servicio(m)
