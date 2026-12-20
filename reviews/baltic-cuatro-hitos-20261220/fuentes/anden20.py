from cubierta20 import *
from trazas20 import *
def rampa(m,q,g,esp,t='sillarK',material='concrete_ext'):
 m.group=g;q=np.array(q)
 m.roadface(q,material)
 m.prism(q-[0,0,.003],[0.,0.,-esp],t,'concrete',True)
def estacion(m):
 f=m.en('Basamento de mampostería del andén')
 f.box(-7.922,7.922,-7.344,3.638,-.964,-.054,'sillarK','concrete',True)
 for s in (-1,1):
  a,b=sorted([s*7.88,s*8.533])
  f.box(a,b,-6.67,-3.95,-.862,.003,'sillarK','concrete',True)
  # Las dos rampas empalman con las aristas exteriores del último peldaño.
  pie=-.575 if s==-1 else -.518
  q=np.array([[8.54*s,-6.67,.022],[8.54*s,-3.95,.022],[13.94*s,-3.95,pie],[13.94*s,-6.67,pie]])
  rampa(m,q,'Salida lateral de la estación',.467)
  if m.lod<4:
   f.box(a,b,-7.327,-6.783,-.955,.294,'sillarK','concrete',True)
   f.box(a-.012,b+.012,-7.343,-6.752,.28,.355,'muelleK')
   for y in (-6.715,-3.9):
    f.beam((8.57*s,y,.005),(13.94*s,y,pie-.016),.091,.118,'sillarK')
   if m.lod<3:
    for t in (1.66,3.29):
     x=(8.54+t)*s;sobre=.022+(pie-.022)*t/5.4;f.box(x-.015,x+.015,-6.663,-3.96,sobre-.021,sobre+.003,'grafitoK')
  if m.lod==1:
   for j in range(3):
    x=1.645+2.812*j
    f.box(x*s-.037,x*s+.037,-7.371,-7.332,-.538,-.081,'colaK')
   for j in np.arange(6):
    x=s*(.681+1.289*j)
    f.panel(x-.56,x+.56,-.63,-.079,-7.349,'humedad')
 # Plataforma estrecha de sacas sin invadir el andén incorporado al edificio.
 f=m.en('Báscula y equipaje',-10.54,1.37,0.,-6.)
 a=suelo(A,[-10.54,1.37])-A.y
 f.box(-1.32,1.32,-.657,.657,a-.244,a+.143,'maderaK','wood',True)
 f.box(-1.21,.17,-.55,.517,a+.139,a+1.14,'puertaK','wood',True)
 f.box(.201,1.152,-.51,.592,a+.141,a+.714,'maderaK','wood',True)
 if m.lod<3:
  for x in (-1.104,.043,.33,1.056):
   z=a+(1.156 if x<.15 else .73)
   f.box(x-.041,x+.041,-.603,.598,a+.133,z,'hierroK')
  for h in (.172,1.101):f.box(-1.209,.181,-.593,-.508,a+h-.021,a+h+.027,'colaK')
