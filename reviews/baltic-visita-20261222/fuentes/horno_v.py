from valvulas_v import *
import random
rng=random.Random(30131)
crudos=[];dovelas=[]
# Ventanas de muestreo interiores al bizcocho. Se deja margen a los mipmaps para que no cruce la junta de mortero.
COCIDOS=[(327,312,355,321),(237,177,265,186),(357,24,385,33),(405,294,433,303),(219,123,247,132),(315,390,343,399),(303,102,331,111),(75,255,103,264),(261,84,289,93),(393,66,421,75),(57,354,85,363),(219,45,247,54)]
OSCUROS=[(249,129,282,143),(345,87,378,101),(231,6,264,20),(33,6,66,20),(225,168,258,182),(321,201,354,215),(75,84,108,98),(189,171,222,185),(339,3,372,17)]
def editar(d,cut,swap):
 p=d/'architecture.py'
 cut(p,'    # A sliding door is parked','for x in (-8.55,8.55):')
 cut(p,'# Ejes pasantes, llantas huecas','# Pallet and individual pieces')
 cut(p,'for x in (-5.08,-4.52):','for dx in range(3):')
 swap(p,("sleeve('Remate ennegrecido','soot'","sleeve('Remate ennegrecido','iron'"),("item('Anillo cerámico de remate','firebrick'","item('Anillo cerámico de remate','worn'"),
 ("prism('Fábrica de enjuta','brick'","prism('Fábrica de enjuta','worn'"),("box('Machón de hogar','brick'","box('Machón de hogar','worn'"),("box('Lateral de hornada','brick'","box('Lateral de hornada','worn'"))
def ajustar(m):
 fuera='Canalón de zinc|Bajante|Codo|Fondo de boca|Dovela refractaria|Depósito de humos|Hoja de registro|Bisagra|Pasador|Umbral quemado|Remache martillado|Ladrillo crudo|Segunda tongada'.split('|')
 for p in m.parts:
  n=p['n']
  if n=='Dovela refractaria':dovelas.append(A(p['v']))
  if n in ('Ladrillo crudo','Segunda tongada'):crudos.append((n,A(p['v'])))
 m.parts[:]=[p for p in m.parts if p['n']not in fuera]
 assert len(dovelas)==26 and len(crudos)>170
def porton(t,desc,x,y,w):
 s=1 if y>0 else -1;Y=y+s*.255
 h=2.879;d=w+.168;b='doors'+str(len(t.doors)+1)
 def caja(n,k,xx,f,z,W,D,H,**kw):
  t.box(n,k,(xx,Y+s*f,z),(W,D,H),bone=b,**kw)
 caja('Portón físico','timber',x,0,h/2+.011,w+.08,.086,h-.058,visible=False,solid=True)
 # Cuarterones de madera suspendidos por dos roldanas, guía superior y tope sobre la pared.
 caja('Tablero del portón','old',x,0,h/2+.011,w+.08,.077,h-.058)
 for face in (-1,1):
  for z in (.22,2.664):caja('Traviesa','oak',x,.057*face,z,w+.096,.051,.157,tier=3)
  for X in (x-w/2+.03,x+w/2-.03):caja('Pie de hoja','timber',X,.059*face,h/2,.132,.045,2.30,tier=3)
  t.span('Riostra','plank',(x-w*.44,Y+s*face*.063,.313),(x+w*.44,Y+s*face*.063,2.578),.039,.111,bone=b,tier=3)
  X=x-w/2+.214
  for z in (.887,1.321):caja('Base de tirador','iron',X,.060*face,z,.069,.061,.092,tier=2)
  t.rod('Tirador de portón','iron',(X,Y+s*face*.089,.869),(X,Y+s*face*.089,1.348),.016,10,bone=b,tier=2)
 for X in (x-w*.37,x+w*.37):
  caja('Estribo de carro','iron',X,.067,2.792,.106,.028,.433,tier=3)
  t.rod('Roldana','iron',(X,Y-.059,3.012),(X,Y+.059,3.012),.089,16,bone=b,tier=3)
  t.rod('Eje de carro','steel',(X,Y-.090,3.012),(X,Y+.090,3.012),.028,10,bone=b,tier=2)
 t.box('Carril','iron',(x+d*.5,Y,2.902),(w+d+.29,.096,.043))
 for X in np.linspace(x-w*.5,x+w*.5+d,5):
  t.box('Ménsula de raíl','iron',(X,Y-s*.135,2.875),(.06,.232,.053),tier=3)
 for X in (x-w*.5-.092,x+w*.5+d+.092):t.box('Tope de hoja','black',(X,Y,2.799),(.055,.108,.216),tier=3)
 origen=A([x,Y,2.902]);t.memory(b+'_axis',[origen,origen+[d,0,0]])
 t.memory(b+'_action',[(x,Y,1.12)]);t.memory(b,[(x-w/2+.214,Y,1.117)])
 t.doors.append(dict(bone=b,paso=desc,fijo=y,axis='x',lo=x-w/2,hi=x+w/2,altura=h,base=0,ancho=w+.08,alto=h-.058,eje=origen,angulo=0,desliza=d,manilla=[x-w/2+.214,Y,1.117],mitad=[x,Y,h/2+.011],abierta=1,material='Wood'))
