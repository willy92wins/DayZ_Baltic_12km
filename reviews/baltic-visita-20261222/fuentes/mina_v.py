from valvulas_v import *
def editar(d,cut,swap):
 p=d/'architecture.py'
 swap(p,('4,8.2,g if y==F else []','4,8.92,g if y==F else [(6.135,7.595,6.36,8.665)]'),('4,8.2,[],','4,8.92,[],'),('1.18,8.20,8.4','1.18,8.92,9.12'),
 ('6.16,-.12,7.55,.81,6.17,6.36','6.105,-.12,7.62,1.103,6.17,6.36'),
 ('6.19,y,7.53,y+.22','6.105,y,7.62,y+.22'),
 ('6.05,-5.23,9.37,-4.08','6.05,-5.254,9.396,-4.08'))
 cut(p,'# Lockers lined along west end','for x in (-6.25,0,4.2):')
 cut(p,'    for yy in (y-.115,y+.115):',"box('Instrucción de higiene'")
 cut(p,'for y in (-2.32,1.9):',"box('Murete de intimidad'")
def filtrar(n,q):
 return n not in 'Balaustre|Pasamanos|Hoja abierta|Travesaño puerta|Dintel|Balaustre alto|Pasamanos alto|Sombrerete chimenea|Patas del sombrerete|Jamba biselada|Gozne|Escudo de cerradura|Manilla|Zócalo de jamba|Péndulo|Pantalla esmaltada|Tulipa'.split('|')
def torre(t):
 paso(t,'Vestuario','x',-5.4,-5.25,-2.75,2.77,'green',-1)
 paso(t,'Servicio','x',5.4,4,6,2.77,'green',1)
 paso(t,'Mantenimiento','x',.96,6.135,7.595,2.305,'green',1,6.36,inversa=True)
 baranda(t,(8.035,.662,.165),(8.035,-4.055,3.3),pas='oak')
 baranda(t,(7.60,-4.055,3.47),(7.60,-.12,6.36),pas='oak')
 baranda(t,(7.60,-4.064,3.30),(8.035,-4.064,3.30),pas='oak')
 baranda(t,(7.60,-.12,6.36),(7.60,.832,6.36),pas='oak')
 # La pared de la torre comienza a 4 m. Prolongar el paño que protege el primer metro del segundo tramo.
 t.box('Faldón de descanso','brick',(5.97,-4.183,3.49),(.27,2.14,1.02),solid=True)
 # Cubierta con pasillo practicable, apoyos directos sobre vigas y peto continuo de vuelta.
 for x,X,y,Y in [(5.779,7.785,1.103,3.39),(.28,5.779,1.64,3.39)]:
  t.box('Pasarela de inspección','iron',((x+X)/2,(y+Y)/2,6.282),(X-x,Y-y,.156),solid=True,walk=True)
  for v in [y+.12,Y-.12]:t.box('Carrera de pasarela','rust',((x+X)/2,v,6.125),(X-x,.12,.17))
  for u in np.arange(x+.35,X-.16,.56):t.box('Fleje transversal','steel',(u,(y+Y)/2,6.361),(.016,Y-y,.003),tier=2)
 for x in (.47,2.98,5.49,7.54):
  for y in (1.81,3.22):
   z=5.-(y-1.02)/4.66+.115
   t.box('Zapata de caballete','iron',(x,y,z),(.315,.30,.123))
   t.span('Pilar de inspección','rust',(x,y,z),(x,y,6.214),.118,.115)
   t.span('Tirante de inspección','iron',(x,y,z+.21),(x,5.03-y,6.157),.047)
 for x,y,X,Y in ((.33,1.68,.33,3.34),(.33,3.34,7.731,3.34),(7.731,3.34,7.731,1.12),(.33,1.68,5.832,1.68),(5.832,1.68,5.832,1.122),(5.832,1.122,6.117,1.122),(7.61,1.122,7.731,1.122)):
  baranda(t,(x,y,6.36),(X,Y,6.36),h=1.061,pas='red')
  t.span('Rodapié de pasarela','rust',(x,y,6.451),(X,Y,6.451),.038,.16,tier=3)
 # Cable de tiro y cabrestante de ventilación al alcance del operario.
 t.box('Caja de poleas','green',(.74,1.556,7.046),(.61,.20,.423),solid=True)
 for z in (6.982,7.12):
  t.rod('Tensor del tragaluz','steel',(.74,1.5,z),(.74,.97,5.41),.012,8,tier=2)
 t.rod('Manivela','iron',(.74,1.64,7.022),(.74,1.845,7.022),.041,12,tier=2)
 volante(t,(.74,1.884,7.022),(0,1,0),.165,'red',4)
 t.datos.append(dict(altura_sobre_descanso=8.92-6.36,luz_salida=8.665-6.36,ancho_salida=7.595-6.135))
