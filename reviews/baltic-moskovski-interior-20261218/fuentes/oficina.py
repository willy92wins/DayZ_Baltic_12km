"""Mueble de la caja y ventanilla. Ensambles a inglete, pasamonedas y cajetín.
La envolvente física conserva el mismo orden y las mismas cotas que la primera M01.
"""
from sala import *
def hoja(f,x,y,z,w,h,k,angulo=0):
 g=f.sub(x,y,z,angulo)
 g.m.face(g.p([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]]),k,Z,uvficha(k))
def madera(f,x,X,y,Y,z,H,t='roble',tapas=False):
 f.box(x,X,y,Y,z,H,[t if tapas else None,t if tapas else None,t,t,t,t],
       seed=float(f.pt(x,y,z)@A([.357,.175,.064])))
def inglete(f,lo,hi,s0,s1,perfil,tex='roble'):
 # Al desplazar d hacia el interior, el encuentro de dos listones a 45° retrocede
 # d tan(22,5°). Los tres tramos comparten los vértices de las esquinas vistas.
 def franja(p,q):
  y,z=p;Y,H=q
  return coords([[lo+s0*y,y,z],[hi-s1*y,y,z],[hi-s1*Y,Y,H],[lo+s0*Y,Y,H]])
 for i,(p,q)in enumerate(zip(perfil,perfil[1:])):
  pts=franja(p,q)
  y,z=p;Y,H=q
  # Recorrido horario desde la trasera inferior a la trasera superior.
  if tex in ART:
   uv=uvficha(tex)
   if tex=='cuarteron' and hi-lo<1.46:uv[[1,2],0]=uv[0,0]+.5*(uv[1,0]-uv[0,0])
  else:
   a,b,wrap,span=LAME[tex]
   delta=min(1.,hypot(Y-y,H-z)/span)*(b-a-18)
   base=(a+9+(b-a-18-delta)*(.52+.39*cos(f.o[0]*2.63+z*2.15+i)))
   u=(pts[:,0]+f.o[1]*.726+f.o[0]*.449)/wrap
   uv=np.column_stack([u,(base+delta*A([1,1,0,0]))/2048])
  f.m.face(f.p(pts),tex,f.v*(z-H)+Z*(Y-y),uv)
def enrejado(f,a,b,z,h,d):
 # Cuatro paños continuos del retículo, con paso real de 98 mm en ambos ejes.
 vez=max(1,round((h-z)/.390))
 dz=(h-z)/vez;u=(b-a)*208/dz
 assert 0<u<1024,(u,a,b)
 for j in range(vez):
  l,t=(853,645)if j%2==0 else (645,853)
  for s in (-1,1):
   f.panel(a,b,z+j*dz,z+(j+1)*dz,d,'calado',s,coords([[0,l],[u,l],[u,t],[0,t]])/1024.)
def pasamonedas(f):
 m=f.m
 # El cajetín se abre hacia el empleado, con bandeja oxidada y billete olvidado.
 f.box(-.175,.175,-.082,.253,1.161,1.17,[None,'bronce','bronce','bronce','bronce','bronce'])
 for x in (-.175,.161):
  f.box(x,x+.014,-.079,.229,1.17,1.193,[None,'bronce','bronce','bronce','bronce','bronce'])
 hoja(f,-.016,.047,1.171,.147,.049,'billetes',.169)
 hoja(f,-.324,-.022,1.1624,.121,.137,'sello',-.139)
 # El registro queda detrás de la reja y separado de ambos montantes de latón.
 # El giro corresponde al taquillero. Las tapas sobresalen del bloque de hojas.
 libro=f.sub(.795,.167,1.161,pi/2+.033)
 libro.box(-.092,.092,-.123,.123,0.,.004,[None,None,'teja','teja','teja','teja'])
 libro.box(-.089,.087,-.119,.119,.0039,.036,[None,None,'lino','lino','lino','teja'])
 libro.box(-.092,.092,-.123,.123,.036,.041,[None,None,'teja','teja','teja','teja'])
 hoja(libro,0,0,.041,.184,.246,'libro')