def mga(m):
 # El camino se encuentra con el peldaño construido de 13,2 cm y la escalera exterior.
 rampa(m,[[-5.65,-7.76,.10],[5.65,-7.76,.10],[5.65,-10.51,.000],[-5.65,-10.51,.000]],'Enrase del pórtico',.174,'muelleK')
 rampa(m,[[17.74,8.94,.101],[17.74,10.64,.101],[19.9,10.64,-.037],[19.9,8.94,-.037]],'Pie de escalera',.201)
 # El CTC sale por X=8,22 en el paño norte. El pavimento acaba a +0,101 en Z=5,75.
 rampa(m,[[9.485,5.747,.099],[6.961,5.747,.099],[6.961,8.52,-.020],[9.485,8.52,-.020]],'Salida a las vías',.169,'sillarK')
 if m.lod<=2:
  m.group='Junta de retracción'
  m.beam([6.965,7.159,.0308],[9.479,7.159,.0308],.023,.014,'grafitoK')
  for i in range(-2,3):
   q=i*2.235
   m.group='Despiece de la acera'
   m.beam([q,-7.77,.094],[q,-10.5,-.006],.032,.016,'grafitoK')
 # Los armarios de agujas flanquean el borde del camino de servicio.
 for j,(x,y)in enumerate([(-15.76,14.04),(-14.53,14.06),(-12.72,14.08)]):
  z=suelo(M,[x,y])-M.y
  f=m.en('Cuadro de relés '+str(j),x,y,z,178.+j*1.63)
  f.box(-.586,.586,-.443,.404,-.27,.275,'sillarK','concrete',True)
  f.box(-.51,.51,-.338,.347,.268,1.812,'verdeK','iron',True)
  f.box(-.572,.572,-.392,.408,1.787,1.86,'hierroK',None,True)
  if m.lod>2:continue
  f.box(-.457,.473,-.375,-.33,.293,1.737,'puertaK')
  for h in (1.344,1.416,1.488,1.56):
   f.box(-.348,.348,-.398,-.372,h,h+.033,'hierroK')
  f.box(.357,.398,-.424,-.352,.839,1.123,'aceroK')
  f.box(-.279,.163,-.386,-.362,.79,.946,'huesoK')
  if m.lod==1:
   for a in range(j+1):f.box(-.123+a*.063,-.097+a*.063,-.389,-.381,.814,.92,'grafitoK')
   f.panel(-.452,.454,.302,.733,-.38,'salitre')
   f.tube((0.,.213,.416),(0.,.477,.416),.051,'colaK',8)
   f.tube((0.,.468,.431),(0.,.468,-.144),.051,'hierroK',8)
  if j and m.lod<4:f.box(-1.368,-.44,-.093,.138,-.036,.131,'sillarK','concrete')
def banca(m,l,p,g,n):
 x,y=p;z=suelo(l,p)-l.y
 f=m.en(n,x,y,z,g)
 for a in (-.88,.88):
  f.box(a-.084,a+.084,-.316,.316,-.394,.776,'colaK','wood',True)
  f.box(a-.124,a+.124,-.489,.489,.701,.788,'maderaK')
 for j in range(4 if m.lod<3 else 1):
  b=.218 if m.lod<3 else .90
  f.box(-1.266,1.27,-.45+j*.228,-.45+j*.228+b,.787,.881,'maderaK',None,True)
 f.box(-1.261,1.266,-.442,.452,.761,.88,None,'wood_desk')
 if m.lod<3:
  f.beam((-.883,0.,.201),(-.28,0.,.784),.097,.083,'maderaK')
  f.beam((.883,0.,.201),(.28,0.,.784),.097,.083,'maderaK')
  for j in range(4):
   f.box(-.953+j*.163,-.799+j*.163,-.315,.331,.882,.966,'maderaK')
  if m.lod==1:
   for i in range(6):
    f.tube((.615,.072,.895+i*.021),(.615,.072,.913+i*.021),.217,'colaK',14)
def gdov(m):
 banca(m,G,(7.681,2.127),175.,'Mesa bajo el hastial')
 f=m.en('Cajones de salazón',6.124,3.484,suelo(G,[6.124,3.484])-G.y,-11.8)
 for j,(x,y,h)in enumerate([(0,0,0.),(.85,.13,0.),(.179,.038,.397)]):
  f.box(x-.4,x+.4,y-.265,y+.265,h-.024,h+.385,'maderaK','wood',True)
  if m.lod>2:continue
  for a in [x-.298,x+.298]:f.box(a-.04,a+.04,y-.288,y+.282,h,h+.403,'colaK')
  if m.lod==1:
   for t in (h+.101,h+.235):f.box(x-.399,x+.399,y-.266,y-.262,t,t+.016,'grafitoK')
def aldea(m):
 banca(m,V,[-3.263,-4.95],-3.8,'Banco de faena')
 f=m.en('Traviesas del huerto',-8.,6.97,suelo(V,[-8.,6.97])-V.y,8.2)
 for x in [-1.6,1.6]:
  f.box(x-.081,x+.081,-.079,.079,-.431,1.72,'colaK','wood',True)
 if m.lod<4:
  for h in [1.124,1.634]:f.box(-1.73,1.73,-.032,.061,h,h+.074,'maderaK')
  if m.lod==1:
   for j in range(5):f.tube((-1.26+.54*j,-.146,1.674),(-1.26+.54*j,-.096,1.532),.021,'huesoK',5)
