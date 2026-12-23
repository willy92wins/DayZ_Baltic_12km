from suelo_v import *
from valvulas_v import *
DZETA=.024
def editar(d,cut,swap):
 # Ascenso suave de la chapa, el contacto y el bastidor. Los 10 vértices exteriores conservan su cota.
 p=d/'bascula.py'
 swap(p,(' return pieces,road',f''' def levantar(v):
  v=v.copy();u=np.clip((5.-np.abs(v[:,0]))/1.4,0.,1.)
  v[:,2]+={DZETA}*u*u*(3-2*u)
  return v
 return [(n,k,levantar(v),f,col,uv) for n,k,v,f,col,uv in pieces],[levantar(v)for v in road]'''),
 ('p[:,2]-1.106',f'p[:,2]-{1.106+DZETA}'))
def reloj(t):
 # Conservar la esfera legible del autor. Añadir vidrio, aro de presión, tornillería y ajuste de tara.
 z=1.106+DZETA;F=(0,-1,0)
 aro(t,'Cerco de latón', 'iron',(0.,1.61,z),F,.272,.0067,48,8,2)
 aro(t,'Junta del cristal','coal',(0.,1.606,z),F,.265,.0035,48,6,2)
 # Guardar los dos milímetros de holgura entre la aguja y su protector.
 t.mesh('Cristal de esfera','glass',[(.264*cos(a),1.6005,z+.264*sin(a))for a in np.arange(48)*tau/48],[range(48)],tier=2)
 for j in range(8):
  a=tau*(j+.5)/8;x=.284*cos(a);h=z+.284*sin(a)
  t.rod('Cabeza de apriete','steel',(x,1.617,h),(x,1.609,h),.006,9,.005,tier=1)
  t.span('Ranura del tornillo','coal',(x-.004,1.6087,h-.0013),(x+.004,1.6087,h+.0013),.0014,.001,tier=1)
 # Nervio de refuerzo y tapa de inspección en el reverso, visible desde la caseta.
 t.rod('Tapa de ajuste','green',(0,1.714,z),(0,1.737,z),.176,32,.166,tier=3)
 aro(t,'Aro de revisión','iron',(0,1.736,z),F,.164,.0047,32,6,2)
 for j in range(4):
  a=tau*(j+.5)/4;x=.144*cos(a);h=z+.144*sin(a)
  t.rod('Perno trasero','aged',(x,1.737,h),(x,1.749,h),.011,6,tier=2)
 t.rod('Vástago de tara','steel',(0,1.737,z),(0,1.793,z),.021,12,tier=2)
 t.rod('Tuerca de tara','coal',(0,1.771,z),(0,1.80,z),.047,20,.044,tier=2)
 for a in np.arange(12)*tau/12:
  x=.044*cos(a);h=z+.044*sin(a)
  t.rod('Moleteado','black',(x,1.776,h),(x,1.796,h),.004,6,tier=1)
 for s in (-1,1):
  t.rod('Nervio de la columna','green',(s*.096,1.614,.173),(s*.084,1.614,.731),.009,10,.006,tier=2)
