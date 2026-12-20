"""Cubierta de cerchas curvas con lucernario, y cerchas trianguladas de la nave."""
from forma_k import *
def clave(y):
 return sqrt(10.6**2-y*y)-3.710
def altura(m,y):return clave(y) if m.k=='K01' else 6.72-.476*abs(y)
def cubierta(m):
 mk=m.k=='K01';lo=m.lod
 h=4.895 if mk else 4.72
 wd=6.2 if mk else 4.2
 t,rev=('ocre','cal') if mk else('rojo','rojo')
 ys=([0,1.20,2.25,3.35,4.39,5.25,5.92,6.20,6.64] if lo<=3 else [0,1.2,3.35,5.25,6.2,6.64])if mk else [0,4.2,4.70]
 z=lambda y:altura(m,y)
 if mk and lo==1:ys=sorted(ys+[(y+Y)/2 for y,Y in pairwise(ys)if Y-y>.54])
 for sg in (-1,1):
  f=m.en('Tímpano y ventilación',sg*12,0,0,sg*90)
  for side in (-1,1):
   if mk:
    yy=[v for v in ys if v<6.2]+[6.15]
   else:yy=[0,4.14]
   for y,Y in pairwise(yy):
    a=side*y;b=side*Y
    f.section([(a,h-.022),(b,h-.022),(b,z(Y)+.027),(a,z(y)+.027)],.001,.31,[t,rev,None,t,None,None],'bricks',True)
   if lo<=3:
    for y,Y in pairwise(ys):
     viga(f,(side*y,-.564,z(y)+.067),(side*Y,-.564,z(Y)+.067),.091,.204,'verdeK'if mk else 'colaK')
     if lo==1:viga(f,(side*y,-.613,z(y)+.15),(side*Y,-.613,z(Y)+.15),.041,.039,'aceroK')
  if lo<=3:
   al=h+.75
   if mk:
    f.circle(0,al,.594,-.025,'grafitoK',24)
    f.ribbon(0,al,.548,.68,-.123,.015,'molduraK',24,0,2*pi)
    for j in range(-4,5):
     w=sqrt(.541**2-(j*.11)**2)
     f.box(-w,w,-.076,-.023,al+j*.11-.037,al+j*.11+.042,'verdeK')
    if lo==1:
     f.ribbon(0,al,.656,.719,-.103,.005,'sillarK',28,0,2*pi)
     f.box(-.034,.034,-.119,-.077,al-.564,al+.564,'molduraK')
   else:
    f.box(-.96,.96,-.103,0,al-.415,al+.331,'colaK')
    for j in range(-4,4):
     f.box(-.90,.90,-.167,-.10,al+j*.082-.025,al+j*.082+.023,'aceroK')
    f.box(-1.078,1.078,-.262,.04,al+.317,al+.383,'verdeK')
    for x in (-1.9,1.9):viga(f,(x*1.6,-.114,h+.043),(x*.59,-.114,h+.858),.112,.135,'colaK')
 for s in (-1,1):
  for j,(y,Y) in enumerate(pairwise(ys)):
   xs=[-12.55,12.55]
   if mk:
    if y<1.20:xs=[-12.55,-10.77,10.77,12.55]
    if s==1 and 2.25<=y<5.25:xs=[-12.55,6.62,8.69,12.55]
   for a,b in pairwise(xs):
    if mk and (a==-10.77 or a==6.62):continue
    m.group='Faldones de cinc · '+str(s)
    p=np.asarray([[a,s*y,z(y)],[b,s*y,z(y)],[b,s*Y,z(Y)],[a,s*Y,z(Y)]])
    uv=banda_uv('zincK',p[:,0]/8.52+.19*s,.008+.979*abs(p[:,1])/(6.64 if mk else 4.7))
    m.face(p+UP*.135,'zincK',UP,uv);m.face(p,'zincK',-UP,uv)
    m.prism(p,.135*UP,None,'metalplate',True)
    for ix,k in [(0,-s*V),(2,s*V),(1,U),(3,-U)]:
     if ix==0 and y>0 and not(mk and (y==1.2 or (y==5.25 and s==1))):continue
     if ix==2 and j+2<len(ys)and not(mk and s==1 and Y==2.25):continue
     if ix==0 and y==0:continue
     A,B=p[ix],p[(ix+1)%4]
     m.face([A,B,B+UP*.135,A+UP*.135],'aceroK',k)
  if lo<3:
   for x in np.linspace(-12.28,12.28,15 if mk else 11):
    for j,(y,Y)in enumerate(pairwise(ys)):
     if mk and ((y<1.2 and abs(x)<10.77) or (s==1 and 6.62<x<8.69 and 2.25<=y<5.25)):continue
     p=np.array([[x-.012,s*y,z(y)+.131],[x+.012,s*y,z(y)+.131],[x+.012,s*Y,z(Y)+.131],[x-.012,s*Y,z(Y)+.131]])
     if lo==1 and (not mk or abs(y)>1.):
      for dx in (-1,1):
       a=np.array([x+.019*dx,s*y,z(y)+.134]);b=np.array([x+.019*dx,s*Y,z(Y)+.134])
       v=UP*.045-U*dx*.007
       m.face([a,b,b+v,a+v],'aceroK',U*dx)
      m.face(p+UP*.048,'aceroK',UP)
  if lo<=3:m.box((-12.58,s*ys[-1]-.091,z(ys[-1])-.064),(12.58,s*ys[-1]+.091,z(ys[-1])+.091),'verdeK'if mk else'colaK')
 if mk:claraboya(m)
 else:m.beam((-12.65,0,6.858),(12.65,0,6.858),.34,.115,'verdeK')
 cerchas(m,ys)