def duchas(t):
 t.rod('Distribuidor','iron',(-9.306,-2.17,.54),(-9.306,1.812,.54),.038,16,tier=3)
 for y in (-2.157,1.81):t.rod('Alimentación','iron',(-9.306,y,.54),(-9.448,y,.54),.052,12,tier=2)
 for i,y in enumerate((-1.35,-.10,1.15)):
  x=-9.305
  for z,Z in ((.54,1.111),(1.209,2.139)):
   t.rod('Montante de ducha','steel',(x,y,z),(x,y,Z),.022,16,tier=3)
  for z in (.753,1.883):
   t.rod('Tornillo mural','iron',(-9.426,y,z),(x,y,z),.014,10,tier=2)
   t.rod('Abrazadera de ducha','iron',(x,y,z-.014),(x,y,z+.014),.031,14,tier=2)
  t.rod('Mezclador','iron',(x,y-.144,1.16),(x,y+.144,1.16),.055,16,tier=2)
  for s in (-1,1):
   yy=y+.109*s
   t.rod('Vástago de ducha','steel',(x,yy,1.16),(x+.114,yy,1.16),.022,14,tier=2)
   volante(t,(x+.137,yy,1.16),(1,0,0),.060,'red'if s>0 else'green')
  p=[(x+.173*(1-cos(a)),y,2.139+.173*sin(a))for a in np.linspace(0,pi/2,7)]
  p.extend([(x+.323+.121*sin(a),y,2.191+.121*cos(a))for a in np.linspace(0,pi/2,7)])
  codo(t,'Brazo curvo','steel',p,.022,12)
  X=x+.444
  torno(t,'Campana de ducha','steel',X,y,2.191,[(.107,-.113),(.113,-.103),(.103,-.081),(.046,-.06),(.031,-.032),(.027,.005)],22,cerrar=True)
  t.rod('Criba','iron',(X,y,2.071),(X,y,2.08),.096,22,tier=2)
  for r,N in [(.041,6),(.078,11)]:
   for j in range(N):
    u=X+r*cos(j*tau/N);v=y+r*sin(j*tau/N)
    t.rod('Boquilla','black',(u,v,2.066),(u,v,2.072),.007,6,tier=1)
  tabla(t,'Sumidero','black',(-8.863,y,.005),(.252,.566,.01),.003,tier=2)
  for k in range(10):t.box('Rejilla','iron',(-8.863,y-.243+.054*k,.011),(.236,.027,.005),tier=1)
def deposito(t,x,z):
 # Dos fondos embutidos enlazados a la virola sin tapas interiores ni solapes.
 estaciones=[(2.385,.357),(2.391,.427),(2.413,.519),(2.447,.616),(2.483,.697),(2.517,.752),(2.557,.796),(2.597,.814),(2.648,.817),(4.699,.817),(4.745,.814),(4.794,.796),(4.827,.746),(4.870,.670),(4.913,.558),(4.943,.439),(4.966,.264),(4.972,.080)]
 M=38;pts=[];vt=[];fs=[];uv={};sm={}
 for i,(y,r)in enumerate(estaciones):
  dy,dr=np.subtract(estaciones[min(i+1,len(estaciones)-1)],estaciones[max(i-1,0)])
  for j in range(M):
   a=tau*j/M
   pts.append((x+cos(a)*r,y,z+sin(a)*r))
   vt.append(unit(A([cos(a)*dy,-dr,sin(a)*dy])))
 for i in range(len(estaciones)-1):
  for j in range(M):
   l=M*i+j;n=M*i+(j+1)%M
   f=[l,l+M,n+M,n]
   sm[len(fs)]=[vt[q]for q in f]
   uv[len(fs)]=[(3.*u/M,.555*(estaciones[v][0]-2.)+.07)for u,v in ((j,i),(j,i+1),(j+1,i+1),(j+1,i))]
   fs.append(f)
 fs.append(list(range(M)));fs.append(list(reversed(range(len(pts)-M,len(pts)))))
 t.mesh('Calderín con fondos embutidos','aged',pts,fs,smooth=sm,uv=uv,tier=4)
 for j,y in enumerate((2.686,3.257,4.087,4.623)):
  # Sección de la cincha de fijación y su lengüeta remachada.
  pts=[];fs=[];uv={};sm={}
  ring=[(.811,-.038),(.829,-.038),(.837,-.03),(.837,.03),(.829,.038),(.811,.038)]
  for r,d in ring:
   for l in range(M):
    a=l*tau/M;pts.append((x+cos(a)*r,y+d,z+sin(a)*r))
  for i in range(len(ring)-1):
   for l in range(M):
    n=i*M+l;p=i*M+(l+1)%M
    fs.append([n,n+M,p+M,p])
  t.mesh('Cincha de apriete','rust',pts,fs,tier=3)
  for l in range(19):
   a=(l+.32)*tau/19;u=A([cos(a),0,sin(a)]);o=A([x,y,z])
   t.rod('Remache de cincha','aged',o+u*.823,o+u*.853,.018,7,.011,tier=2)
 # Válvula de purga y tubo con dos codos por la bancada interior.
 u=x-.67
 codo(t,'Tubo de purga','rust',[(x-.53,2.574,z-.357),(u,2.349,z-.357),(u-.056,2.301,z-.368),(u-.131,2.287,z-.438),(u-.16,2.287,z-.522),(u-.16,2.287,.256)],.024,14,.004)
 t.rod('Llave de purga','aged',(u-.16,2.294,.577),(u-.16,2.21,.577),.052,12,tier=2)
 volante(t,(u-.16,2.18,.577),(0,-1,0),.087,'red')
 tabla(t,'Chapa de serie','coal',(x-.527,2.398,z+.187),(.205,.033,.116),.01,tier=2)
 for k in (-.081,.081):
  t.rod('Tornillo de placa','steel',(x-.527+k,2.371,z+.187),(x-.527+k,2.508,z+.187),.007,7,tier=1)
 for i in range(3):
  t.box('Cuño de fabricación','aged',(x-.534,2.379,z+.154+.028*i),(.097+.013*i,.007,.006),tier=1)