def ventanilla(f):
 m=f.m
 # Las jambas bajan hasta el sobre. La cercha de madera se corta como un
 # único tablero y tiene el veteado horizontal, continuo incluso sobre la clave.
 r=.49;z=1.161
 n=26 if m.lod==1 else 12
 ang=np.linspace(pi,0,n+1)
 for a,b in zip(ang,ang[1:]):
  p=[cos(a)*r,z+sin(a)*r];q=[cos(b)*r,z+sin(b)*r]
  h=1.693
  pts=[p,q,[q[0],h],[p[0],h]]
  uv=[[.287+x/2.5,(1143-230.*(v-z)/(h-z))/2048.]for x,v in pts]
  f.face([[x,-.031,v]for x,v in pts],'roble',-1,uv)
  f.face([[x,.066,v]for x,v in pts],'roble',1,uv)
  # Una misma banda continua de latón da la vuelta al intradós.
  def punto(t,s,y):return [s*cos(t),y,z+s*sin(t)]
  def bronce(t,v):return [t*.314+.11,v/2048]
  for d,D,y,Y,u,v in [(r+.012,r+.009,-.029,-.042,1408,1401),(r+.009,r-.021,-.042,-.043,1401,1386),(r-.021,r-.026,-.043,.069,1386,1352)]:
   f.face([punto(a,d,y),punto(a,D,Y),punto(b,D,Y),punto(b,d,y)],'bronce',0,
          [bronce(a,u),bronce(a,v),bronce(b,v),bronce(b,u)])
 for i in (-1,1):madera(f,i*.485,i*.552,-.031,.066,1.161,1.695)
 if m.lod==1:pasamonedas(f)
def cartel(f,x,X,z,H,y,k):
 # Rótulo pequeño con dos puntos de suspensión en el bastidor.
 f.box(x,X,y,y+.018,z,H,['hierro','hierro',None,'hierro','hierro','hierro'])
 f.panel(x,X,z,H,y,k,uv=uvficha(k))
def puesto(f,w,marco,frente=False,back=False):
 l=f.m.lod;a=w/2;adosado=not frente and not back
 a0=1.047 if frente else a
 p=math.tan(pi/8)
 izq=p if frente or (adosado and (f.u@U)>.99)else 0.
 der=p if frente or (adosado and (f.u@V)<-.99)else 0.
 # Mantener los volúmenes del contrachapado aunque el frente lleve molduras.
 f.box(-a,a,-.016,.138,PISO,1.083,'roble'if l>2 or back else None,'wood',True)
 if l>2:return
 f.box(-a-.026,a+.026,-.134,.275,1.08,1.161,'roble'if back else None,'wood_desk',True)
 if not back:
  inglete(f,-a0,a0,izq,der,[(.142,.075),(-.046,.075),(-.046,.207),(-.026,.229),(-.014,.229)])
  inglete(f,-a0,a0,izq,der,[(-.016,.208),(-.016,1.073)],'cuarteron')
  inglete(f,-a0,a0,izq,der,[(.138,1.089),(.138,.075)])
  inglete(f,-a0,a0,izq,der,[(-.017,1.018),(-.052,1.032),(-.052,1.089)])
  inglete(f,-a0,a0,izq,der,[(.275,1.08),(-.119,1.08),(-.142,1.097),(-.142,1.145),(-.121,1.161),(.275,1.161),(.275,1.08)])
  if l==1:
   inglete(f,-a0,a0,izq,der,[(-.143,1.112),(-.143,1.13)],'bronce')
 f.box(-a-.039,a+.039,-.049,.135,2.669,2.776,'roble'if back else None,'wood')
 if not back:
  inglete(f,-a0,a0,izq,der,[(.135,2.669),(-.056,2.669),(-.056,2.727),(-.078,2.749),(-.078,2.783),(.135,2.783),(.135,2.669)])
 for x in (-a+.032,a-.032):
  f.box(x-.043,x+.043,-.043,.121,1.16,2.672,[None,None,'roble','roble','roble','roble'],'wood',seed=float(f.pt(x,.01,0)@A([.783,.174,0])))
 if frente:
  for x in (-.591,.591):
   f.box(x-.044,x+.044,-.039,.111,1.156,2.677,[None,None,'roble','roble','roble','roble'],'wood',seed=x)
   if l==1:f.box(x-.051,x+.051,-.052,.114,1.16,1.24,[None,'bronce','bronce','bronce',None,'bronce'])
  f.box(-.604,.604,-.027,.121,1.659,2.715,[None,None,None,None,'roble',None],'wood',True)
  f.panel(-.555,.555,1.684,2.673,-.032,'talla')
  marco(f,-.49,.49,-.058,1.928,2.147,'taquilla',.039,.036)
  ventanilla(f)
  if l==1:
   enrejado(f,-a+.042,-.588,1.162,2.68,.04);enrejado(f,.588,a-.042,1.162,2.68,.04)
 else:
  if not back and l==1:
   cortes=[-a+.04,0.,a-.04] if w>1.3 else [-a+.04,a-.04]
   for i,j in zip(cortes,cortes[1:]):enrejado(f,i,j,1.16,2.683,.027)
   if w>1.3:
    # Folleto de taquilla sujeto al paño lateral.
    f.panel(-.913,-.49,1.408,2.034,.022,'tarifa')
    f.panel(-.914,-.491,1.407,2.033,.023,'lino',1)
   else:
    cartel(f,-.365,.143,1.802,1.945,-.01,'placa')
    for x in [-.331,.108]:f.beam([x,-.002,1.923],[-.103,.028,2.682],.008,.009,'carbon',ends=False)
  if back:
   f.box(-a,a,.015,.089,1.156,2.684,'madera','wood',True)
   if l==1:
    f.panel(-1.064,-.311,1.351,2.111,-.004,'billete',uv=rectuv('billete'))
    f.panel(.251,.61,1.395,1.865,.011,'telegrama')
  if w>1.3:f.box(-.041,.041,-.042,.149,1.12,2.716,[None,None,'roble','roble','roble','roble'],'wood',seed=.714)
 if not back:f.box(-a,a,.04,.063,1.16,2.66,None,'guard')