def claraboya(m):
 lo=m.lod
 m.group='Lucernario · paños abiertos'
 z=clave(1.2);x0=10.77;d=1.255
 for s in [-1,1]:
  m.box((-x0-.076,s*d-.083,z-.067),(x0+.076,s*d+.083,z+.517),'verdeK','iron',True)
  if lo<=2:m.box((-x0-.068,s*d-.119,z+.454),(x0+.068,s*d+.119,z+.55),'aceroK')
  for j in [-1,1]:
   f=Frame(m,[x0*j,0,0],[0,j,0])
   f.section([(0,6.854),(s*d,6.781),(s*d,z+.512),(0,z+.85)],-.052,.069,'aceroK','metalplate',True)
  xs=np.linspace(-x0,x0,19 if lo<=2 else 7)
  for j,(a,b)in enumerate(pairwise(xs)):
   if lo<=3 and (s,j)in ((1,15),(1,3),(-1,5),(-1,6)):continue
   p=np.array([[a,.0,z+.83],[b,.0,z+.83],[b,s*d,z+.507],[a,s*d,z+.507]])
   if lo<=3:
    for n in (UP,-UP):m.face(p,'vidrio',n)
    m.prism(p,.023*UP,None,'glass_house')
   else:m.face(p,'aceroK',UP)
  for x in xs:
   m.beam((x,0,z+.83),(x,s*d,z+.50),.065,.079,'hierroK',shade=True)
  m.beam((-10.86,s*d*.54,z+.655),(10.86,s*d*.54,z+.655),.058,.064,'verdeK')
 m.beam((-10.94,0,z+.86),(10.94,0,z+.86),.196,.139,'aceroK',shade=True)
 # Rotura localizada sobre el puesto del fondo. Una hoja cuelga de su borde superior.
 m.group='Cinc desprendido'
 for x in (6.62,8.69):
  for y,Y in pairwise([2.25,3.35,4.39,5.25]):m.beam((x,y,clave(y)),(x,Y,clave(Y)),.126,.196,'colaK')
 for y in (2.25,5.25):m.beam((6.62,y,clave(y)),(8.69,y,clave(y)),.122,.19,'colaK')
 if lo<=3:
  m.prism([[6.7,2.25,clave(2.25)+.04],[7.49,2.25,clave(2.25)+.04],[7.49,3.39,4.92],[6.7,3.39,4.92]],[0,0,.054],'zincK','metalplate',True)
  m.prism([[7.49,2.25,clave(2.25)+.04],[8.46,2.25,clave(2.25)+.04],[7.49,3.39,4.92]],[0,0,.041],'zincK','metalplate',True)
  arco_tubo(Frame(m),[(8.52,2.28,6.593),(8.44,2.48,5.94),(8.51,2.49,5.21),(8.55,2.55,4.86)],.018,'grafitoK')
