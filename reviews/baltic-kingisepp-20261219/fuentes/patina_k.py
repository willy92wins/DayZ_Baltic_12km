"""Desgaste localizado, vegetación de rincón, reparación de losas y recados en los muros."""
from enseres_k import *
def hierba(f,d=.23,count=12):
 m=f.m
 if m.lod>2:return
 for i in range(count if m.lod==1 else count//2):
  r=.093*sin(i*13.4);a=16.78*i
  x,y=r*cos(a),r*sin(a)
  h=d*(.84+.27*sin(i*22.4)+.083*cos(i*7.9));x1=x+.19*cos(a);y1=y+.16*sin(a)
  u=.014*sin(a);v=-.014*cos(a)
  p=f.p([[x-u,y-v,-.005],[x+u,y+v,-.005],[x1,y1,h]])
  for t in (p,p[::-1]):m.face(t,['verdeK','cobreK','colaK','maderaK'][i%4])
def cubierta_puesta(m):
 if m.lod>2:return
 f=m.en('Losas quebradas y hojas',7.75,3.682)
 for x,y in [(-1.06,1.71),(.68,.21),(-.04,-.35),(1.2,-2.324),(-1.4,-.513)]:
  a=f.sub(x,y,.0,.711*x)
  a.m.face(a.p([[-.83,-.864,.008],[.83,-.864,.008],[.83,.864,.008],[-.83,.864,.008]]),'desconchon',UP)
  a.m.face(a.p([[-.825,-.866,.009],[.825,-.866,.009],[.825,.866,.009],[-.825,.866,.009]]),'sombra',UP)
  hierba(a,.29 if y>0 else .13)
  if m.lod==1:
   for j in range(9):
    u=a.sub(.46*cos(j*22.74),.41*sin(j*91.42),.016+j*.0003,j*39.99)
    p=u.p([[-.074,-.034,0],[.016,-.05,0],[.144,.034,.018],[-.026,.071,.013]])
    m.face(p,['maderaK','colaK','burdeosK'][j%3],UP)
 f=m.en('Persiana detenida · trastienda',9.598,5.82,0,0)
 # Guías al dorso de la vidriera que han quedado a alturas desiguales.
 f.panel(-1.73,1.13,2.44,3.693,.0,'persiana')
 f.box(-1.78,1.17,-.017,.043,2.376,2.466,'verdeK')
 f.box(-1.81,1.21,-.055,.084,3.669,3.838,'aceroK')
 for s in [-1.742,1.121]:f.box(s-.035,s+.035,-.028,.051,1.07,3.73,'aceroK')
 # Recados de almacén en las mochetas, con cartelas de esmalte gastadas.
 for x,y,a in [(-7.197,-5.854,180),(7.246,5.846,0),(11.648,2.49,-90)]:
  p=m.en('Avisos',x,y,0,a)
  poster(p,0,-.013,1.65,.262,.376,'hoja')
  poster(p,.194,-.015,1.529,.176,.261,'libro')
  p.box(-.208,.338,-.062,.038,1.879,1.918,'colaK')
 if m.lod==1:
  f=m.en('Desprendimiento de revoco',-11.641,3.203,0,90)
  rastro(f,-.039,.98,-.021,1.121,1.38,'desconchon')
  rastro(f,.19,1.601,-.022,1.216,1.14,'rotoK')
  f=m.en('Cajas en retirada',-10.718,3.66,0,-11)
  tablones(f,.731,.76,.557,'etiqueta')
  caja(f.sub(.024,.043,.59,.22))
  sombra(f,0,0,.005,1.16,1.08)
  f=m.en('Rama bajo el hueco',7.366,5.834,0,.0)
  rastro(f,.37,1.077,-.231,2.114,2.913,'hiedra')
  rastro(f,1.012,.73,-.235,.941,3.44,'hiedra',True)
  f=m.en('Aisladores',-11.614,-2.807,0,90)
  arco_tubo(f,[(.0,-.118,.81),(.0,-.118,4.611),(.0,-.118,4.611+.073),(-2.844,-.118,4.69)],.039,'hierroK')
  f.box(-.214,.196,-.203,.077,1.084,1.71,'verdeK','iron')
  placa(f,0,-.239,1.453,.273,.163,'peligro','grafitoK',.047)
  for z in [1.298,1.217]:
   for x in [-.116,0,.117]:f.tube((x,-.21,z),(x,-.245,z),.029,'burdeosK'if x else'cobreK',6)
