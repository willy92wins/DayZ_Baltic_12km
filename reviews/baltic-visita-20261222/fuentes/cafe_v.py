from valvulas_v import *
import random
rng=random.Random(652)
def editar(d,cut,swap):
 p=d/'cafe.py'
 cut(p,' # Key register with trapezoidal body',' for z in [1.50,2.04]:')
 cut(p,' # Kitchen worktop, sink basins',' # Sheer curtains parked')
 cut(p,' # Mineral scale beneath a group',' # Split and chipped glaze')
 cut(p,' for j in range(2):\n  for i in range(4-j):cup',' for z in [1.50,2.04]:')
 cut(p,' for xx in [-1.97,-1.49]:\n  turn',' for xx in [-2.235,-1.22]:')
 cut(p,'  for i in (0,1,3,4,7,9):cup',' # Sheer curtains parked')
 swap(p,('for j in range(4):\n     a=i*pi/2+j*pi/6','for j in range(7):\n     a=i*pi/2+j*pi/12'),('for j in range(16):\n    a=16*i+j;b=16*i+(j+1)%16','for j in range(28):\n    a=28*i+j;b=28*i+(j+1)%28'),('fs.append([a,b,b+16,a+16])','fs.append([a,b,b+28,a+28])'),('for i in range(1,15):fs.extend([[0,i+1,i],[80,80+i,81+i]])','for i in range(1,27):fs.extend([[0,i+1,i],[140,140+i,141+i]])'))
def filtrar(n,q):
 return n not in 'Hoja abierta|Hoja acristalada|Anclaje de tirador|Tirador|Hoja de reparto retirada|Nervio de la hoja|Cerco de reparto|Cabezal de reparto|Bandeja de goteo|Canal de bandeja|Costado de cafetera|Botón de dosis'.split('|')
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
def expreso(t):
 tabla(t,'Bandeja de goteo','steel',(-1.695,1.17,1.064),(1.24,.63,.074),.029,tier=3)
 tabla(t,'Vaso de desagüe','black',(-1.711,1.041,1.102),(1.03,.298,.006),.008,tier=2)
 for j in range(26):
  t.box('Rejilla inox','steel',(-2.208+j*.0397,1.041,1.108),(.028,.292,.006),tier=1)
 for x in (-2.26,-1.16):
  tabla(t,'Carrillo cromado','steel',(x,1.22,1.335),(.114,.54,.52),.029,tier=3)
  a=-.018 if x<-2 else .018
  codo(t,'Lanceta vapor','steel',[(x-a*2,1.043,1.465),(x-a*2,.992,1.363),(x-a*3,.932,1.258),(x-a*3,.919,1.222)],.011,12)
  t.rod('Regulador de vapor','black',(x-a*1.6,.94,1.527),(x-a*1.6,.86,1.527),.042,20,tier=2)
  t.rod('Índice de vapor','enamel',(x-a*1.6,.858,1.527),(x-a*1.6,.854,1.527),.017,12,tier=1)
 for j,x in enumerate((-1.97,-1.49)):
  torno(t,'Grupo cromado','steel',x,1.063,1.317,[(.047,0),(.064,.013),(.069,.024),(.080,.028),(.08,.046),(.065,.057),(.056,.087),(.076,.097),(.076,.135)],22,cerrar=True,tier=2)
  t.rod('Cuello de filtro','steel',(x,1.045,1.351),(x+.043,.934,1.315),.014,12,tier=2)
  t.rod('Portafiltro',goma,(x+.038,.946,1.318),(x+.100,.778,1.283),.018,16,.024,tier=2)
  for s in (-1,1):
   t.rod('Surtidor','steel',(x,1.059,1.326),(x+s*.021,1.059,1.287),.009,10,tier=1)
  taza(t,x,1.05,1.111,(-1)**j*.51,mancha=True)
 manometro(t,(-1.844,.898,1.541),(0,-1,0),.070,.11)
 for j in range(4):
  x=-1.674+.078*j;t.rod('Pulsador','black',(x,.918,1.547),(x,.882,1.547),.023,16,tier=2)
  t.rod('Testigo','red'if j==3 else'enamel',(x,.882,1.547),(x,.879,1.547),.016,16,tier=1)
 for j in range(4):taza(t,-2.066+.223*j,1.232+.046*sin(8*j),1.650,j*3.2,escala=.93)
 t.box('Cafetera física','steel',(-1.704,1.18,1.337),(1.197,.597,.618),visible=False,solid=True)
def detalle(t):
 paso(t,'Sala','x',-4.15,.65,2.85,2.704,'cafe',1)
 paso(t,'Reparto','x',5.06,-4.075,-2.525,2.43,'green',1)
 t.box('Tragaluz de entrada','glass',(1.75,-4.15,3.151),(2.20,.029,.758),solid=True)
 t.box('Parteluz de entrada','steel',(1.75,-4.15,3.151),(.049,.082,.758))
 expreso(t)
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
