from valvulas_v import *
from rotulo_v import papel
import random
rng=random.Random(652)
def editar(d,cut,swap):
 p=d/'cafe.py'
 cut(p,' # Key register with trapezoidal body',' for z in [1.50,2.04]:')
 cut(p,' # Kitchen worktop, sink basins',' # Sheer curtains parked')
 cut(p,' # Espresso machine with rolled side armor',' # Split and chipped glaze')
 cut(p,'  for i in (0,1,3,4,7,9):cup',' # Sheer curtains parked')
 swap(p,
 ("    quad('Paño frontal'", "    if mode=='tablero' and low>mid:continue\n    quad('Paño frontal'"),
 ("   box('Protección del paño','vidrio',a+.09,fy-.015,.65,b-.09,fy+.015,3.52,4,True,False)", """   if mode=='tablero':
    box('Protección del paño','vidrio',a+.09,fy-.015,.65,mid+.03,fy+.015,3.52,4,True,False)
    box('Tablones físicos','madera',mid+.03,fy-.1,.72,b-.09,fy-.055,1.88,4,True,False)
   else:box('Protección del paño','vidrio',a+.09,fy-.015,.65,b-.09,fy+.015,3.52,4,True,False)"""),
 ("8.23,hi,3.57),(8.23,lo,3.57)","8.23,hi,2.82 if lo==-1.72 else 3.57),(8.23,lo,2.82 if lo==-1.72 else 3.57)"),
 ("8.24,hi,3.57,4,True,False)","8.24,hi,2.82 if lo==-1.72 else 3.57,4,True,False)"))
def filtrar(n,q):
 return n not in 'Hoja abierta|Hoja acristalada|Anclaje de tirador|Tirador|Hoja de reparto retirada|Nervio de la hoja|Cerco de reparto|Cabezal de reparto|Carta del café'.split('|')
def roturas(t):
 # Dientes siempre apoyados sobre el carril de aluminio. El paño perdido también se quita de la colisión.
 def rotura(dx,x,z,ancho,dientes):
  def p(u,v):return (x+u*ancho,-4.15,z+v) if dx else(8.23,x+u*ancho,z+v)
  for(a,h),(b,k)in zip(dientes,dientes[1:]):
   caja=[p(a,0),p(b,0),p(b,k),p(a,h)]
   if k==0:caja.pop(2)
   if h==0:caja.pop()
   if len(caja)<3:continue
   t.mesh('Vidrio roto','glass',caja,[range(len(caja))],twosided=True,tier=3)
   t.span('Canto expuesto','enamel',p(a,h),p(b,k),.0035,.0048,tier=2)
 rotura(True,-1.835,2.795,2.395,[(0,-.58),(.09,-.26),(.104,-.31),(.28,-.091),(.37,-.168),(.46,0),(.68,0),(.712,-.062),(.776,-.021),(.89,-.21),(.924,-.17),(1,-.38)])
 rotura(True,-1.835,.667,2.395,[(0,1.282),(.16,1.176),(.204,1.01),(.261,1.24),(.48,.91),(.58,.68),(.838,.926),(1,1.429)])
 rotura(True,-1.835,3.519,2.395,[(0,-.714),(.39,-.714),(.43,-.591),(.46,-.604),(.621,-.232),(.752,-.338),(.90,-.327),(1,-.586)])
 rotura(False,-1.72,3.563,2.33,[(0,-.59),(.16,-.343),(.23,-.392),(.36,-.131),(.48,-.41),(.49,-.231),(.73,0),(.86,0),(.945,-.22),(1,-.612)])
 rotura(False,-1.72,2.829,2.33,[(0,.069),(.229,.171),(.286,.082),(.344,.094),(.462,0),(.78,0),(.828,.097),(.91,.029),(1,.073)])
def propio(n,sc):return(pathwin('blt_once_si01/'+n+'_co.paa'),'',sc)
loza=propio('porcelana',.18);goma=propio('goma',.12);cafe=propio('cafe',.21)
def taza(t,x,y,z,phi,franja='green',escala=1,mancha=False):
 h=escala
 perfil=[(.026,0),(.03,.003),(.031,.01),(.043,.024),(.048,.045),(.0495,.072),(.048,.076),(.044,.0755),(.043,.071),(.041,.043),(.037,.03),(.029,.017)]
 torno(t,'Taza de loza',loza,x,y,z,[(r*h,a*h)for r,a in perfil],18,tier=1,cerrar=True)
 torno(t,'Filete de esmalte',franja,x,y,z,[(.04935*h,.062*h),(.0498*h,.067*h)],18,tier=1)
 camino=[[x+h*(.042+.027*cos(a))*cos(phi),y+h*(.042+.027*cos(a))*sin(phi),z+h*(.042+.021*sin(a))]for a in np.linspace(-1.73,1.51,13)]
 codo(t,'Asa de taza',loza,camino,h*.0054,6,.0048*h,1)
 if mancha:t.rod('Poso seco',cafe,(x,y,z+.0166*h),(x,y,z+.018*h),.029*h,16,tier=1)
