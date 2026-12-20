"""Yeserías de la estación. Voladizos de escayola, arcos ciegos y casetones.
Las cornisas arrancan sobre los vanos de la fábrica original, en cotas de 6,9 y 5,4 m.
"""
from cubiertas import *
def vuelta(y):
 return 7.082+1.736*(math.sqrt(max(0,1-(y*math.sin(1.37)/6.037)**2))-math.cos(1.37))/(1-math.cos(1.37))
def camon(m):
 m.group='Nave · bóveda de escayola'
 l=m.lod; n=[20,14,10][l-1]
 y=np.sin(np.linspace(-1.37,1.37,n+1))*6.037/math.sin(1.37)
 z=np.array([vuelta(t) for t in y])
 largo=np.r_[0,np.cumsum(np.hypot(np.diff(y),np.diff(z)))]
 a=uvficha('yeso');u=np.interp(largo,[0,largo[-1]],[a[0,0],a[1,0]])
 def tira(x,X,v,w,k,uu,p,q,nn):
  for j in range(n):
   i=j+1
   m.face([[x,y[j],z[j]-v],[x,y[i],z[i]-v],[X,y[i],z[i]-w],[X,y[j],z[j]-w]],k,nn,
     [[uu[j],p],[uu[i],p],[uu[i],q],[uu[j],q]])
 for j,(x,X) in enumerate([(-5.814,-1.94),(-1.94,1.94),(1.94,5.846)]):
  # Alternar la orientación del campo estucado; el filete cierra contra el perfil.
  if j!=1:
   tira(x,X,0,0,'yeso',u,a[0 if j==0 else 2,1],a[2 if j==0 else 0,1],-Z)
   continue
  # Los colgantes del reloj están a -213 y +252 mm del eje de la nave.
  # Desarrollar el rosetón sobre su pletina, sin tocar las grecas del contorno.
  xc,yc=-.213,.252
  offset=np.interp(yc,y,largo)-.5*largo[-1]
  bandas=[x,-1.356,xc-.825,xc+.825,1.363,X]
  def p(t,i):return [t,y[i],z[i]]
  def xy(t,i):
   f=np.clip((1.341-abs(t))/(1.341-.825-abs(xc)),0.,1.)*np.clip((4.37-abs(y[i]))/2.63,0.,1.)
   return [np.interp(largo[i]-offset*f,largo,u[::-1]),np.interp(t-xc*f,[x,X],[a[2,1],a[0,1]])]
  for i in range(n):
   # Solo dividir la franja que rodea la roseta. Las hiladas que la cierran
   # comparten la misma arista de la bóveda y las mismas coordenadas de atlas.
   linea=bandas if min(abs(y[i]),abs(y[i+1]))<4.37 else [x,X]
   for t,v in zip(linea,linea[1:]):
    borde=[(t,i),(t,i+1),(v,i+1),(v,i)]
    m.face([p(*h) for h in borde],'yeso',-Z,[xy(*h)for h in borde])
 for x in (-5.691,-1.94,1.94,5.719):
  # Pilastra, baquetón y los dos cantos en el mismo desarrollo de arco.
  a0=1 if x<-5 else -1 if x>5 else 0
  b=.125 if a0 else .132
  a=x-b;f=x+b;h=.169 if l==1 else .141
  t=largo/3.8+.138*x
  if a0<=0:tira(a,a,0,h,'marfil',t,.162,.187,-U)
  if a0>=0:tira(f,f,0,h,'marfil',t,.233,.258,U)
  if l==1:
   tira(a,a+.041,h,h+.045,'marfil',t,.187,.196,-Z)
   tira(f-.041,f,h+.045,h,'marfil',t,.224,.233,-Z)
   a+=.041;f-=.041;h+=.045
  tira(a,f,h,h,'marfil',t,.196,.224,-Z)
def zocalo(f,x,X):
 f.box(x,X,-.043,.003,.069,.235,[None,'roble','roble','roble',None,'roble'])