def caldera(t):
 x,z=7.878,1.219
 def cir(n,mat,y,Y,R,r=None,M=28,**kw):t.rod(n,mat,(x,y,z),(x,Y,z),R,M,r,**kw)
 for y in (2.792,4.522):
  tabla(t,'Pedestal','brick',(x,y,.176),(1.54,.42,.352),.033,solid=True)
  tabla(t,'Bancada de caldera','coal',(x,y,.377),(.702,.347,.052),.012,tier=3)
  for s in (-1,1):
   t.span('Cuña de la cuna','iron',(x+.669*s,y,.355),(x+.534*s,y,.579),.14,.28,tier=3)
 deposito(t,x,z)
 cir('Cuerpo físico','iron',2.45,4.89,.824,M=12,solid=True,visible=False)
 cir('Brida de registro','coal',2.284,2.395,.446,tier=3)
 cir('Tapa','iron',2.254,2.296,.337,tier=3)
 aro(t,'Junta remachada','steel',(x,2.257,z),(0,1,0),.296,.014,24)
 for j in range(14):
  a=tau*j/14;X=x+.394*cos(a);Z=z+.394*sin(a)
  t.rod('Espárrago','steel',(X,2.26,Z),(X,2.29,Z),.021,6,tier=2)
 t.rod('Cubo de volante','iron',(x,2.182,z),(x,2.305,z),.052,16,tier=2)
 volante(t,(x,2.138,z),(0,-1,0),.202,'green',5)
 for s in (-1,1):
  for h in (.194,-.194):
   X=x+.33*s
   t.rod('Perno de registro','coal',(X,2.217,z+h-.046),(X,2.217,z+h+.046),.022,10,tier=2)
   t.rod('Traba de registro','aged',(X,2.207,z+h),(X,2.307,z+h),.033,10,tier=2)
 t.rod('Columna de presión','steel',(x,2.852,1.94),(x,2.852,2.313),.031,14,tier=2)
 manometro(t,(x,2.779,2.294),(0,-1,0),.162)
 t.rod('Chimenea','rust',(x+.291,4.232,1.952),(x+.291,4.232,6.042),.178,24,tier=4)
 for h in (2.03,3.42,4.548,5.926):
  t.rod('Aro de la chimenea','iron',(x+.291,4.232,h),(x+.291,4.232,h+.086),.198,24,tier=3)
 for dx in (-.122,.122):t.rod('Pata del sombrerete','iron',(x+.291+dx,4.232,6.012),(x+.291+dx,4.232,6.238),.018,10,tier=2)
 torno(t,'Sombrerete','steel',x+.291,4.232,6.204,[(.284,0),(.302,.034),(.082,.154)],26,cerrar=True,tier=4)
 t.datos.append(dict(desde_pie_escalera_a_volante=2.138-.023-.72,desde_pie_escalera_a_cuerpo=2.45-.72))
def detalle(t):
 torre(t);duchas(t);caldera(t)
 for count,xi,y,yaw in ((7,-8.95,4.499,0),(12,-1.87,-4.741,180)):
  for i in range(count):
   op=i in (2,6,9)
   n='locker_'+('open_'if op else'closed_')+('blue_'if i//4%2==0 else'')+'v'+str(1 if op else (i+1)%3+1)
   t.prop(n,xi+.418*i,y+((-1 if yaw==0 else 1)*.138 if op else 0),0,yaw)
 for x,y,a in ((-7.497,2.81,0),(-6.75,-1.54,90),(-.736,-3.04,180),(2.435,-3.036,180)):t.prop('long_bench',x,y,0,a)
 for x in (-5.86,.10,3.21):
  t.prop('fluor_lamp',x,0,3.792)
  for y in (-.61,.61):t.rod('Anclaje de tubo','iron',(x,y,3.883),(x,y,3.95),.016,8,tier=2)