def detalle(t):
 reloj(t)
 # La habitación del pesador se abre hacia la plataforma y al este. Los pies siguen el suelo real.
 MAT['wave']=('metal/metal_wave',2.45)
 x,X,y,Y=-4.895,-1.185,2.50,4.611
 h=.076
 def z(b):return 2.709-(b-y)*.166
 t.box('Suelo de la caseta','plank',((x+X)/2,(y+Y)/2,h-.088),(X-x+.183,Y-y+.153,.176),solid=True,walk=True)
 for a in (x,X):
  for b in (y,Y):base_suelo(t,'Poste del pesador','timber',a,b,a,b,z(b),.14)
  t.span('Cabio','timber',(a,y-.343,z(y-.343)),(a,Y+.243,z(Y+.243)),.15,.161,tier=3)
  for b,s in ((y,1),(Y,-1)):t.span('Jabalcón','oak',(a,b,z(b)-.616),(a,b+.557*s,z(b+.557*s)),.09,.113,tier=3)
 for b in (y,Y):t.box('Carrera','plank',((x+X)/2,b,z(b)-.117),(X-x+.214,.142,.16),tier=4)
 for i in range(4):
  a=x+.335+i
  t.span('Correa','oak',(a,y-.301,z(y-.301)),(a,Y+.227,z(Y+.227)),.094,.12,tier=3)
 t.span('Tejadillo de la cooperativa','wave',((x+X)/2,y-.42,z(y-.42)+.095),((x+X)/2,Y+.31,z(Y+.31)+.095),X-x+.75,.057,solid=True)
 for i in range(5):
  a=x-.291+i*1.065
  t.span('Unión de chapa','iron',(a,y-.43,z(y-.43)+.129),(a,Y+.32,z(Y+.32)+.129),.018,.021,tier=3)
 for i in range(10):
  t.box('Tabla de fondo','paint'if i%3 else'old',((x+X)/2,Y,h+.101+i*.209),(X-x-.109,.065,.201),tier=4,shift=(i*.27,i*.04))
 for i in range(5):
  t.box('Petillo de poniente','paint',(x,(y+Y)/2,h+.101+i*.209),(.072,Y-y-.105,.201),tier=4)
 t.box('Fondo físico','oak',((x+X)/2,Y,1.121),(X-x,.072,2.09),solid=True,visible=False)
 t.box('Petillo físico','oak',(x,(y+Y)/2,.597),(.072,Y-y,1.048),solid=True,visible=False)
 t.box('Alféizar','timber',(x,(y+Y)/2,1.149),(.194,Y-y,.055),tier=3)
 # Ventanilla de atención. Todo el material de explotación se resuelve con originales del juego.
 p=t.prop
 top=p('desk_office',-3.691,3.126,h,0)
 p('kitchen_chair_a',-3.558,3.963,h,8)
 p('radio_b',-4.369,3.216,top,-37)
 p('dz/gear/books/book_kniga.p3d',-3.15,3.099,top,171,pitch=-90)
 p('wall_board_02',-3.48,4.537,1.219,180)
 t.box('Trasera de corcho','oak',(-3.48,4.575,1.561),(.914,.008,.666),tier=2)
 p('paperbox_01_small_closed',-2.013,4.122,h,-7)
 p('bucket',-4.498,4.212,h)
 p('wheel_cart_dz',1.117,3.372,cota(t.k,1.117,3.372)-.004,71,tier=3)
 ap=p('dz/structures/industrial/misc/misc_pallet.p3d',3.546,3.374,cota(t.k,3.546,3.374)-.006,-6,tier=3)
 p('bag_dz',3.144,3.193,ap,0,tier=3)
 p('bag_dz',3.956,3.492,ap,0,tier=3)
 # Visera de lectura e indicadores laterales cortos. No invaden los 3,20 m entre bordes.
 for side in (-1,1):
  Y=side*1.726
  for s in (-1,1):
   vs=[(s*xx,y,h)for xx in (3.6,4.911)for y,h in ((Y-.019,-.082),(Y+.019,-.082),(Y+.019,DZETA-.002 if xx==3.6 else cota(t.k,xx*s,Y)+.008),(Y-.019,DZETA-.002 if xx==3.6 else cota(t.k,xx*s,Y)+.008))]
   t.mesh('Canto de rampa','iron',vs,CUBE if s==1 else[f[::-1]for f in CUBE],tier=3)
 for x in (-3.46,3.46):
  for s in (-1,1):
   y=1.996*s;z=cota(t.k,x,y)
   t.rod('Poste indicador','timber',(x,y,z-.087),(x,y,.718),.058,16,solid=True)
   t.rod('Banda blanca','enamel',(x,y,.515),(x,y,.644),.060,16,tier=2)
   t.rod('Tapa roja','red',(x,y,.644),(x,y,.738),.061,16,tier=3)
 t.datos.append(dict(realce=DZETA,centro=DZETA-cota(t.k,0,0),banda_ocupada_y=[1.60,1.724]))