def canales(t):
 for s,x,u in ((-1,8.48,-2.44),(1,-8.45,-8.8)):
  y=s*5.29
  # Media caña continua con rodón superior. La caída termina en la boca de la bajante.
  def alt(X):return 3.502+.004*abs(x-X)
  p=[(X,y+.096*cos(a),alt(X)+.096*sin(a))for X in [u,8.8]for a in np.linspace(pi,tau,13)]
  t.mesh('Media caña','steel',p,[[j,j+1,j+14,j+13]for j in range(12)],twosided=True,tier=3)
  for D in (-.096,.096):t.rod('Borde engatillado','steel',(u,y+D,alt(u)),(8.8,y+D,alt(8.8)),.009,8,tier=3)
  t.span('Canalón físico','steel',(u,y,alt(u)-.045),(8.8,y,alt(8.8)-.045),.187,.085,solid=True,visible=False)
  camino=[(x,y,3.474),(x,y,.489)]+[(x,y+s*.223*(1-cos(a)),.489-.223*sin(a))for a in np.linspace(.175,1.354,9)]+[(x,y+s*.378,.22)]
  codo(t,'Bajante al exterior','steel',camino,.068,20)
  for l,r in [(0,1),(1,5),(5,9),(9,11)]:t.rod('Bajante física','steel',camino[l],camino[r],.070,10,solid=True,visible=False)
  for z in (.71,1.86,3.18):
   t.rod('Abrazadera de bajante','iron',(x,y,z),(x,y,z+.045),.082,14,tier=3)
   t.rod('Soporte de bajante','iron',(x,y,z+.021),(x,y-s*.377,z+.021),.012,8,tier=2)
  torno(t,'Embudo de bajante','iron',x,y,3.244,[(.076,0),(.077,.067),(.123,.186),(.123,.214)],18,tier=3)
def bocas(t):
 for x in (-7.15,-4.34):
  arco(t,'Garganta de horno','black',(x,-4.241,.92),(0,-1,0),.752,.504,-.80,.077,tier=3)
  registro(t,x,-4.255,.093,(0,-1,0),.911)
  t.box('Registro físico','iron',(x,-4.298,.731),(1.38,.223,1.132),visible=False,solid=True)
  tabla(t,'Umbral de clinker','brick',(x,-4.472,.104),(1.487,.776,.117),.021,tier=3)
  for i in range(-4,5):t.box('Radiales de solera','iron',(x+i*.151,-4.68,.17),(.028,.35,.017),tier=2)
 for j,v in enumerate(dovelas):
  # Una sola dovela de chamota por cara. Evitar la textura de una pared entera sobre cada piedra.
  u=v.copy()
  estrecho=u[:4].copy();centro=estrecho.mean(0)
  frente=centro+(estrecho-centro)*.92
  frente[:,1]-=rng.uniform(.016,.039)+(.029 if j%13==6 else .0)
  u[:4,1]-=.007
  coords=np.vstack((u,frente))
  fs=[list(f[::-1])for f in CUBE][1:]+[[i,(i+1)%4,(i+1)%4+8,i+8]for i in range(4)]
  t.mesh('Canto de dovela','stone',coords,fs,tier=3,shift=(j*.1763,j*.11536))
  u0,v0,u1,v1=[q/480. for q in OSCUROS[(j*7+1)%len(OSCUROS)]]
  t.mesh('Chamota refractaria','clinker',frente,[[0,1,2,3]],uv={0:[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]},tier=3)
  # Lesiones de mortero solo en la cara del arco. No se repiten en la clave.
  if j%13!=6:
   t.span('Tendel de la bóveda','stone',u[0],u[1],.008,.012,tier=2)
 for x in (-8.329,-5.755,-3.17):
  t.box('Tirante de horno','rust',(x,-4.812,1.21),(.086,.048,2.437),tier=3)
  for z in (.211,.816,1.497,2.09):
   t.rod('Anclaje de horno','iron',(x,-4.865,z),(x,-4.73,z),.039,6,tier=2)
