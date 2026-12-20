"""Mobiliario fijo de la estación. Las coordenadas de la galería dejan libre la diagonal."""
from sala import *
def lamina(f,x,X,y,z,H,tex,atras=False):
 if atras:f.panel(x,X,z,H,y,tex,1,rectuv(tex)[[1,0,3,2]])
 else:f.panel(x,X,z,H,y,tex,-1,rectuv(tex))
def marco(f,x,X,y,z,H,tex,adv=.045,r=.053,c='roble'):
 f.box(x-r,X+r,y,y+adv,z-r,H+r,c)
 lamina(f,x,X,y-.003,z,H,tex)
 if f.m.lod==1:
  for a in [z-r,H]:f.box(x-r,X+r,y-.017,y+.018,a,a+r,c)
  for a in [x-r,X]:f.box(a,a+r,y-.017,y+.018,z,H,c)
def asiento(f,w=2.69):
 m=f.m;l=m.lod
 a=w*.5
 if l<=2:
  for x in (-a+.103,a-.103):
   # Pies de fundición y costillar inclinado.
   f.box(x-.035,x+.035,-.284,.217,.364,.417,'hierro')
   f.beam([x,.129,.179],[x,.268,.935],.053,.085,'hierro',ends=False)
   f.beam([x,-.285,.009],[x,-.159,.385],.062,.081,'hierro',ends=False)
   f.beam([x,.20,.009],[x,.099,.385],.062,.081,'hierro',ends=False)
   if l==1:
    f.box(x-.043,x+.043,-.313,-.202,0.,.041,'carbon')
    f.box(x-.043,x+.043,.167,.255,0.,.041,'carbon')
    f.box(x-.026,x+.026,-.283,-.225,.381,.654,'hierro')
    f.box(x-.029,x+.029,-.284,.207,.603,.66,'hierro')
 if l==1:
  for i in range(5):
   v=-.263+i*.098
   f.box(-a+.02,a-.02,v,v+.087,.415,.456,'roble')
  for i in range(6):
   z=.476+i*.079;v=.131+i*.0148
   f.box(.001-a,a-.01,v,v+.045,z,z+.066,'roble')
  f.box(-a+.038,a-.038,-.243,.236,.028,.44,None,'wood',True)
  f.box(-a+.038,a-.038,.143,.27,.437,.917,None,'wood',True)
 else:
  f.box(-a,a,-.27,.20,.401,.459,'roble')
  f.box(-a,a,.151,.22,.461,.931,'roble')
def enrejado(f,a,b,z,h,d):
 # El calado coincide con los travesaños, dejando la ventanilla abierta.
 u=(b-a)/1.935
 for s in (-1,1):
  f.panel(a,b,z,h,d,'calado',s,coords([[0,849],[u*1024,849],[u*1024,649],[0,649]])/1024.)
def puesto(f,w,frente=False,back=False):
 l=f.m.lod;a=w/2
 f.box(-a,a,-.016,.138,PISO,1.083,'roble','wood',True)
 if l<=2:
  f.box(-a-.026,a+.026,-.134,.275,1.08,1.161,'roble','wood_desk',True)
  f.box(-a,a,-.041,.139,PISO,.274,'roble')
  if l==1:
   for x in np.linspace(-a+.061,a-.061,max(3,int(w/.244))):f.box(x-.017,x+.017,-.031,-.014,.271,1.08,'madera')
  f.box(-a-.039,a+.039,-.049,.135,2.669,2.776,'roble','wood')
  for x in (-a+.032,a-.032):f.box(x-.043,x+.043,-.043,.121,1.16,2.672,'roble','wood')
  if frente:
   for x in (-.591,.591):
    f.box(x-.044,x+.044,-.039,.111,1.156,2.677,'roble','wood')
   f.box(-.604,.604,-.027,.121,1.659,2.715,'roble','wood',True)
   marco(f,-.525,.525,-.056,2.035,2.28,'taquilla',.043,.041)
   f.box(-.156,.156,.014,.254,1.159,1.175,'bronce')
   if l==1:
    enrejado(f,-a,-.59,1.162,2.7,.04);enrejado(f,.59,a,1.162,2.7,.04)
  else:
   if not back and l==1:enrejado(f,-a,a,1.16,2.711,.027)
   if back:
    f.box(-a,a,.015,.089,1.156,2.684,'madera','wood',True)
    if l==1:lamina(f,-.501,.501,-.001,1.329,2.226,'billete')
   if w>1.3:f.box(-.041,.041,-.042,.149,1.12,2.716,'roble','wood')
  if not back:
   f.box(-a,a,.04,.063,1.16,2.66,None,'guard')
