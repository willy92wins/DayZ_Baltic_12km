"""Rótulo de chapa plegada, marquesinas, evacuación de aguas y herrajes de los dos frentes."""
from forma_k import *
def letras(f):
 # Las cinco letras son volúmenes independientes sobre largueros de hierro.
 m=f.m
 c='huesoK'
 for z in [.18,.68]:f.box(-2.51,2.51,.121,.198,z-.044,z+.041,'hierroK',None,True)
 for x in [-2.26,-1.05,0,1.03,2.24]:
  f.box(x-.04,x+.04,.184,.259,-.13,.702,'cobreK')
  viga(f,(x,.212,.548),(x,.873,-.111),.046,.044,'hierroK')
 def bar(x,X,z,Z):f.box(x,X,.0,.118,z,Z,c,None,True)
 def medio(x,z,R):
  for a,b in pairwise(np.linspace(-pi/2,pi/2,19 if m.lod==1 else 9)):
   f.section([(x+r*cos(t),z+r*sin(t)) for r,t in ((R-.132,a),(R,a),(R,b),(R-.132,b))],0.,.118,[c,c,None,c,None,c],None,True)
 # Р
 bar(-2.316,-2.163,.0,.889)
 for z in [.366,.757]:bar(-2.163,-1.951,z,z+.132)
 medio(-1.951,.6275,.2615)
 # Ы
 bar(-1.435,-1.281,0,.889)
 for z in [0.,.377]:bar(-1.281,-1.098,z,z+.132)
 medio(-1.098,.2545,.2545)
 bar(-.761,-.613,0,.889)
 # Н
 for x in [-.338,.193]:bar(x,x+.152,0,.889)
 bar(-.186,.193,.374,.517)
 # О
 for t,u in pairwise(np.linspace(0,2*pi,41 if m.lod==1 else 17)):
  f.section([(.988+rx*cos(a),.445+ry*sin(a))for rx,ry,a in [(.236,.326,t),(.384,.46,t),(.384,.46,u),(.236,.326,u)]],0.,.118,[c,c,None,c,None,c],None,True)
 # К
 bar(1.634,1.789,0,.889)
 for pts in [[(1.789,.352),(1.789,.546),(2.12,.889),(2.31,.889)],[(1.834,.408),(1.943,.525),(2.357,.0),(2.158,.0)]]:f.section(pts,0,.118,c,None,True)
 if m.lod<=2:
  for s in (-1,1):
   x=2.75*s
   viga(f,(x,.082,.0),(x,.082,.794),.046,.045,'senialK')
   for j in range(3):
    for d in (-1,1):
     z=.14+j*.18
     f.section([(x,z),(x+d*.169,z+.12),(x+d*.199,z+.271),(x+d*.04,z+.16)],.04,.111,'senialK')
   f.section([(x,.632),(x-.065,.754),(x,.932),(x+.065,.754)],.04,.111,'senialK')
   f.box(x-.238,x+.238,.137,.199,.154,.216,'hierroK')
   f.box(x-.29,x+.29,.170,.223,-.096,-.019,'cobreK')
def visera(f,an,prof,h,H,t='verdeK',largueros=()):
 m=f.m
 m.prism(f.p([[-an,-prof,h],[an,-prof,h],[an,.011,H],[-an,.011,H]]),UP*.119,'zincK','metalplate',True)
 f.box(-an-.025,an+.025,-prof-.061,-prof+.092,h-.132,h+.139,t,None,True)
 if m.lod>3:return
 for x in (-an,an,*largueros):
  viga(f,(x,-prof,h-.074),(x,0,H-.074),.088,.151,t,None,True)
  if abs(x)!=an:
   f.box(x-.08,x+.08,-.212,.007,H-.936,H+.142,'hierroK')
   viga(f,(x,-.167,H-.83),(x,-prof*.768,h-.048),.083,.095,'aceroK')
   if m.lod==1:pernos(f,[(x,H-.868),(x,H-.46)],-.215,.032)
 if m.lod<=2:
  f.box(-an-.05,an+.05,-prof-.077,-prof-.049,h+.043,h+.133,'sillarK')
  for s in (-1,1):viga(f,(an*s,-prof-.063,h+.091),(an*s,0,H+.091),.114,.112,'aceroK')