def ladrillo(t,x,y,z,ancho=.245,fondo=.119,h=.086,angulo=None,quemado=False,tier=1,marca=False):
 a=angulo if angulo!=None else rng.uniform(-2.8,2.8)
 w=ancho/2;D=fondo/2
 # El mapa de fábrica original aporta la veta de una ÚNICA pieza, sin repetir el mortero sobre cada cara.
 if quemado:
  mat='clinker';u0,v0,u1,v1=[q/480. for q in rng.choice(OSCUROS)]
 else:
  mat='terracota';u0,v0,u1,v1=[q/480. for q in rng.choice(COCIDOS)]
 d,e,g,j=[rng.uniform(.003,.014)for _ in range(4)]
 if rng.random()<.16:d=min(.025,d*2.6)
 loop=[(-w+d,-D),(w-e,-D),(w,-D+e),(w,D-g),(w-g,D),(-w+j,D),(-w,D-j),(-w,-D+d)]
 v=[(u,v,z)for u,v in loop]+[(u,v,z+h-rng.uniform(.003,.010))for u,v in loop]+[(u*w*.89,v*D*.791,z+h)for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
 fs=[list(range(16,20))]
 for i in range(8):
  k=(i+1)%8;fs.append([i,k,k+8,i+8])
  fs.append([i+8,k+8,16+((i+2)//2)%4]+([]if i%2 else [16+i//2]))
 # Marca de la prensa en la cara superior. Fondo y cuatro paredes en lugar de una mancha en el plano.
 if marca:
  for a1,b1,e1 in [(.688,.545,0),(.634,.446,.013)]:
   v.extend([(a1*w*dx,b1*D*dy,z+h-e1)for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))])
  fs[0]=[24,25,26,27]
  for j0 in (16,20):
   for j1 in range(4):
    a0=j0+j1;b0=j0+(j1+1)%4;fs.append([a0,b0,b0+4,a0+4])
 coords=A(v);uv={}
 for l,f in enumerate(fs):
  p=coords[f]
  if l%2 and l<17:
   U=(p[:,0]+w)/ancho if np.ptp(p[:,0])>=np.ptp(p[:,1]) else(p[:,1]+D)/fondo
   V=1-(p[:,2]-z)/h
  else:U=(p[:,0]+w)/ancho;V=(p[:,1]+D)/fondo
  uv[l]=np.column_stack((u0+(u1-u0)*U,v0+(v1-v0)*V))
 t.mesh('Ladrillo de canto roto',mat,engine(engine(coords)@rot(a))+[x,y,0],fs,tier=tier,uv=uv)
def secadero(t):
 for n,v in crudos:
  x,y,z=v.mean(0);Z=v[:,2].min()
  if n=='Segunda tongada':Z-=.010
  # El montante atraviesa las bandejas en X central. Ajuste de la pieza a su calle.
  if n=='Ladrillo crudo':Z-=.001
  X=6.68 if x>0 else -6.73
  if abs(x-X)<.175 and min(abs(y-Y)for Y in (-3.63,.67,3.35,2.53))>.29:continue
  ladrillo(t,x,y,Z,.234,.122,.085,quemado=(n!='Ladrillo crudo'),marca=(n=='Segunda tongada' and x>4. and z<1.6 and y<-.4))
 # Recuperación. El palé original quedaba íntegramente dentro de la masa del horno.
 x,y=-4.53,.32
 for d in (-.43,.43):t.box('Patín de madera','old',(x+d,y,.052),(.115,.781,.104),tier=2)
 for j in range(5):t.box('Tabla de palé','plank',(x,y-.316+.158*j,.128),(1.095,.138,.048),tier=2)
 for i in range(4):
  for j in range(4):
   for k in range(1+(i==2)+(i+j<3)):ladrillo(t,x-.395+i*.26,y-.237+j*.158,.152+.081*k,.241,.124,.081,quemado=True)
 t.box('Carga de palé','brick',(x,y,.17),(1.067,.744,.34),solid=True,visible=False)
def vagoneta(t):
 x,y=1.70,2.53
 for X in (x-.653,x+.653):
  t.rod('Eje pasante','iron',(X,y-.58,.226),(X,y+.58,.226),.041,12,tier=3)
  for s in (-1,1):
   Y=y+s*.491
   aro(t,'Llanta de acero','iron',(X,Y,.226),(0,1,0),.202,.024,32,8,tier=3)
   t.rod('Cubo de rueda','rust',(X,Y-.059,.226),(X,Y+.059,.226),.066,14,tier=3)
   t.rod('Tuerca de rueda','steel',(X,Y+s*.062,.226),(X,Y+s*.098,.226),.035,6,tier=2)
   for i in range(8):
    a=tau*i/8;t.rod('Radio de rueda','rust',(X,Y,.226),(X+.191*cos(a),Y,.226+.191*sin(a)),.013,7,.009,tier=2)
   aro(t,'Arandela de buje','aged',(X,Y+s*.059,.226),(0,1,0),.046,.008,18,6,2)
   t.rod('Pasador de rueda','coal',(X,Y+s*.088,.201),(X,Y+s*.088,.264),.004,7,tier=1)
   tabla(t,'Chumacera','iron',(X,y+s*.298,.27),(.144,.144,.163),.013,tier=2)
 for j in range(6):t.box('Tablas de carro','timber',(x,y-.3425+j*.137,.383),(1.876,.13,.099),tier=3)
 for s in (-1,1):
  Y=y+s*.397
  t.box('Larguero','rust',(x,Y,.347),(1.954,.054,.107),tier=3)
  for X in (x-.88,x+.88):
   tabla(t,'Esquinero','iron',(X,Y,.494),(.105,.060,.353),.009,tier=2)
   t.rod('Perno','steel',(X,Y,.571),(X,Y+s*.056,.571),.024,6,tier=2)
  t.rod('Asa de tiro','iron',(x+.88,Y,.384),(x+1.452,Y,.972),.029,14,tier=3)
  t.rod('Tope del mango','iron',(x+1.452,Y-.063,.972),(x+1.452,Y+.063,.972),.052,12,tier=2)
 t.rod('Empuñadura','oak',(x+1.452,y-.378,.972),(x+1.452,y+.378,.972),.044,16,tier=3)
 for s in (-1,1):
  for a0 in (.139,.15,.168,.184,.198,.219,.235,.25,.262,.275):
   aro(t,'Trenzado de tiro','timber',(x+1.452,y+s*a0,.972),(0,1,0),.045,.007,14,5,1)
  t.rod('Lazo de retención','iron',(x+.88,y+s*.418,.372),(x+.88,y+s*.446,.372),.034,12,tier=1)
 for a in (-1,1):
  for j in range(6):
   t.rod('Clavo de tabla','iron',(x+a*.847,y-.3425+j*.137,.4324),(x+a*.847,y-.3425+j*.137,.435),.008,8,tier=1)
 t.box('Carro físico','timber',(x,y,.336),(1.939,1.027,.641),solid=True,visible=False)
 t.span('Timón físico','iron',(x+.88,y,.384),(x+1.452,y,.972),.838,.074,solid=True,visible=False)
 for k in range(3):
  for i in range(6-k):
   for j in range(4):
    ladrillo(t,x-.721+i*.268+.128*k,y-.262+j*.172,.4325+k*.084,.245,.128,.084,quemado=(i+j+2*k)%4==0,tier=2,marca=(k==2 or i in(0,5-k)))
def detalle(t):
 MAT.update(clinker=('bricks/cihla_dark',.98),terracota=('bricks/bricks_red_horizontal',1.939))
 porton(t,'Carga',2.4,-4.9,2.45);porton(t,'Secadero',-3.,4.9,2.30)
 bocas(t);canales(t);secadero(t);vagoneta(t)