def huella(t,x,y,z,r,mat=cafe):
 # Cerco con dos roturas y depósitos discontinuos. Sin parches cuadrados.
 for j in range(49):
  if j in (6,7,8,31,32,33,34):continue
  p=[]
  for k,o in ((j,0),(j,1),(j+1,1),(j+1,0)):
   a=k*tau/49;w=r*(.079+.036*sin(5*a)+.026*cos(11*a))
   R=r*(1+.013*cos(6*a))+(o-.5)*w
   p.append((x+R*cos(a),y+R*sin(a),z))
  t.mesh('Huella de café',mat,p,[[0,1,2,3]],tier=1)
 for i in range(7):
  a=i*2.39;r0=r*rng.uniform(1.09,1.53);b=r*rng.uniform(.028,.123)
  ox=x+cos(a)*r0;oy=y+sin(a)*r0
  t.mesh('Gotas de café',mat,[(ox+b*cos(a),oy+b*.73*sin(a),z)for a in np.arange(8)*tau/8],[range(8)],tier=1)
def cubierta(t,x,y,z,w,d,h,radio):
 # Chapa plegada. La ranura exterior define un cuarto de círculo con una sola normal por costura.
 vs=[];fs=[];ns={};M=6;N=(M+1)*4
 for j,(zz,m)in enumerate([(0,.009),(.003,.003),(.009,0),(h-.017,0),(h-.006,.005),(h,.018)]):
  for i,(u,v)in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
   for k in range(M+1):
    a=i*pi/2+k*pi/(2*M)
    vs.append((x+u*(w*.5-radio)+(radio-m)*cos(a),y+v*(d*.5-radio)+(radio-m)*sin(a),z+zz))
 for j in range(5):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N
   if i%(M+1)<M:
    vecs=[]
    for q in (i,i+1):
     th=(q//(M+1)+q%(M+1)/M)*pi/2
     vecs.append(unit(np.array((cos(th),sin(th),[-2.,-.5,0,.46,1.9][j]))))
    ns[len(fs)]=vecs+vecs[::-1]
   fs.append((a,b,b+N,a+N))
 fs+=[list(reversed(range(N))),list(range(5*N,6*N))]
 t.mesh('Tapa embutida','steel',vs,fs,tier=3,smooth=ns)
def expreso(t):
 # Todo el alto disponible entre bandeja y capota queda resuelto por piezas contiguas.
 cubierta(t,-1.710,1.172,1.027,1.232,.638,.066,.059)
 tabla(t,'Vaso de desagüe',goma,(-1.710,1.047,1.096),(1.008,.315,.006),.008,tier=2)
 for j in range(28):
  t.box('Rejilla inox','steel',(-2.19195+j*.0357,1.047,1.102),(.026,.304,.006),tier=1)
 tabla(t,'Panel de retorno','iron',(-1.710,1.415,1.2665),(.968,.119,.347),.012,tier=3)
 cubierta(t,-1.710,1.210,1.440,1.204,.610,.218,.061)
 for z in (1.468,1.632):
  t.box('Filete de latón','aged',(-1.71,.902,z),(1.065,.006,.006),tier=2)
 for s in (-1,1):
  x=-1.71+s*.54
  tabla(t,'Carrillo pintado','green',(x,1.225,1.2665),(.112,.516,.347),.018,tier=3)
  for j in range(5):t.box('Ventilación de motor',goma,(x+s*.057,1.102+.062*j,1.312),(.002,.021,.132),tier=1)
  t.rod('Cuello de llave','steel',(x,.905,1.548),(x,.873,1.548),.033,16,tier=2)
  t.rod('Volante de baquelita',goma,(x,.873,1.548),(x,.819,1.548),.043,24,.048,tier=2)
  for i in range(10):
   th=i*tau/10;xx=x+.045*cos(th);zz=1.548+.045*sin(th)
   t.rod('Tallado de llave',goma,(xx,.864,zz),(xx,.825,zz),.005,7,tier=1)
  t.rod('Índice de vapor',loza,(x,.819,1.548),(x,.817,1.548),.023,18,tier=1)
  t.span('Marca de posición','red',(x,.815,1.548),(x+.012*s,.815,1.562),.004,.003,tier=1)
  # Tubo de vapor que sale de su casquillo hacia el frente, sin internarse en la chapa lateral.
  t.rod('Casquillo de vapor','steel',(x,.967,1.372),(x,.938,1.372),.029,18,.024,tier=2)
  cont=[(x,.943,1.372),(x,.916,1.372)]
  cont+=[(x,.916-.041*sin(a),1.331+.041*cos(a))for a in np.linspace(.13,1.56,7)]
  cont+=[(x-s*.007,.875,1.306),(x-s*.056,.891,1.194),(x-s*.06,.892,1.172)]
  codo(t,'Tubo de vapor','steel',cont,.0097,12,.0033,2)
  t.rod('Boquilla de vapor','iron',cont[-2],cont[-1],.0128,14,.0108,tier=1)
  for z in (1.48,1.619):
   t.rod('Cabeza de tornillo','iron',(x-s*.073,.905,z),(x-s*.073,.901,z),.008,12,tier=1)
   t.span('Ranura',goma,(x-s*.078,.900,z),(x-s*.068,.900,z+.002),.0014,.001,tier=1)
 for j,x in enumerate((-1.95,-1.47)):
  torno(t,'Grupo cromado','steel',x,1.072,1.317,[(.047,0),(.064,.013),(.069,.024),(.080,.028),(.080,.046),(.065,.057),(.056,.087),(.076,.097),(.076,.123)],24,cerrar=True,tier=2)
  aro(t,'Junta de grupo',goma,(x,1.072,1.366),(0,0,1),.077,.0036,24,6)
  t.rod('Cuello de filtro','steel',(x+.017,1.013,1.349),(x+.048,.922,1.326),.014,12,tier=2)
  t.rod('Portafiltro',goma,(x+.048,.922,1.326),(x+.103,.751,1.282),.017,16,.024,tier=2)
  for s in (-1,1):
   t.rod('Surtidor','steel',(x,1.072,1.317),(x+s*.021,1.072,1.283),.009,10,tier=1)
  taza(t,x,1.069,1.105,(-1)**j*.51,mancha=True)
 manometro(t,(-1.857,.878,1.548),(0,-1,0),.067,.11)
 for j in range(4):
  x=-1.701+.081*j;t.rod('Pulsador',goma,(x,.905,1.547),(x,.875,1.547),.023,18,tier=2)
  t.rod('Testigo','red'if j==3 else loza,(x,.875,1.547),(x,.872,1.547),.016,16,tier=1)
 for x in (-2.16,-1.26):t.rod('Soporte de galería','steel',(x,1.438,1.658),(x,1.438,1.708),.008,10,tier=2)
 t.rod('Galería de tazas','steel',(-2.16,1.438,1.708),(-1.26,1.438,1.708),.009,10,tier=2)
 for j in range(4):taza(t,-2.066+.223*j,1.232+.046*sin(8*j),1.658,j*3.2,escala=.93)
 t.box('Cafetera física','steel',(-1.710,1.172,1.3425),(1.205,.596,.631),visible=False,solid=True)
def detalle(t):
 paso(t,'Sala','x',-4.15,.65,2.85,2.704,'cafe',1)
 paso(t,'Reparto','x',5.06,-4.075,-2.525,2.43,'green',1)
 t.box('Tragaluz de entrada','glass',(1.75,-4.15,3.151),(2.20,.029,.758),solid=True)
 t.box('Parteluz de entrada','steel',(1.75,-4.15,3.151),(.049,.082,.758))
 expreso(t);papel(t);roturas(t)
 t.prop('cashier',-.078,1.247,1.027,180)
 for j in range(5):torno(t,'Platillo',loza,-.801,1.186,1.027+.011*j,[(.054,0),(.067,.002),(.11,.017),(.11,.022),(.098,.021),(.062,.008)],22,cerrar=True,tier=1)
 for z in (1.537,2.077):
  for j in (0,1,3,4,8):taza(t,-2.1+j*.203,3.227+.026*sin(j*j+z),z,j*2.46+z,'green'if j<3 else 'iron')
 for x,y,r in ((.443,1.062,.037),(.561,1.114,.033),(.71,1.40,.035)):huella(t,x,y,1.0284,r)
 taza(t,.443,1.318,1.027,-.34,mancha=True)
 # Fregadero orientado con el copete a la pared. Mesa de trabajo contigua.
 t.prop('case_sink_a',-7.478,4.59,0,-90)
 t.prop('kitchen_unit_a_dz',-6.186,4.614,0)
 for j,(x,y,a)in enumerate([(-5.726,-1.96,89),(4.959,-1.351,94),(5.644,2.758,82)]):
  top=t.prop('kitchen_table_a',x,y,0,a)
  t.prop('kitchen_chair_a',x-.172,y-.911,0,180+(-5,12,22)[j])
  t.prop('kitchen_chair_a',x+.19,y+.915,0,(11,4,-13)[j])
  if j!=1:huella(t,x+.121,y+.24,top+.0012,.033)
  if j==2:taza(t,x-.372,y-.226,top,1.81,mancha=True)
