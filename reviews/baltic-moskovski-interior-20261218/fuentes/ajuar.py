"""Mobiliario fijo de la estación. Las coordenadas de la galería dejan libre la diagonal."""
from ebanisteria import *
def lamina(f,x,X,y,z,H,tex,atras=False):
 if atras:f.panel(x,X,z,H,y,tex,1,rectuv(tex)[[1,0,3,2]])
 else:f.panel(x,X,z,H,y,tex,-1,rectuv(tex))
def marco(f,x,X,y,z,H,tex,adv=.045,r=.053,c='roble'):
 if f.m.lod!=1:
  f.box(x-r,X+r,y,y+adv,z-r,H+r,c)
  lamina(f,x,X,y-.003,z,H,tex);return
 # Cerco con corte a inglete, sin las tapas de cinco cajas superpuestas.
 def esquinas(v,d):
  return coords([[x-v,d,z-v],[X+v,d,z-v],[X+v,d,H+v],[x-v,d,H+v]])
 paredes=esquinas(r,y+adv)
 anillo=esquinas(r,y-.011)
 labio=esquinas(.23*r,y-.023)
 interior=esquinas(0,y-.003)
 for i in range(4):
  j=(i+1)%4
  a,b,w,q=LAME[c]
  u=(X-x if i%2==0 else H-z)/w
  inicio=.314*x+i*.17
  for v,V,alto,bajo in [(paredes,anillo,.14,.35),(anillo,labio,.35,.55),(labio,interior,.55,.72)]:
   k=[v[i],v[j],V[j],V[i]]
   uu=coords([[inicio,alto],[inicio+u,alto],[inicio+u,bajo],[inicio,bajo]])
   uu[:,1]=(a+(b-a)*uu[:,1])/2048
   # Del extremo posterior a la cara del cerco. Derecha cruz profundidad
   # negativa mira hacia abajo en el listón inferior.
   f.face(k,c,0,uu)
 lamina(f,x,X,y-.003,z,H,tex)
def paneles(m):
 m.group='Recorrido · avisos'
 # Franja libre de espera y frente cerrado del despacho.
 e=Frame(m,[5.84,0,0],-V)
 servicio(e)
 marco(e,1.785,3.363,-.074,1.254,3.245,'horario',.089,.084)
 if m.lod==1:
  e.box(1.538,3.643,-.184,.021,1.044,1.117,'roble')
  for x in (1.702,3.468):
   e.beam([x,.013,.936],[x,-.154,1.052],.034,.024,'hierro',ends=False)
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
  lamina(f,-2.087,-1.788,-.098,1.438,1.78,'hoja')
  f=Frame(m,[-18.50,0.,0.],-V)
  marco(f,-3.249,-2.717,-.032,1.627,2.132,'plaque',.056,.022,'hierro')
def maleta(m):
 m.group='Galería · maleta olvidada'
 f=Frame(m,[-3.339,4.746,PISO],unit([1,-.324,0]))
 f.box(-.349,.349,-.198,.198,.001,.194,None,'leather',True)
 # Esquinas curvas con vivos de latón. Los cantos y la tapa comparten correas.
 borde=coords([(x+.036*cos(a),y+.036*sin(a))for i,(x,y) in enumerate([(.313,.162),(-.313,.162),(-.313,-.162),(.313,-.162)])
               for a in np.linspace(i*pi/2,(i+1)*pi/2,4)])
 n=len(borde)
 def punto(i,z):return [*borde[i],z]
 def lateral(ind,h,j):
  x,y=borde[ind]
  if j==0:u=1311+x*548
  else:u=1311+y*929
  return [(u/2048),(1434+j*118+106*(.194-h)/.193)/2048]
 def tapa(i):
  x,y=borde[i];return [(908+556*x)/2048,(1546-556*y)/2048]
 for i in range(n):
  j=(i+1)%n
  eje=int(abs(borde[i,0]+borde[j,0])>.674)
  f.face([punto(i,.001),punto(j,.001),punto(j,.194),punto(i,.194)],'cuero',0,
         [lateral(i,.001,eje),lateral(j,.001,eje),lateral(j,.194,eje),lateral(i,.194,eje)])
  m.face(f.p([[0,0,.194],punto(i,.194),punto(j,.194)]),'tapa',Z,[[908/2048,1546/2048],tapa(i),tapa(j)])
 for d in (-1,1):
  a=d*.224
  f.box(a-.031,a+.031,-.209,-.197,.084,.162,['bronce','bronce','bronce','bronce',None,'bronce'])
  f.box(a-.012,a+.012,-.218,-.207,.11,.157,[None,'hierro','hierro','hierro',None,'hierro'])
  f.box(d*.091-.011,d*.091+.011,-.251,-.197,.097,.123,['bronce','bronce','bronce','bronce',None,'bronce'])
 f.box(-.102,.102,-.265,-.241,.092,.13,'carbon')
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
 taquilla(m,marco)
 m.group='Espera · bancos'
 for p,u,w in [([-12.29,5.564,PISO],U,3.018),([-3.357,5.637,PISO],U,2.71),([5.331,-2.491,PISO],-V,2.56)]:
  asiento(Frame(m,p,u),w)
 if m.lod<=2:paneles(m)
 if m.lod==1:maleta(m);trozos(m)