def cerchas(m,ys):
 mk=m.k=='K01';lo=m.lod
 if lo>=5:return
 h=4.485 if mk else 4.31;wd=5.92 if mk else 3.965
 z=lambda y:altura(m,y)-.159
 for x in [-11.50,-7.2,-2.4,2.4,7.2,11.50]:
  if abs(x)>11 and lo>=3:continue
  f=m.en('Cerchas curvas'if mk else 'Cerchas de pendolón',x,0,0,90)
  t='verdeK' if mk else'colaK'
  f.box(-wd,wd,-.107,.107,h-.129,h+.057,t,None,True)
  for sg in [-1,1]:
   if lo<=3:
    f.box(wd*sg-.162,wd*sg+.162,-.148,.148,h-.348,h+.298,'sillarK',None,True)
    viga(f,(sg*wd,0,h-.864),(sg*(wd-1.09),0,h-.056),.114,.137,t)
   qt=([0,1.2,2.25,3.35,4.39,5.25,5.92] if lo<3 else [0,2.25,4.39,5.92]) if mk else [0,wd]
   if mk and lo<=2:
    from fino_k import faja
    if lo==1:qt=sorted(qt+[(a+b)/2 for a,b in pairwise(qt)])
    for a,b in pairwise(qt):
     l,r=sorted([sg*a,sg*b]);Z0,Z1=z(l),z(r)
     for cara in (-1,1):faja(f,l,r,Z0,Z1,.086*cara,-.074,.086*cara,.074,t,cara)
     faja(f,l,r,Z0,Z1,.086,-.074,-.086,-.074,t,0)
     faja(f,l,r,Z0,Z1,-.086,.074,.086,.074,t,0)
    if lo==1:
     for a,b in pairwise(qt[::2]):viga(f,(sg*a,0,z(a)),(sg*b,0,z(b)),.17,.145,None,None,True)
   else:
    for a,b in pairwise(qt):viga(f,(sg*a,0,z(a)),(sg*b,0,z(b)),.17,.145,t,None,True)
   if lo<=3:
    py=[0,1.8,3.80,5.82]if mk else [0,1.92,3.91]
    for j,(a,b)in enumerate(pairwise(py)):
     if j or sg==1:viga(f,(sg*a,0,h),(sg*a,0,z(a)),.105,.096,t if j==0 else 'aceroK')
     viga(f,(sg*a,0,h),(sg*b,0,z(b)),.084,.092,'cobreK' if mk else 'colaK')
     if lo<=2:
      for s in [-1,1]:
       f.box(sg*a-.112,sg*a+.112,s*.111-.013,s*.111+.013,h-.115,h+.144,'cobreK' if mk else'aceroK')
  if lo==1 and mk:f.box(-wd,wd,-.146,.146,h-.161,h-.127,'cobreK')
 if lo<=3:
  for s in (-1,1):
   for j in ([1.25,3.35,5.25] if mk else [1.71,3.36]):
    for a,b in ([(-12.39,6.62),(8.69,12.39)] if mk and s==1 and j==3.35 else[(-12.39,12.39)]):
     m.beam((a,s*j,z(j)+.081),(b,s*j,z(j)+.081),.115,.12,'colaK')
