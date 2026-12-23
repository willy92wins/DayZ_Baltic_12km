from oficio_v import *
def editar(d,cut,swap):
 p=d/'estacion.py'
 cut(p,' # Bench and radio on east side',' # Industrial pendant lights')
 # Las redes se tejen en una sola superficie, sin reiniciar el último nudo de cada tramo.
 cut(p,' # Fine filaments collapse',' for x in [.51,3.75,7.49]:')
 cut(p,'  for y in [.49,1.09]:',' # Una misma veta','  pass\n')
 swap(p,("box('Peldaño de escala','madera'","box('Peldaño de escala','duro'"),("beam('Zanca','madera'","beam('Zanca','duro'"))
def filtrar(n,q):
 return n not in {'Persiana de material','Carril de persiana','Listón de reparación','Balaustre','Pasamanos','Retorno de baranda','Pasamanos de escala','Pie de pasamanos','Poste de descansillo','Guardacuerpo','Antepecho de giro','Suspensión de lámpara','Pantalla de esmalte','Globo de lámpara'}
def red(t):
 # Una cuerda continua con cuatro puntos de suspensión. Costados y bolsillo lastrados.
 cord=material_local(t,'cordel',.47)
 def knot(j,i):
  u=j/42;v=i/10;ph=pi*(j%14)/14
  wav=sin(ph);x=2.67+4.74*u
  y=4.37+.095*wav+v*(.132+.158*sin(7*pi*u+.3)*sin(13.2*u+.1))+.088*sin(17*pi*u+1.5*v)*v
  z=2.81-wav*(.145+.039*cos(tau*u))-v*(.888+.236*cos(2*tau*u+.1)+.112*sin(3*tau*u))
  return A([x+.065*sin(v*pi*1.53+u*5)*v,y,z])
 for j in range(42):
  for i,r in [(0,.014),(10,.012)]:t.rod('Relinga continua',cord,knot(j,i),knot(j+1,i),r,6,tier=2)
  if j%14==0:
   a=knot(j,0);t.rod('Atadura',cord,a-[0,.01,.085],a+[0,.02,.025],.023,8,tier=2)
 for i in range(10):
  for j in (0,42):t.rod('Orillo lateral',cord,knot(j,i),knot(j,i+1),.012,6,tier=2)
  for j in range(i%2,43,2):
   for u in (-1,1):
    if 0<=j+u<=42:
     a=knot(j,i);b=knot(j+u,i+1);w=unit(np.cross(b-a,[0,1,0]))*.0065
     h=unit(b-a)*.004
     t.mesh('Hilo de red',cord,[a-w-h,a+w-h,b+w+h,b-w+h],[[0,1,2,3]],twosided=True,tier=2)
 for j in range(2,43,5):
  a=knot(j,10);t.rod('Plomo de red','iron',a-[0,0,.033],a+[0,0,.019],.019,8,tier=1)
def detalle(t):
 paso(t,'Depósito','x',-4.33,-4.18,-1.47,2.48,'fabrica',1,.14,abierto=0)
 paso(t,'Plaza','x',-3.57,.4,2.6,2.75,'vidrio',1)
 paso(t,'Servicio','x',4.49,-3.875,-2.125,2.48,'paint',-1)
 paso(t,'Puerta de escala','y',-4.52,-.4,.94,2.45,'paint',-1)
 paso(t,'Secadero','x',2.94,.8,2.4,2.48,'vidrio',-1)
 # La escalera toca el canto de la torre. Proteger solo los laterales y el borde exterior del descansillo.
 for x in (-6.195,-4.995):baranda(t,(x,-.66,0),(x,4.,3.45),pas='steel')
 for x in (-7.625,-6.425):baranda(t,(x,4.,3.45),(x,-.66,6.90),pas='steel')
 for x in (-7.66,-4.98):baranda(t,(x,4.,3.45),(x,4.69,3.45))
 baranda(t,(-7.66,4.69,3.45),(-4.98,4.69,3.45))
 for y,x in ((-4.52,-7.89),(-.69,-6.45)):baranda(t,(x,y,6.9),(-4.32,y,6.9))
 for x in (-7.89,-4.32):baranda(t,(x,-4.52,6.9),(x,-.69,6.9))
 # Puesto de radio y de mantenimiento con piezas de DayZ a escala real.
 p=t.prop
 p('radar_electronics',6.98,-.18,0,90)
 p('desk_office',6.94,-2.55,0,-90)
 p('radio_b',6.94,-2.40,.835,90)
 p('office_chair',6.06,-2.87,0,-88)
 p('tools_racking_dz',4.07,-3.84,0,180)
 p('locker_closed_blue_v1',5.65,2.48,0)
 p('locker_closed_v2',6.08,2.48,0)
 p('locker_open_blue_v3',6.62,2.34,0)
 p('workbench_dz',4.02,2.22,0)
 p('vise',3.19,1.928,.95,3,tier=2)
 p('bucket',5.87,1.58,0)
 for x in (-1.97,.38,5.08):
  p('fluor_lamp',x,-.44,3.16)
  for y in (-1.09,.21):t.rod('Suspensor de lámpara','iron',(x,y,3.25),(x,y,3.32),.011,8,tier=2)
 # Los corchos del taller son identificativos de la estación, apoyados en la mesa a 95 cm.
 rop=material_local(t,'cordel',.37)
 for j,(x,y) in enumerate([(4.10,2.074),(4.385,2.334),(4.73,2.044)]):
  mat=['red','yellow','redwood'][j]
  torno(t,'Corcho torneado',mat,x,y,.95,[(.052,0),(.079,.012),(.096,.048),(.104,.091),(.101,.129),(.087,.179),(.065,.204),(.032,.221)],20,cerrar=True)
  torno(t,'Banda pintada','enamel',x,y,.95,[(.104,.082),(.106,.092),(.104,.123)],20)
  t.rod('Cordón de boyarín',rop,(x,y,1.16),(x+.012,y+.004,1.22),.012,10,tier=2)
 red(t)
