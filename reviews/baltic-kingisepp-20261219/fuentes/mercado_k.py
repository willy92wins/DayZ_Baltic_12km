from mostrador_k import *
def trasera(f,n):
 m=f.m
 if m.lod>=3:return
 if n in (0,1,2):
  x=1.36 if n!=1 else -1.72
  t=f.sub(x,2.833,0)
  estante(t,2.162,.527,1.81)
  for j,(u,v)in enumerate([(-.61,.213),(-.42,1.28),(.67,.744)]):
   if j+n==3:continue
   caja(t.sub(u,.229,v,radians(-4+j*4)),.62,.39,.30,j==0 and n==0)
  if n==0:
   a=f.sub(-1.77,2.692,0.)
   mesa(a,1.53,.671)
   papel(a,-.42,.09,.838,.202,.274,-8)
   banqueta(a.sub(.21,-.673,0,radians(155)))
   tablones(a.sub(-1.289,.16,0,.03),.79,.61,.54,'etiqueta')
  elif n==1:
   if m.lod==1:
    a=f.sub(1.624,2.892,0.)
    mesa(a,1.65,.673,.88,'aceroK')
    for j in range(3):
     a.tube((-.641+j*.187,.04,.881),(-.641+j*.187,.04,1.079),.078,'huesoK',7)
   banqueta(f.sub(-.47,1.498,.0,radians(-57)))
  else:
   viga(f,(-1.53,2.241,.077),(-2.885,3.535,.82),.264,.092,'maderaK')
   tablones(f.sub(-2.884,3.112,0,-.116),.551,.655,.705,'mercancia')
   f.box(-3.01,-1.24,2.35,3.45,.0,.5,None,'wood')
 else:
  # Fregadero de la carnicería con grifería fuera de servicio.
  a=f.sub(-.18,2.681,0.)
  mesa(a,2.392,.734,.887,'aceroK')
  a.box(-.995,.992,-.266,.269,.888,.909,'grafitoK')
  for x in (-.58,.58):
   a.box(x-.39,x+.39,-.236,.219,.909,.922,'hierroK')
   arco_tubo(a,[(x,.287,.887),(x,.287,1.21),(x,.231,1.273),(x,.108,1.265),(x,.096,1.211)],.025,'aceroK')
  if m.lod==1:
   for j in range(4):
    a.box(-.986+j*.14,-.96+j*.14,-.23,.20,.92,.935,'aceroK')
  banqueta(a.sub(1.991,-.878,0,-.211),False)
def restar(f):
 m=f.m
 if m.lod>2:return
 for q in range(22 if m.lod==1 else 8):
  x=1.6*sin(q*86.31)+.439*cos(q*3.1)
  y=1.9+.9*cos(q*22.07)+.441*cos(q*9.34)
  a=f.sub(x,y,.002,radians(q*123.5))
  if q%3==1:
   a.box(-.15,.151,-.061,.06,.0,.044,'azulejoK'if q%2 else'sillarK')
  else:
   a.box(-.342,.284,-.085,.087,.0,.048,'maderaK'if q%4 else'colaK')
 if m.lod==1:
  caja(f.sub(.13,2.127,.059,.19),.82,.47,.374,False)
  papeles(f,-.20,-.41,6)
  sombra(f,.05,2.1,.008,3.814,2.419,.11)
def bordura(f,x,Y,w):
 m=f.m
 for side in (-1,1):
  a=x*side
  for s,t,b in ((-.077,'verdeK',.046),(.088,'colaK',.021)):
   q=f.p([[a+s-b,-Y,.003],[a+s+b,-Y,.003],[a+s+b,Y,.003],[a+s-b,Y,.003]])
   m.face(q,t,UP)
  if m.lod==1:
   for y in np.arange(-Y+.21,Y,.428):
    u=.078
    p=f.p([[a-u,y,.004],[a,y-u,.004],[a+u,y,.004],[a,y+u,.004]])
    m.face(p,'burdeosK'if y<0 else'colaK',UP)
