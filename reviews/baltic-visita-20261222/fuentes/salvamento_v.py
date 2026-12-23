from valvulas_v import *
from suelo_v import cota
def editar(d,cut,swap):
 p=d/'estacion.py'
 swap(p,("(-2.84,-1.35,1.12,2.65,'win'),(-.4,.94,0,2.45,'door')","(-3.26,-1.87,0,2.45,'door'),(-.89,.63,2.236,3.012,'win')"),
 ("4.0,4.73,3.45,.17","4.0,5.75,3.45,.17"))
 cut(p,' # Bench and radio on east side',' # Industrial pendant lights')
 # Las redes se tejen en una sola superficie, sin reiniciar el último nudo de cada tramo.
 cut(p,' # Fine filaments collapse',' for x in [.51,3.75,7.49]:')
 cut(p,'  for y in [.49,1.09]:',' # Una misma veta','  pass\n')
 swap(p,("box('Peldaño de escala','madera'","box('Peldaño de escala','duro'"),("beam('Zanca','madera'","beam('Zanca','duro'"))
def filtrar(n,q):
 return n not in {'Cruz de San Andrés','Persiana de material','Carril de persiana','Listón de reparación','Balaustre','Pasamanos','Retorno de baranda','Pasamanos de escala','Pie de pasamanos','Poste de descansillo','Guardacuerpo','Antepecho de giro','Suspensión de lámpara','Pantalla de esmalte','Globo de lámpara'}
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
def paso_bajo_torre(t):
 # La salida de tierra queda abierta de lado a lado. Dos tornapuntas llevan la carga al zuncho.
 def poste(x,y,z):
  a=(z-.45)/6.38*.1
  return A([x+(-6.08-x)*a,y+(-2.56-y)*a,z])
 for s in (-1,1):
  y=-2.59+s*1.46;p=poste(-7.55,y,2.38)
  q=A([-7.55,-2.59+s*.226,4.039])
  t.span('Tornapunta de la salida','old',p,q,.14,.164,solid=True,tier=3)
  for a in (.071,.935):
   v=p+(q-p)*a
   t.rod('Perno de tornapunta','iron',v-[.104,0,0],v+[.104,0,0],.024,8,tier=2)
  # Arriostramiento de la fachada sur. Desfasar los dos tirantes al cruzarse.
  x=-6.105+s*1.445;X=-6.105-s*1.445
  p=poste(x,-4.05,1.22);q=poste(X,-4.05,4.03)
  p[1]+=s*.071;q[1]+=s*.071
  t.span('Cruz del vigía','old',p,q,.138,.159,solid=True,tier=3)
 t.rod('Perno de cruce','aged',(-6.105,-4.18,2.625),(-6.105,-3.806,2.625),.03,8,tier=2)
def detalle(t):
 paso_bajo_torre(t)
 paso(t,'Depósito','x',-4.33,-4.18,-1.47,2.48,'fabrica',1,.14,abierto=0)
 paso(t,'Plaza','x',-3.57,.4,2.6,2.75,'vidrio',1)
 paso(t,'Servicio','x',4.49,-3.875,-2.125,2.48,'paint',-1)
 paso(t,'Puerta de escala','y',-4.52,-3.26,-1.87,2.45,'paint',1)
 paso(t,'Secadero','x',2.94,.8,2.4,2.48,'vidrio',-1)
 # La escalera toca el canto de la torre. Proteger solo los laterales y el borde exterior del descansillo.
 for x in (-6.195,-4.995):baranda(t,(x,-.66,0),(x,4.,3.45),pas='steel')
 for x in (-7.625,-6.425):baranda(t,(x,4.,3.45),(x,-.66,6.90),pas='steel')
 for x in (-7.66,-4.98):baranda(t,(x,4.,3.45),(x,5.69,3.45))
 baranda(t,(-7.66,5.69,3.45),(-4.98,5.69,3.45))
 for y,x in ((-4.52,-7.89),(-.69,-6.45)):baranda(t,(x,y,6.9),(-4.32,y,6.9))
 for x in (-7.89,-4.32):baranda(t,(x,-4.52,6.9),(x,-.69,6.9))
 # El descansillo ampliado se apoya fuera del zócalo sobre pies arriostrados.
 for x in (-7.58,-5.04):
  z=cota(t.k,x,5.51)
  tabla(t,'Dado de apoyo','stone',(x,5.51,z+.098),(.326,.326,.403),.024,solid=True)
  t.box('Pie de madera','old',(x,5.51,(z+.291+3.28)/2),(.179,.179,3.28-z-.291),solid=True)
  t.span('Riostra del vuelo','old',(x,5.51,2.582),(x,4.925,3.284),.098,.097,tier=3)
  t.box('Collar de pie','aged',(x,5.51,z+.328),(.19,.19,.076),tier=2)
 t.box('Viga de cabeza','old',(-6.31,5.625,3.156),(2.81,.131,.248),tier=3)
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
 p('vise',3.295,1.838,.8197,90,tier=2)
 p('bucket',5.87,1.58,0)
 for x in (-1.97,.38,5.08):
  p('fluor_lamp',x,-.44,3.16)
  for y in (-1.09,.21):t.rod('Suspensor de lámpara','iron',(x,y,3.25),(x,y,3.32),.011,8,tier=2)
 boyas(t)
 red(t)
