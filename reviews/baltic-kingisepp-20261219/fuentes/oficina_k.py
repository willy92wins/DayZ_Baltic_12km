"""Anexo de expedición y báscula romana para mercancías."""
from fabrica_k import machon,zocalo
from carpinteria_k import ventana
from enseres_k import *
from despacho_k import mobiliario,calefaccion
def ventanilla(f,x,a,h,H,j):
 p=f.sub(x)
 ventana(p,a,h,H,0,j,3,2,'verdeK',.135,True,True)
 if f.m.lod<=2:
  p.box(-a*.5-.07,a*.5+.07,-.19,.334,H-.038,H+.1,'molduraK')
  p.box(-a*.5-.027,a*.5+.027,.052,.203,(h+H)*.5-.029,(h+H)*.5+.029,'colaK')
def anexo(m):
 f=m.en('Oficina · ventanilla de expedición',-7.75,7.77,0,180)
 H=3.156
 for x,X in [(-3.1,-2.564),(-.39,.39),(2.564,3.1)]:machon(f,x,X,0,H,'ocre','cal',.249)
 for j,x in enumerate([-1.477,1.477]):
  a=x-1.087;b=x+1.087
  for s,t in [(0,1.069),(2.341,H)]:machon(f,a,b,s,t,'ocre','cal',.249)
  ventanilla(f,x,b-a,1.069,2.341,j+17)
 zocalo(f,-3.1,3.1,.469)
 placa(f,.0,-.179,2.791,3.675,.493,'expedicion','verdeK',.18)
 if m.lod<=3:
  f.box(-3.19,3.19,-.166,.013,3.078,3.199,'molduraK')
  f.box(-1.04,-.152,-.071,.019,.503,.803,'verdeK')
  poster(f,-.596,-.074,.656,.862,.274,'sector')
  rastro(f,2.49,.338,-.014,1.14,2.52,'hiedra')
 f=m.en('Oficina · ventana oeste',-10.85,5.86,0,-90)
 for x,X in [(-1.66,-.814),(.814,1.66)]:machon(f,x,X,0,H,'ocre','cal',.249)
 for s,t in [(0,1.05),(2.35,H)]:machon(f,-.814,.814,s,t,'ocre','cal',.249)
 ventanilla(f,0,1.628,1.05,2.35,23)
 zocalo(f,-1.66,1.66,.47)
 f=m.en('Oficina · acceso desde patio',-4.65,5.86,0,90)
 for x,X in [(-1.66,-1.54),(-.026,1.66)]:
  machon(f,x,X,0,H,'ocre','cal',.249)
  zocalo(f,x,X,.46)
 machon(f,-1.54,-.026,2.342,H,'ocre','cal',.249)
 if m.lod<=3:
  for x in (-1.54,-.026):f.box(x-.048,x+.048,-.061,.308,.0,2.344,'verdeK')
  f.box(-1.69,.122,-.134,.264,2.321,2.469,'molduraK')
  # Hoja abatida del todo contra el tabique.
  f.box(.061,1.51,.273,.348,.016,2.30,'puertaK','wood',True)
  f.box(.19,1.39,.35,.364,1.238,2.114,'ventana')
  f.box(.19,1.39,.356,.396,.211,1.107,'verdeK')
  placa(f,.729,-.179,1.68,.531,.376,'placa','aceroK',.18)
 for x in (-10.85,-4.65):
  f=m.en('Oficina · relleno de tímpanos',x,0,0,90 if x>-8 else -90)
  v=1 if x>-8 else -1
  f.section([(v*4.2,H-.031),(v*7.52,H-.031),(v*7.52,H+.112),(v*4.2,H+.68)],.001,.248,'ocre','bricks',True)
 a,b=-11.212,-4.264
 m.prism([[a,4.164,3.793],[b,4.164,3.793],[b,8.257,3.097],[a,8.257,3.097]],UP*.146,'zincK','metalplate',True)
 m.box([a,8.19,3.042],[b,8.31,3.23],'verdeK',None,True)
 if m.lod<=3:
  for x in np.linspace(a+.043,b-.043,7):m.beam((x,4.171,3.695),(x,8.216,3.014),.113,.133,'colaK',shade=True)
  m.box([-10.607,4.20,3.047],[-4.899,7.517,3.167],'molduraK')
  f=m.en('Oficina · calefacción',-10.564,5.926,0,90)
  calefaccion(f)
  f=m.en('Oficina · archivos',-5.176,6.845,0,-90)
  f.box(-.462,.462,-.371,.053,.0,1.797,'verdeK','iron',True)
  for j in range(5):
   z=.213+j*.338
   y=-.655 if j==2 else -.399
   f.box(-.421,.419,y,-.365,z-.145,z+.146,'aceroK')
   if m.lod<=2:
    f.box(-.103,.103,y-.037,y,z-.078,z-.03,'grafitoK')
    poster(f,.0,y-.003,z+.059,.199,.073,'hoja')
  p=m.en('Oficina · registro',-9.16,6.197,0,90)
  mesa(p,1.851,.799,.807,'maderaK')
  p.box(-.89,-.274,-.344,.342,.032,.771,'colaK','wood')
  silla=p.sub(.132,-.921,.0,pi+.258)
  banqueta(silla)
  silla.box(-.207,.207,-.165,.206,.0,.46,None,'wood')
  silla.box(-.20,.20,.207,.265,.431,.837,None,'wood')
  if m.lod<=2:
   mobiliario(p)
   papel(p,-.47,.062,.814,.336,.428,7,'libro')
   papel(p,-.256,.072,.817,.239,.317,41)
   papel(p,-.657,-.079,.819,.209,.296,-12)
   sombra(p,.0,.161,.005,2.15,1.71)
   papeles(p,-.32,-.80,4)
  f=m.en('Oficina · luz y hora')
  foco(f,-7.631,6.094,2.609)
  f=m.en('Oficina · reloj',-8.806,4.286,0,180)
  disco(f,0,-.166,2.35,.305,'relojK','colaK',18,.190)
def romana(f):
 m=f.m
 f.box(-.685,.676,-.498,.435,.008,.153,'aceroK','castiron',True)
 f.box(-.58,.578,-.423,.308,.151,.199,'hierroK','iron')
 f.box(-.129,.126,.239,.429,.186,1.306,'verdeK','castiron',True)
 f.box(-.663,.66,.146,.414,1.201,1.407,'verdeK','iron',True)
 if m.lod>=3:return
 for x in np.arange(-.546,.559,.067):f.box(x,x+.021,-.384,.258,.198,.204,'aceroK')
 f.box(-.608,.609,.133,.154,1.226,1.37,'grafitoK')
 for j in range(2):
  linea(f,-.57,.108,1.261+j*.082,.565,.108,1.261+j*.082,.019,'huesoK')
  u=-.36+.394*j
  f.box(u-.036,u+.038,.073,.14,1.234+j*.083,1.291+j*.083,'cobreK')
 for j in range(3):f.tube((.469,.28,1.403+j*.04),(.469,.28,1.442+j*.04),.115-j*.012,'aceroK',10)
 f.tube((-.536,.191,1.183),(-.536,.191,.987),.023,'aceroK',6)
 f.tube((-.536,.191,1.047),(-.536,.191,.965),.135,'hierroK',10)
 sombra(f,0,0,.005,1.75,1.38)