def agua(f,x):
 m=f.m
 for u in (-.29,.29):
  a=x+u
  f.box(a-.132,a+.132,-1.513,-1.302,.001,.005,'grafitoK')
  for j in range(6):f.box(a-.105+.04*j,a-.092+.04*j,-1.503,-1.312,.004,.009,'aceroK')
def mercado(m):
 lo=m.lod
 pack=[(-6.421,-2.14,180,'fruta','baldosaK','Frutas · peso y pizarra'),
   (6.36,-2.243,180,'pescado','azulejoK','Pescadería · vitrinas'),
   (6.55,2.089,0,'pan','puertaK','Panadería · daño bajo la cubierta'),
   (-6.542,2.20,0,'carne','azulejoK','Carnicería · mostrador y fregadero')]
 for i,(x,y,a,s,t,n) in enumerate(pack):
  f=m.en(n,x,y,0,a)
  if lo>=4:
   f.box(-3.21,3.21,0,.841,.0,.91,t)
   continue
  puesto(f,i,s,t)
  m.group='Trastienda '+n.split(' ·')[0]
  trasera(f,i)
  if i==2:restar(f)
 f=m.en('Desagües y cenefa')
 if lo<=2:
  bordura(f,1.34,5.92,.17)
  if lo==1:
   for x in (-4.213,7.931):agua(f,x)
   papeles(f,4.27,-1.58,4)
   papeles(f,-6.8,1.51,4)
   for u in [-1,1]:
    for j in (0,1,2):
     x=(3.15+j*2.7)*u
     a=f.sub(x,1.43*u,.005,1.02+j*19)
     m.face(a.p([[-.85,-.56,0],[.85,-.56,0],[.85,.56,0],[-.85,.56,0]]),'rotoK',UP)
 for sg in (-1,1):
  f=m.en('Línea de lámparas '+str(sg))
  if lo<=3:
   f.box(-11.74,11.74,sg*1.963-.036,sg*1.963+.036,4.278,4.354,'hierroK')
   for j,x in enumerate([-9.33,-4.711,.0,4.88,9.3]):
    p=f.sub(x,sg*1.963,4.324)
    if not(j==3 and sg==1):esmalte(p,.582,-.281 if j==4 and sg==-1 else 0)
    else:arco_tubo(p,[(0,0,0),(.03,.07,-.771),(.084,.05,-1.385)],.015,'grafitoK')
  f=m.en('Escudos de acceso',0,sg*5.855,0,180 if sg==-1 else 0)
  if lo<5:placa(f,0,-.114,4.178,2.253,.351,'salida','verdeK',.129)
  if lo==1:
   rastro(f,-5.192,2.17,-.021,1.67,1.73,'salitre')
   rastro(f,8.52,2.42,-.017,1.96,2.1,'rotoK')
 if lo<=3:
  f=m.en('Reloj del mercado',11.663,0,0,-90)
  disco(f,0,-.479,4.46,.408,'relojK','verdeK',40 if m.lod==1 else 16,.245)
  f=m.en('Pesaje y salida',-11.655,0,0,90)
  placa(f,0,-.16,3.574,2.51,.397,'pesaje','verdeK',.173)
 if lo<=2:
  f=m.en('Tablón municipal',11.12,-4.067,0,-90)
  f.box(-.89,.89,-.055,.046,.733,1.894,'colaK','wood',True)
  for s in (-1,1):
   f.box(.807*s-.048,.807*s+.048,-.068,.064,0,1.961,'maderaK')
   f.box(.807*s-.082,.807*s+.082,-.21,.234,.0,.078,'hierroK','iron')
  f.box(-.912,.912,-.134,.144,1.846,1.947,'verdeK')
  for j,t in enumerate(['libro','hoja','precios']):poster(f,-.49+j*.486,-.057,1.421,.36,.509,t)
  poster(f,.02,-.058,.988,.722,.20,'pesaje')