def tapajuntas(f,x,X,z,H,d,k='marfil',remate=False):
 f.box(x,X,-d,.003,z,H,[k,k,None if remate else k,k,None,k])
 if remate:
  f.panel(x,X,z,H,-d,'hueso',uv=uvficha('hueso'))
def nervios(f,x,X):
 m=f.m
 # Horizontal enlucida y guardapolvo quebrado, de un extremo a otro de cada paño.
 tapajuntas(f,x,X,6.937,7.143,.238,'marfil',True)
 if m.lod<=2:
  tapajuntas(f,x,X,6.866,6.937,.14)
  tapajuntas(f,x,X,7.143,7.194,.266)
def columna(f,x,corta=0,ancho=.171):
 m=f.m;l=m.lod
 a=x-ancho;b=x+ancho
 # El frente de la pilastra comparte el zócalo pintado de la pared. Laterales huecos
 # solo por detrás, donde la pilastra vuelve a empotrarse en el tabique.
 h=4.872 if corta else .213
 f.box(a,b,-.093,.002,h,6.78,[None,None,'vestibulo','marfil',None,'marfil'])
 if l==1:
  tapajuntas(f,a-.029,b+.029,6.661,6.824,.149)
  if not corta:
   tapajuntas(f,a-.011,b+.011,.075,.292,.138,'piedra')
   # El rodapié de piedra sobresale lo justo para proteger el pie.
   tapajuntas(f,a-.019,b+.019,5.126,5.288,.131,'marfil',True)
  else:
   tapajuntas(f,a+.036,b-.036,h-.081,h+.039,.071)
 tapajuntas(f,a-.083,b+.083,6.813,6.944,.201,'marfil',True)
def impostas(m):
 m.group='Nave · cornisas e impostas'
 for sn in (-1,1):
  f=Frame(m,[0,sn*6.14,0],U*sn)
  for a,b in [(-5.84,-1.42),(1.42,5.808)] if sn<0 else [(-5.808,5.84)]:zocalo(f,a,b)
  nervios(f,-5.854,5.854)
  if m.lod==3:continue
  for x in (-5.619,-1.94,1.94,5.619):columna(f,x,ancho=.162)
  for x in (-3.88,0,3.88):
   for j in (-1,1):
    v=x+j*1.528
    tapajuntas(f,v-.133,v+.133,5.094,5.249,.155)
 # Frentes laterales. El cajón del vestíbulo se aligera con tres arcos ciegos.
 e=Frame(m,[5.84,0,0],-V);o=Frame(m,[-5.807,0,0],V)
 for f in (e,o):nervios(f,-6.14,6.14)
 for a,b in [(-6.14,-.96),(.43,6.14)]:zocalo(e,a,b)
 for a,b in [(-6.14,-4.78),(1.6,2.712),(5.226,6.14)]:
  zocalo(o,a,b)
  zocalo(Frame(m,[-6.2,0,0],-V),-b,-max(a,-5.51))
 if m.lod<=2:
  m.group='Nave · arcos ciegos'
  for x in (-1.94,1.94):columna(e,x,1)
  for x in (-3.88,0,3.88):
   # Encuentro biselado de poca profundidad. El desarrollo de la moldura
   # varía de forma continua en los tres perfiles.
   pasos=14 if m.lod==1 else 9
   for i in range(pasos):
    def puntos(r,d):
     return [[x+cos(t)*r,d,5.248+sin(t)*r]for t in (i*pi/pasos,(i+1)*pi/pasos)]
    for r,R,d,D,y,Y in [(1.57,1.619,.002,-.053,.168,.179),(1.619,1.714,-.053,-.053,.179,.195),(1.714,1.76,-.053,.002,.195,.205)]:
     a,b=puntos(r,d);c,g=puntos(R,D)
     u,v=i*1.41/pasos,(i+1)*1.41/pasos
     e.face([a,c,g,b],'marfil',-1,[[u,y],[u,Y],[v,Y],[v,y]])
   if m.lod==1:
    e.section([(x-.11,6.724),(x+.11,6.724),(x+.145,6.935),(x-.145,6.935)],-.194,-.053,'marfil')
  tapajuntas(e,-6.141,6.141,5.062,5.246,.143,'marfil',True)
  if m.lod==1:
   for x in [-3.88,0,3.88]:
    # Rejilla alta de ventilación con su cerco. Una sola salida a cada lado.
    if x==0:continue
    tapajuntas(e,x-.513,x+.513,5.369,6.323,.039,'pino')
    e.panel(x-.482,x+.482,5.402,6.288,-.042,'rejilla')
    e.ribbon(x,5.845,.37,.407,-.049,-.039,'hierro',14,0,2*pi,edge=False)
  # Arco del paso principal y hueco secundario de la galería. La moldura previa
  # mantiene su luz completa y se asienta sobre dos impostas.
  for f,sn in [(o,1),(Frame(m,[-6.2,0,0],-V),-1)]:
   for xx in (-4.89,1.71):
    x=xx*sn
    tapajuntas(f,x-.192,x+.192,2.278,2.425,.198,'marfil',True)
   for xx in (2.65,5.286):
    x=xx*sn
    f.box(x-.061,x+.061,-.08,.003,.074,3.227,[None,None,'marfil','marfil',None,'marfil'])