def archivo(m):
 # Carpintería, cajetín para destinos, retirada de un cajón y libros de control.
 m.group='Taquillas · clasificador y libro'
 f=Frame(m,[5.838,4.35,0],-V)
 f.box(-1.073,1.396,-.65,.011,1.01,1.072,['roble','roble','roble','roble',None,'roble'])
 for x in (-.981,1.24):
  madera(f,x,x+.09,-.612,-.526,.072,1.01)
 f.box(-.793,.793,-.348,.002,1.072,1.891,[None,'roble',None,'roble',None,'roble'])
 f.panel(-.793,.793,1.072,1.891,-.348,'fichero')
 f.box(-.809,.809,-.372,.003,1.888,1.936,[None,'roble','roble','roble',None,'roble'])
 if m.lod!=1:return
 # El cajón del fichero asoma sin ocultar el hueco vacío y los separadores.
 f.box(-.465,-.166,-.548,-.346,1.279,1.322,[None,'madera','roble','roble',None,'roble'])
 f.box(-.467,-.162,-.571,-.547,1.277,1.456,['roble','roble','roble','roble','roble','roble'])
 f.box(-.383,-.248,-.599,-.568,1.341,1.372,'bronce')
 for x in (-.464,-.189):madera(f,x,x+.019,-.55,-.345,1.32,1.411,'madera',True)
 for j in range(3):
  f.box(-.439,-.195,-.529+j*.047,-.49+j*.047,1.32,1.466-j*.031,[None,'lino','lino','lino',None,'lino'])
 for x in (-.518,-.334,-.15,.034):
  altura=2.258+.066*cos(x*13.4)
  f.box(x,x+.172,-.275,-.016,1.934,altura,[None,'lino','teja' if x<-.30 else 'pino','madera',None,'madera'])
  f.box(x+.013,x+.159,-.279,-.273,2.104,2.175,[None,None,'lino',None,None,None])
 f.panel(.885,1.32,1.477,2.134,-.008,'telegrama')
 hoja(f,.987,-.35,1.073,.251,.298,'libro',.063)
def taquilla(m,marco):
 m.group='Taquillas · reja y mostrador'
 f=Frame(m,[3.941,2.531,0],unit([1.,-1.,0.]))
 l=m.lod
 a=f.pt(-1.047,0,0);b=f.pt(1.047,0,0)
 puesto(f,2.11,marco,frente=True)
 w=5.823-a[1]
 puesto(Frame(m,[a[0],a[1]+w*.5,0],-V),w,marco)
 w=5.842-b[0]
 puesto(Frame(m,[b[0]+w*.5,b[1],0],U),w,marco)
 puesto(Frame(m,[(a[0]+5.842)/2,5.818,0],U),5.842-a[0],marco,back=True)
 if l<=2:archivo(m)