def entrada(m):
 f=m.en('Pórtico del mercado',0,-6.2)
 visera(f,3.148,2.185,3.105,3.325,'verdeK',(-2.153,2.153))
 for s in (-1,1):
  x=2.14*s
  f.box(x-.122,x+.122,-1.561,-1.321,-.386,3.114,'verdeK','iron',True)
  f.box(x-.207,x+.207,-1.651,-1.227,-.405,.398,'sillarK','concrete')
  if m.lod<=3:
   f.box(x-.236,x+.236,-1.68,-1.197,.353,.474,'molduraK')
   f.box(x-.249,x+.249,-1.682,-1.196,2.743,2.861,'cobreK')
   viga(f,(x,-1.44,2.311),(x+.663*s,-1.44,3.056),.114,.12,'verdeK')
   if m.lod<=2:f.box(x-.034,x+.034,-1.582,-1.54,.48,2.731,'huesoK')
  if m.lod==1:
   for z in [.641,2.58]:
    f.box(x-.135,x+.135,-1.59,-1.307,z,z+.103,'aceroK')
    pernos(f,[(x-.082,z+.05),(x+.082,z+.05)],-1.594)
 placa(f,0,-2.302,3.011,3.632,.394,'ciudad','verdeK',.146)
 if m.lod<=3:
  m.group='РЫНОК · letras y espigas'
  letras(f.sub(0,-1.974,3.329))
 else:placa(f,0,-1.97,3.713,5.377,.893,'nombre','verdeK',.18)
 if m.lod<=2:
  placa(f,2.129,-1.652,1.673,.514,.347,'placa','aceroK',.082)
  placa(f,-2.138,-1.65,1.756,.39,.39,'sello','verdeK',.08)
 f=m.en('Salida a la ribera',0,6.20,0.,180)
 visera(f,2.326,1.49,3.028,3.207,'verdeK',[-1.987,1.987])
 placa(f,0,-1.614,3.02,2.79,.366,'nombre','verdeK',.124)
 f=m.en('Salida de proveedores',-12,0,0,-90)
 visera(f,2.34,1.32,3.71,3.889,'colaK',[-2.045,2.045])
 if m.lod<=3:placa(f,0,-1.416,3.679,2.414,.387,'sector','verdeK',.142)
def voladizo(m):
 f=m.en('Cubierto de andén',0,-4.2)
 visera(f,12.12,2.42,3.948,4.369,'colaK',[-11.46,-7.2,-2.4,2.4,7.2,11.46])
 placa(f,0,-2.59,3.874,6.71,.716,'vias','verdeK',.137)
 for j,x in enumerate([-4.81,4.81]):
  if m.lod<=3:
   placa(f,x,-2.552,3.579,.642,.642,['uno','dos'][j],'aceroK',.11)
   f.box(x-.039,x+.039,-2.473,-2.424,3.88,4.01,'cobreK')
   for s in (-1,1):
    a=x+1.69*s
    f.box(a-.071,a+.071,-.449,-.365,.04,1.64,'senialK','iron')
    if m.lod==1:
     for z in [.166,.576,.986,1.396]:
      f.section([(-.07+a,z),(.07+a,z+.068),(.07+a,z+.20),(-.07+a,z+.132)],-.46,-.446,'grafitoK')
   if m.lod<=2:placa(f,x+2.142,-.403,1.63,.465,.456,'sello','colaK',.083)
 f=m.en('Cubierto del patio',0,4.2,0,180)
 visera(f,3.94,1.88,3.834,4.163,'verdeK',[-2.43,2.43])
 placa(f,0,-1.978,3.755,3.17,.54,'sector','verdeK',.107)
def canalon(m):
 mk=m.k=='K01'
 if m.lod>3:return
 wd,h=(6.2,4.55)if mk else (4.2,4.475)
 prof=.512 if mk else .578
 for j,sg in enumerate([-1,1]):
  f=m.en('Bajantes y gárgolas',0,sg*wd,0,180*j)
  f.box(-12.516,12.516,-prof-.081,-prof+.082,h-.067,h+.033,'aceroK')
  for s in (-1,1):
   if m.k=='K02'and j==1 and s==1:continue
   x=s*11.311
   b=.207 if not mk else (-.17 if j==0 else -.40)
   pts=[(x,-prof,h-.017),(x,-prof,h-.21),(x,-.237,h-.557),(x,-.237,b+.273),(x,-.515,b+.165)]
   if not mk and j==0:
    # Salva el alero de vía por su testero.
    x=s*12.23
    pts=[(s*12.45,-prof,h-.045),(s*12.443,-prof,h-.31),(x,-.227,h-.595),(x,-.227,b+.262),(x,-.46,b+.154)]
   arco_tubo(f,pts,.079,'aceroK',8 if m.lod==1 else 5)
   if m.lod<=2:
    for z in [.84,2.42,3.44]:
     f.tube((x,-.23,z),(x,-.23,z+.078),.094,'cobreK',8)
     f.box(x-.119,x+.119,-.23,.023,z+.013,z+.063,'hierroK')
    f.tube(pts[0],pts[1],.17,'verdeK',7,.091,False)
    rastro(f,x,.51,-.008,.55,2.1,'humedad')
def porches(m):
 if m.k=='K01':entrada(m)
 else:voladizo(m)
 canalon(m)