def taquilla(m):
 m.group='Taquillas · reja y mostrador'
 f=Frame(m,[3.941,2.531,0],unit([1.,-1.,0.]))
 l=m.lod
 a=f.pt(-1.047,0,0);b=f.pt(1.047,0,0)
 puesto(f,2.11,frente=True)
 w=5.823-a[1]
 puesto(Frame(m,[a[0],a[1]+w*.5,0],-V),w)
 w=5.842-b[0]
 puesto(Frame(m,[b[0]+w*.5,b[1],0],U),w)
 puesto(Frame(m,[(a[0]+5.842)/2,5.818,0],U),5.842-a[0],back=True)
 if l<=2:
  m.box([5.04,3.073,1.707],[5.843,4.245,1.764],'roble')
  for i in range(4):m.box([5.216,3.161+i*.204,1.764],[5.704,3.287+i*.204,2.171-i*.018],'lino' if i%2 else 'teja')
def paneles(m):
 m.group='Recorrido · avisos'
 # Franja libre de espera y frente cerrado del despacho.
 e=Frame(m,[5.84,0,0],-V)
 e.box(-.985,.456,-.066,.022,.068,2.741,'roble')
 lamina(e,-.894,.365,-.071,.106,2.626,'puerta')
 e.box(-1.032,.507,-.087,.01,2.714,2.829,'marfil')
 marco(e,1.785,3.363,-.074,1.254,3.245,'horario',.089,.084)
 if m.lod==1:
  e.box(1.538,3.643,-.184,.021,1.044,1.117,'roble')
  e.box(-.943,.405,-.134,-.069,.768,.884,'madera')
  e.beam([-.958,-.118,1.818],[.409,-.118,1.391],.087,.143,'madera')
  e.box(.726,1.511,-.018,.02,1.207,2.291,'madera')
  lamina(e,.766,1.476,-.021,1.254,2.242,'afiche')
  # Cartel de trenes y puerta de ciudad leídos a lo largo de los respectivos itinerarios.
  f=Frame(m,[-6.2,0,0],-V)
  marco(f,-5.072,-2.887,-.054,3.705,4.144,'taquilla',.073,.028,'pino')
  f=Frame(m,[-5.807,0,0],V)
  marco(f,2.891,5.063,-.032,3.431,3.891,'salida',.063,.041,'pino')
  f=Frame(m,[-18.139,0,0],V)
  marco(f,-.535,.964,-.054,1.284,2.499,'billete',.057,.05)
  # Aviso sobre la interrupción del servicio en la jamba, sin tapar la señal de salida.
  f=Frame(m,[0,-6.14,0],-U)
  lamina(f,-2.186,-1.685,-.014,1.346,1.939,'hoja')
  f=Frame(m,[-18.50,0.,0.],-V)
  marco(f,-3.249,-2.717,-.032,1.627,2.132,'plaque',.056,.022,'hierro')
def maleta(m):
 m.group='Galería · maleta olvidada'
 f=Frame(m,[-3.339,4.746,PISO],unit([1,-.324,0]))
 f.box(-.349,.349,-.198,.198,.001,.194,'roble','leather',True)
 f.box(-.355,.355,-.203,.203,.151,.176,'carbon')
 q=[[-.348,-.195,.195],[.348,-.195,.195],[.348,.195,.195],[-.348,.195,.195]]
 f.m.face(f.p(q),'equipaje',Z,rectuv('equipaje'))
 for d in (-1,1):
  a=d*.224
  f.box(a-.026,a+.026,-.211,.205,.013,.188,'carbon')
  f.box(a-.031,a+.031,-.217,-.204,.082,.164,'bronce')
  f.box(d*.091-.011,d*.091+.011,-.257,-.196,.099,.12,'bronce')
 f.box(-.094,.094,-.267,-.245,.094,.126,'roble')
def trozos(m):
 m.group='Sala · restos de uso'
 r=np.random.default_rng(1425)
 for x,y,n in [(-15.64,-5.171,14),(-8.33,5.927,12),(4.981,-3.31,9),(-3.17,5.191,5),(-1.77,-5.827,9)]:
  for i in range(n):
   u=x+r.uniform(-.524,.46);v=y+r.uniform(-.35,.17)
   f=Frame(m,[u,v,PISO+.0014+i*.00042],unit([r.uniform(-1,1),r.uniform(-1,1),0]))
   if i or x< -12:
    h=r.uniform(.032,.119)
    p=coords([[h*.5,0,0],[-h*.46,h*.36,.0018],[-h*r.uniform(.09,.44),-h*.26,.0003]])
    m.face(f.p(p),'marfil'if i%3 else 'pino',Z)
   else:
    m.face(f.p([[-.124,-.142,.0],[.124,-.142,0],[.124,.142,0],[-.124,.142,0]]),'hoja',Z,rectuv('hoja'))
def ajuar(m):
 if m.lod>3:return
 taquilla(m)
 m.group='Espera · bancos'
 for p,u,w in [([-12.29,5.564,PISO],U,3.018),([-3.357,5.637,PISO],U,2.71),([5.331,-2.491,PISO],-V,2.56)]:
  asiento(Frame(m,p,u),w)
 if m.lod<=2:paneles(m)
 if m.lod==1:maleta(m);trozos(m)