def lazada(t,mat,perfil,pos,n):
 # Hermite por tramos. Evita tanto la curva a escuadra como que la cuerda se hunda bajo la mesa.
 from scipy.interpolate import PchipInterpolator
 q=A(perfil);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 h=PchipInterpolator(arc,q)
 pts=[pos(*qq) for qq in h(np.linspace(0.,arc[-1],n))]
 codo(t,'Cabo de red',mat,pts,.008,9,.004,1)
def boyas(t):
 # Dos flotadores verticales y uno tumbado. Orificio pasante, corcho y cabo con lazada.
 cord=material_local(t,'cordel',.38)
 for i,(x,y,mat,R,H)in enumerate([(3.927,2.185,'red',.102,.213),(4.315,2.312,'enamel',.079,.238),(4.70,2.093,'green',.092,.189)]):
  a=-.315
  horizontal=i==1
  eje=A([cos(a),sin(a),0]) if horizontal else A([0.,0.,1.])
  tang=A([-sin(a),cos(a),0]) if horizontal else A([1.,0.,0.])
  alto=np.cross(eje,tang)
  def pos(x1,y1,h):return A([x,y,.95+(R if horizontal else 0)])+eje*h+tang*x1+alto*y1
  perfil=[(.155,.028),(.196,0),(.46,0),(.60,.016),(.83,.113),(.95,.238),(1,.403),(1,.477),(.983,.488),(.984,.501),(1,.513),(.992,.596),(.931,.723),(.70,.877),(.43,.934),(.345,.99),(.311,1),(.192,1),(.151,.974),(.155,.028)]
  if i==2:perfil=[(r+.09*(r<.82 and r>.4),h)for r,h in perfil]
  for j,((r,h),(rr,hh))in enumerate(zip(perfil,perfil[1:])):
   col='coal'if j in(0,8,17,18)else('red'if i==1 else'enamel')if j in (5,6,10,14)else mat
   count=24
   vs=[];fs=[];uv={};sm={}
   for H1,R1 in ((h,r),(hh,rr)):
    for l in range(count):
     b=l*tau/count;vs.append(pos(R*R1*cos(b),R*R1*sin(b),H*H1))
   for l in range(count):
    m=(l+1)%count;fs.append([l,m,m+count,l+count])
    def normal(o):return unit((tang*cos(o*tau/count)+alto*sin(o*tau/count))*(hh-h)*H-eje*(rr-r)*R)
    sm[l]=[normal(v)for v in (l,m,m,l)]
    uv[l]=[(u*.45/count+.118*i,.32*v+.019*z+.14*i)for u,v,z in ((l,h,r),(l+1,h,r),(l+1,hh,rr),(l,hh,rr))]
   t.mesh('Corcho calado',col,vs,fs,tier=2,uv=uv,smooth=sm)
  if i!=1:
   recorrido=[(0,0,H-.035),(0,0,H+.024),(-.012,.003,H+.053),(.007,.005,H+.075),(.043,.008,H+.083),(.064,.002,H+.063),(.049,0,H+.036),(.004,0,H+.023)]
   lazada(t,cord,recorrido,pos,31)
   for z in (.012,.026):aro(t,'Ligada',cord,pos(0,0,H+z),eje,.011,.006,12,5,1)
  else:
   lazada(t,cord,[(0,0,.03),(0,0,-.041),(-.029,-.035,-.089),(-.061,-.0705,-.129),(-.115,-.0705,-.189),(-.149,-.0705,-.233)],pos,26)