def casetones(m):
 m.group='Galería · casetones y zócalos'
 l=m.lod
 # Cada banda abarca cuatro casetones. Los encuentros descansan en los pilares
 # de las ventanas; sin caras transparentes enfrentadas al forjado original.
 ys=[-5.528,-2.712,.219,3.182,6.169]
 for i,(y,Y) in enumerate(zip(ys,ys[1:])):
  q=uvficha('caseton')
  if i%2:q=q[[1,0,3,2]]
  if i>=2:q=q[[3,2,1,0]]
  m.face([[-18.15,y,5.733],[-6.197,y,5.733],[-6.197,Y,5.733],[-18.15,Y,5.733]],'caseton',-Z,q)
 for j in (-1,1):
  y=ALA+MURO if j<0 else NORTE-MURO
  f=Frame(m,[0,y,0],U*j)
  a,b=sorted([-18.167*j,-6.194*j])
  tapajuntas(f,a,b,5.497,5.747,.246,'marfil',True)
  if l<=2:tapajuntas(f,a,b,5.392,5.497,.146)
  zocalo(f,a,b)
 # El dintel pasa entre las dos viguetas de remate. Nunca se atraviesa
 # la clave del arco, donde sólo quedan 143 mm hasta el cielo raso.
 for y,Y in [(-5.512,-2.712),(.219,6.144)]:
  m.box([-6.36,y,5.541],[-6.186,Y,5.735],['marfil','marfil','marfil',None,'marfil','marfil'])
 for x in (-18.1,-15.155,-12.171,-9.187):
  m.box([x-.087,-5.512,5.541],[x+.087,6.144,5.735],['marfil',None,None,'marfil',None,'marfil'])
 for y in ys[1:-1]:
  m.box([-18.14,y-.066,5.63],[-6.195,y+.066,5.737],['marfil',None,'marfil',None,'marfil',None])
 f=Frame(m,[-18.14,0,0],V)
 for y,Y in [(-5.51,3.495),(6.084,6.16)]:zocalo(f,y,Y)
 if l==1:
  for v in [-1,1]:
   f=Frame(m,[0,ALA+MURO if v<0 else NORTE-MURO,0],v*U)
   for xc in (-16.544,-13.748,-10.952,-8.156):
    x=xc*v
    tapajuntas(f,x-.815,x+.815,3.971,4.117,.115,'marfil',True)
def yeseria(m):
 camon(m);impostas(m);casetones(m)
def mosaico(m):
 m.group='Vestíbulo · terrazo con cenefa'
 for x,X,y in [(-LARGO,-NAVE,ALA),(-NAVE,NAVE,SUR)]:
  m.face([[x,y,PISO],[X,y,PISO],[X,NORTE,PISO],[x,NORTE,PISO]],'dameros',Z)
