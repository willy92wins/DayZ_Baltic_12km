"""Geometría en metros, ejes Blender. Una pieza agrupa sus caras visibles y su colisión."""
from math import sin,cos,pi
import numpy as np
from materia import roles
unit=lambda v:v/np.linalg.norm(v)
def build(level=1):
 pieces=[];road=[]
 def mesh(n,k,v,f,phys=False,detail=4,uv=None):
  if level>detail or level>=2 and n in {'Oreja de asa','Tornillo cartel','Escala de pesaje','Fiel de báscula','Rejilla de desagüe'}:return
  v=np.asarray(v,float); f=list(map(tuple,f))
  pieces.append((n,k,v,f,phys,uv))
 def prism(n,k,q,d,phys=False,detail=4):
  q=np.asarray(q,float);d=np.array(d,float);l=len(q)
  if np.dot(np.cross(q[1]-q[0],q[2]-q[0]),d)<0:q=q[::-1]
  f=[list(reversed(range(l))),list(range(l,2*l))]+[[i,(i+1)%l,(i+1)%l+l,i+l] for i in range(l)]
  mesh(n,k,np.vstack((q,q+d)),f,phys,detail)
 def box(n,k,x,X,y,Y,z,Z,phys=False,detail=4):
  assert X>x and Y>y and Z>z,(n,x,X,y,Y,z,Z)
  prism(n,k,[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z)],(0,0,Z-z),phys,detail)
 def beam(n,k,a,b,w,h=None,phys=False,detail=4,sides=4):
  a,b=np.array(a),np.array(b);d=b-a;t=unit(d);e=unit(np.cross(t,[0,0,1] if abs(t[2])<.9 else [0,1,0]));v=np.cross(t,e);h=h or w
  if sides==4:q=[a+e*w*i/2+v*h*j/2 for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  else:q=[a+w/2*cos(i*2*pi/sides)*e+h/2*sin(i*2*pi/sides)*v for i in range(sides)]
  # Caps of round members need triangles in MLOD.
  prism(n,k,q,d,phys,detail)
 def slab(n,q,k='madera',deep=.65,phys=True):
  q=np.array(q,float)
  if np.cross(q[1]-q[0],q[2]-q[0])[2]<0:q=q[::-1]
  for ix in ([[0,1,2],[0,2,3]] if len(q)==4 else [list(range(3))]):
   a=q[ix];prism(n,k,a,[0,0,-deep],phys);road.append(a)
 def flat(n,x,X,y,Y,z=0.,depth=.74,k='madera'):
  slab(n,[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z)],k,depth)
 # Entire subfloor partitions exactly around both sloping approaches.
 import json
 from pathlib import Path
 perfiles=json.loads((Path(__file__).parent/'perfil_umbrales.json').read_text())
 for nombre,cotas in perfiles.items():
  g=np.asarray(cotas).reshape(-1,8,3)[:,:,[0,2,1]]
  for j in range(7):
   for lane in range(len(g)-1):
    a,b,c,d=g[lane,j],g[lane+1,j],g[lane+1,j+1],g[lane,j+1]
    slab('Tablero del umbral '+nombre,[a,b,c],k='gres',deep=.30)
    slab('Tablero del umbral '+nombre,[a,c,d],k='gres',deep=.30)
 def wall(n,axis,o,a,b,h,holes):
  # Segment walls at doors and daylight apertures; trim is outside the opening.
  def part(name,k,l,r,z,Z,depth=.17,offset=0,col=True,detail=4):
   if axis=='x':box(name,k,l,r,o-depth/2+offset,o+depth/2+offset,z,Z,col,detail)
   else:box(name,k,o-depth/2+offset,o+depth/2+offset,l,r,z,Z,col,detail)
  cursor=a
  for l,r,z,Z,mode in holes+[(b,b,0,h,'end')]:
   if l>cursor:part(n,'cal',cursor,l,.55,h);part(n,'azul',cursor,l,0,.55)
   if mode=='end':break
   if z>0:part(n,'cal',l,r,min(.55,z-.02),z);part(n,'azul',l,r,0,min(.55,z-.02))
   if Z<h:part(n,'cal',l,r,Z,h)
   for s in [l-.052,r+.052]:part('Jamba cepillada','pintura',s-.048,s+.048,max(0,z-.10),Z+.10,.255,col=False)
   part('Dintel','pintura',l-.109,r+.109,Z,Z+.125,.307,col=False)
   for edge in [l-.052,r+.052]:part('Taco de encuentro','pintura',edge-.054,edge+.054,Z-.086,Z+.007,.275,col=False)
   if mode=='win':
    part('Vierteaguas','pintura',l-.11,r+.11,z-.096,z,.36,col=False)
    part('Luna salpicada','vidrio',l,r,z,Z,.011,col=True)
    for s in np.linspace(l,r,max(3,round((r-l)/.54)+1))[1:-1]:part('Mainel','pintura',s-.027,s+.027,z,Z,.115,col=False,detail=3)
    part('Travesaño','pintura',l,r,Z-.46,Z-.40,.130,col=False,detail=3)
   elif mode=='shutter':
    part('Persiana de material','cierre',l,r,.14,Z,.085,col=True)
    for s in (l+.14,r-.14):part('Carril de persiana','hierro',s-.055,s+.055,.02,Z,.15,offset=-.065,col=False)
    for h1 in [.35,.51,.68]:part('Listón de reparación','madera',l+.09,(l+r)/2+.34,h1,h1+.115,.10,offset=-.095,col=False,detail=2)
   cursor=r
 # The outside wash yard starts west of the low wing.
 flat('Gres de recepción',-8.64,8.64,-5.35,1.14,k='gres',depth=.34)
 flat('Sala de lavado',-1.42,8.64,1.14,3.98,k='gres',depth=.34)
 flat('Paso del carro',.775,3.225,3.98,5.3,k='gres',depth=.34)
 wall('Recepción','x',-5.15,-8.60,8.60,3.95,[(-7.75,-4.13,1.02,3.23,'win'),(-2.725,-.875,0,2.50,'door'),(.03,3.68,1.02,3.23,'win'),(4.42,8.04,1.02,3.23,'win')])
 for x in [-8.52,8.52]:
  wall('Testero de tienda','y',x,-5.14,1.15,3.95,[(-3.9,-1.89,1.19,2.98,'win')])
  prism('Frontón encalado','cal',[(x-.09,-5.16,3.94),(x-.09,1.18,3.94),(x-.09,-1.99,5.82)],(.18,0,0),True)
 wall('Paso del despacho','x',1.06,-8.60,8.60,3.95,[(-6.48,-4.48,1.25,2.85,'win'),(.22,3.75,0,2.85,'door'),(5.58,7.64,1.38,2.89,'win')])
 wall('Portal de carga','x',3.88,-1.48,8.60,2.95,[(-.95,-.10,1.15,2.28,'win'),(.775,3.225,0,2.66,'door'),(5.8,7.82,1.16,2.45,'win')])
 for x in [-1.40,8.53]:wall('Testero de lavado','y',x,1.1,3.88,2.96,[(1.55,3.42,1.25,2.45,'win')])
 for y,Y,z,Z in [(-5.52,-1.99,3.86,5.91),(-1.99,1.51,5.91,3.88),(1.05,4.12,3.58,2.99)]:
  xmin=-8.88 if y<0 else -1.65
  prism('Cubierta con faldón','zinc',[(xmin,y,z),(8.88,y,z),(8.88,Y,Z),(xmin,Y,Z)],(0,0,.105),True)
  for x in np.arange(xmin+.19,8.86,.76):beam('Engatillado','hierro',(x,y,z+.118),(x,Y,Z+.118),.035,.035,detail=3)
  if z<Z:continue
  beam('Canalón','zinc',(xmin,Y,Z-.01),(8.88,Y,Z-.01),.132,sides=8)
 for x in [-8.51,8.51]:
  beam('Bajante','zinc',(x,-5.47,3.86),(x,-5.47,.34),.091,sides=10)
  for z in [.54,2.66]:box('Abrazadera','hierro',x-.068,x+.068,-5.54,-5.18,z,z+.034)
 box('Conducto de caldera','ladrillo',-5.92,-5.37,-2.16,-1.57,5.5,7.26,True)
 box('Sombrerete','pintura',-6,-5.29,-2.23,-1.5,7.26,7.4,True)
 # Real sign and opened timber door leaves.
 box('Cartel esmaltado','pintura',-2.75,-.85,-5.291,-5.217,2.82,3.60)
 mesh('Rótulo de la cooperativa','placa',[(-2.69,-5.295,2.86),(-.91,-5.295,2.86),(-.91,-5.295,3.56),(-2.69,-5.295,3.56)],[(0,1,2,3)])
 for x in [-2.64,-.96]:
  for z in [2.91,3.51]:beam('Tornillo cartel','hierro',(x,-5.292,z),(x,-5.31,z),.032,sides=8)
 for x,y,Y,h in [(-2.83,-5.13,-3.39,2.46),(.66,3.90,5.12,2.60),(3.34,3.90,5.12,2.60)]:
  box('Hoja abierta','madera',x-.043,x+.043,y,Y,.045,h,True)
  for z in [.28,h-.26]:box('Travesaño de hoja','pintura',x-.062,x+.062,y+.02,Y-.02,z,z+.105)
  beam('Diagonal de hoja','pintura',(x+.054,y+.09,.38),(x+.054,Y-.09,h-.29),.105,.050)
 # Glazed counter encloses control room, with a clear way round its eastern end.
 wall('Ventanilla de control','x',-1.64,-8.43,-2.76,2.72,[(-7.96,-3.04,.98,2.55,'win')])
 wall('Retorno de control','y',-2.84,-1.62,1.0,2.72,[(-1.27,-.11,0,2.19,'door')])
 box('Repisa de cobro','madera',-8.05,-2.93,-1.93,-1.48,.93,1.02,True)
 for x in [-7.58,-5.96,-4.01]:beam('Escuadra','hierro',(x,-1.71,.59),(x,-1.90,.92),.045)
 # Low loading canopy limited to the raised lateral bench and gate.
 prism('Marquesina de carga','zinc',[(-1.60,3.85,2.93),(3.67,3.85,2.93),(3.67,5.74,2.66),(-1.60,5.74,2.66)],(0,0,.09),True)
 for x in [-1.46,3.54]:
  beam('Pie de marquesina','hierro',(x,5.59,-.06),(x,5.59,2.70),.085,phys=True)
  beam('Tornapunta','hierro',(x,5.59,2.01),(x,4.98,2.81),.066)
 def bench(x,X,y,Y,h):
  for xx in [x+.13,X-.13]:
   for yy in [y+.09,Y-.09]:box('Pata remachada','hierro',xx-.041,xx+.041,yy-.041,yy+.041,-.06,h,True)
  for j in range(4):
   yy=y+(Y-y)*j/4;box('Tabla de banco','duro',x,X,yy,yy+(Y-y)/4-.012,h,h+.085,True)
 bench(-1.30,.42,4.26,5.15,.62)
 bench(5.39,8.21,1.31,2.07,.75)
 def vessel(n,k,x,y,z,profile,ns=20):
  if n=='Nervio de cántaro' and level>=3:return
  ns=ns if level==1 else (16 if level==2 else 10)
  v=[(x+r*cos(a*2*pi/ns),y+r*sin(a*2*pi/ns),z+h) for h,r in profile for a in range(ns)]
  faces=[[j*ns+a,j*ns+(a+1)%ns,(j+1)*ns+(a+1)%ns,(j+1)*ns+a] for j in range(len(profile)-1) for a in range(ns)]
  if n!='Nervio de cántaro':faces.extend([list(reversed(range(ns))),list(range(len(v)-ns,len(v)))])
  mesh(n,k,v,faces)
 def tube(n,k,ps,diameter,ns,detail):
  if level>detail:return
  pts=np.array(ps);closed=np.linalg.norm(pts[0]-pts[-1])<1e-6
  if closed:pts=pts[:-1]
  L=len(pts);verts=[];polys=[];frame=None
  for i,q in enumerate(pts):
   prev=pts[(i-1)%L] if closed or i>0 else q
   nex=pts[(i+1)%L] if closed or i+1<L else q
   tang=unit(nex-prev)
   if frame is None:frame=np.eye(3)[np.argmin(np.abs(tang))]
   frame=unit(frame-np.dot(frame,tang)*tang);second=np.cross(tang,frame)
   verts.extend(q+diameter*.5*(frame*cos(j*2*pi/ns)+second*sin(j*2*pi/ns)) for j in range(ns))
  for i in range(L if closed else L-1):
   for j in range(ns):polys.append((i*ns+j,i*ns+(j+1)%ns,((i+1)%L)*ns+(j+1)%ns,((i+1)%L)*ns+j))
  if not closed:polys.extend([list(reversed(range(ns))),list(range((L-1)*ns,L*ns))])
  mesh(n,k,verts,polys,detail=detail)
 def churn(x,y,h):
  vessel('Cántaro repujado','acero',x,y,h,[(0,.194),(.022,.210),(.06,.204),(.090,.20),(.44,.203),(.48,.197),(.576,.135),(.59,.128),(.635,.133),(.647,.151),(.665,.154),(.681,.132),(.696,.052)])
  # Separate folded carrying bow, broad enough to clear the shoulder and retained by two pivots.
  tilt,heading={5.79:(-.90,-.16),6.35:(-.58,.31),7.48:(.87,-.25),-.87:(-1.10,.28),-.31:(.74,-.08)}[x]
  axis=np.array([cos(heading),sin(heading),0]);out=np.array([-sin(heading),cos(heading),0])
  for sg in [-1,1]:
   hub=np.array([x,y,h+.56])+axis*sg*.150
   beam('Muñón del cántaro','acero',hub-axis*sg*.035,hub+axis*sg*.040,.067,sides=12,detail=2)
  positions=[]
  for angle in np.linspace(0,pi,21 if level==1 else 13 if level==2 else 9):
   f=sin(angle)**.55;dis=.285*f
   positions.append(np.array([x,y,h+.56])+axis*(.187*cos(angle))+out*(.264*f)+[0,0,dis*sin(tilt)])
  tube('Arco oscilante de transporte','acero',positions,.019,7 if level==1 else 5,3)
  pts2=[(x-.07,y,h+.69),(x-.05,y,h+.744),(x+.05,y,h+.744),(x+.07,y,h+.69)]
  tube('Asa de la tapa','acero',pts2,.015,6,2)
  for hh,rr in [(.041,.211),(.404,.207)]:
   vessel('Nervio de cántaro','acero',x,y,h+hh,[(0,rr-.011),(.009,rr),(.024,rr-.011)],20)
 for x,y,z in [(5.79,1.67,.835),(6.35,1.70,.835),(7.48,1.65,.835),(-.87,4.66,.705),(-.31,4.64,.705)]:churn(x,y,z)
 # Fitted trough below the tiled side window; open basin with rolled rim.
 box('Fondo del fregadero','acero',4.04,5.51,2.72,3.48,.76,.80,True)
 for y in [2.72,3.45]:box('Pared de cubeta','acero',4.04,5.51,y,y+.034,.79,1.04)
 for x in [4.04,5.47]:box('Canto de cubeta','acero',x,x+.034,2.72,3.48,.79,1.04)
 for x in [4.12,5.42]:
  for y in [2.80,3.39]:beam('Pie de fregadero','hierro',(x,y,0),(x,y,.78),.044)
 def pipe(n,ps,w,k='acero'):
  tube(n,k,ps,w,8 if w<.04 else 12,3)
 pipe('Grifo de lavado',[(4.72,3.75,0),(4.72,3.75,1.39),(4.72,3.51,1.39),(4.72,3.48,1.35)],.051)
 # Horizontal jacketed vessel and pipework in the service court.
 for x in [-6.75,-4.66]:box('Cuna de ladrillo','ladrillo',x-.23,x+.23,1.72,3.22,-.13,.77,True)
 beam('Tanque horizontal','acero',(-7.23,2.48,1.37),(-4.18,2.48,1.37),1.55,phys=True,sides=24)
 for x in [-7.20,-6.75,-4.67,-4.21]:beam('Aro de la camisa','acero',(x-.028,2.48,1.37),(x+.028,2.48,1.37),1.575,sides=24)
 vessel('Registro superior','acero',-5.81,2.48,2.11,[(0,.248),(.13,.25),(.145,.282),(.18,.281),(.21,.15)])
 pipe('Salida del tanque',[(-4.18,2.48,1.36),(-3.72,2.48,1.36),(-3.62,2.48,1.45),(-3.62,2.48,2.34),(-3.62,2.38,2.45),(-3.62,1.12,2.45)],.097)
 pipe('Retorno exterior',[(-6.71,2.48,2.08),(-6.71,2.48,2.68),(-6.71,2.37,2.79),(-6.71,1.12,2.79)],.080)
 # Pipe runs and instrumentation on the wash wall behind the churn bank.
 pipe('Colector',[(5.52,1.23,0),(5.52,1.23,1.85),(5.63,1.23,1.96),(7.83,1.23,1.96),(7.94,1.23,1.85),(7.94,1.23,0)],.06)
 beam('Caja de manómetro','acero',(6.63,1.23,2.18),(6.63,1.34,2.18),.29,sides=24)
 beam('Esfera manómetro','pintura',(6.63,1.342,2.18),(6.63,1.35,2.18),.248,sides=20)
 beam('Aguja','hierro',(6.63,1.355,2.18),(6.70,1.355,2.24),.012)
 for j,phi in enumerate(np.linspace(-.22*pi,1.22*pi,19)):
  r=.092 if j%3==0 else .103
  beam('Escala de presión','hierro',(6.63+r*cos(phi),1.354,2.18+r*sin(phi)),(6.63+.116*cos(phi),1.354,2.18+.116*sin(phi)),.0052,sides=4,detail=2)
 pipe('Toma del manómetro',[(6.63,1.23,1.96),(6.63,1.23,2.09)],.042)
 for x in (5.52,7.94):
  for z in (.12,.74,1.74):
   beam('Abrazadera del colector','hierro',(x,1.23,z-.015),(x,1.23,z+.015),.084,sides=10,detail=2)
   beam('Anclaje del colector','hierro',(x,1.12,z),(x,1.23,z),.018,sides=6,detail=2)
 for xx in (5.51,8.094):
  for yy in (1.395,1.583,1.773,1.957):beam('Remache','hierro',(xx,yy,.825),(xx,yy,.84),.026,sides=6,detail=1)
 for x in [-3.62,5.52]:
  y,z=(2.49,1.76) if x<0 else (1.29,1.62)
  ps=[(x+.13*cos(a),y+.09,z+.13*sin(a)) for a in np.linspace(0,2*pi,31)]
  pipe('Volante de cierre',ps,.022,'hierro')
  for a in [0,2*pi/3,4*pi/3]:beam('Radio del volante','hierro',(x,y+.09,z),(x+.13*cos(a),y+.09,z+.13*sin(a)),.015,sides=6)
  beam('Tuerca hexagonal','acero',(x,y+.089,z),(x,y+.11,z),.046,sides=6,detail=1)
  beam('Vástago','acero',(x,y-.078,z),(x,y+.095,z),.035,sides=8)

 # Bench scale with enamel dial and tray turned toward customers at the hatch.
 x,y=-4.15,-1.77
 box('Base de báscula','azul',x-.32,x+.32,y-.13,y+.16,1.02,1.12)
 prism('Caja de báscula','pintura',[(x-.24,y-.11,1.12),(x+.24,y-.11,1.12),(x+.34,y-.11,1.57),(x-.34,y-.11,1.57)],(0,.18,0))
 beam('Cuadrante de balanza','pintura',(x,y-.111,1.36),(x,y-.121,1.36),.35,sides=24)
 for a in np.linspace(.25*pi,.75*pi,9):
  beam('Escala de pesaje','hierro',(x+.145*cos(a),y-.124,1.36+.145*sin(a)),(x+.16*cos(a),y-.124,1.36+.16*sin(a)),.01,.012,detail=2)
 beam('Fiel de báscula','hierro',(x,y-.126,1.34),(x-.073,y-.126,1.47),.012,.013)
 vessel('Plato cóncavo','acero',x,y,1.58,[(0,.085),(.03,.16),(.055,.242),(.07,.277)])
 for x in [-7.75,-4.08,.12,4.27,8.05]:
  beam('Tirante de cercha','madera',(x,-5.04,3.83),(x,.96,3.83),.105,.15)
  for yy in [-5.03,.96]:
   beam('Par de cercha','madera',(x,yy,3.88),(x,-1.99,5.68),.11,.145)
  beam('Pendolón','madera',(x,-1.99,3.84),(x,-1.99,5.71),.09,.12)
 for x in [-5.62,3.72]:
  beam('Suspensión de luminaria','hierro',(x,-1.99,5.70),(x,-1.99,3.36),.019,sides=6)
  vessel('Reflector esmaltado','pintura',x,-1.99,3.13,[(0,.225),(.03,.23),(.14,.11),(.19,.035),(.24,.026)])
 for x in [-1.4,8.54]:
  prism('Cierre bajo cubierta','cal',[(x-.07,1.12,2.95),(x-.07,3.88,2.95),(x-.07,1.12,3.56)],(.14,0,0),True)
 for x in [-7.85,-5.32]:
  box('Estante de control','madera',x,x+1.84,.64,.97,1.13,1.21)
  for xx in [x+.12,x+1.68]:beam('Soporte de balda','hierro',(xx,.94,.87),(xx,.67,1.13),.04)
 for j in range(10):
  x=4.02+j*.084;box('Rejilla de desagüe','hierro',x,x+.046,2.25,2.42,.0004,.006,detail=2)

 for xx,zz in [(-3.62,2.45),(-6.71,2.79)]:
  beam('Brida de pasamuro','hierro',(xx,1.12,zz),(xx,1.19,zz),.228,sides=18)
  for t in range(4):
   phi=t*pi*.5+.7;xp=xx+cos(phi)*.078;zp=zz+sin(phi)*.078
   beam('Espárrago de brida','acero',(xp,1.18,zp),(xp,1.21,zp),.029,sides=6,detail=1)
 beam('Brida de descarga','acero',(-4.22,2.48,1.36),(-4.11,2.48,1.36),.216,sides=18)
 vessel('Brida de retorno','acero',-6.71,2.48,2.11,[(0,.123),(.062,.12)])
 # Three localized areas of damaged paint reveal the substrate at cart height.
 for xx,yy,w,h in [(-3.21,-5.24,.40,.26),(3.59,3.968,.28,.32),(7.81,-5.239,.47,.12)]:
  pts=[(-1,.03),(-.80,.39),(-.46,.32),(-.24,.68),(.07,.55),(.39,.90),(.62,.67),(.96,.75),(.84,.24),(.48,.16),(.27,.20),(-.14,.11)]
  coords=[(xx+u*w*.5,yy,.074+v*h)for u,v in pts]
  # Disjoint triangles fan into the cleaned plaster without a rectangular decal border.
  center=len(coords);coords.append((xx,yy,.074+.37*h));mesh('Desconchón de carro','cal',coords,[(center,i,(i+1)%center) for i in range(center)],detail=2)
 box('Tabla del albarán','madera',-2.0,-1.53,.938,.981,1.87,2.46)
 mesh('Registro de entregas','hoja',[(-1.95,.934,1.92),(-1.58,.934,1.92),(-1.58,.934,2.42),(-1.95,.934,2.42)],[(0,1,2,3)],uv=[[(0,1),(1,1),(1,0),(0,0)]])
 box('Pinza del albarán','acero',-1.84,-1.69,.928,.946,2.38,2.43)
 # Plinth tiles end at the doorway. Render the exposed concrete foundation on the exterior sides.
 for y,gap,start,end in [(-5.347,(-2.725,-.875),-8.64,8.64),(3.98,(.775,3.225),-1.42,8.64)]:
  for a,b in [(start,gap[0]),(gap[1],end)]:box('Enlucido del zócalo','cal',a,b,y-.015,y+.015,-.17,.064)
 for x,a,b in [(-8.64,-5.35,1.14),(8.64,-5.35,3.98),(-1.42,1.14,3.98)]:
  box('Retorno del zócalo','cal',x-.015,x+.015,a,b,-.17,.064)
 box('Zócalo del patio','cal',-8.64,-1.42,1.13,1.16,-.17,.064)
 for x in [-8.05,-2.93]:
  box('Remate de la repisa','pintura',x-.015,x+.016,-1.935,-1.478,.928,1.024)
 if level==4:
  # Distant silhouette retains all doors and the main glazed bays, with three-shape floors and wedges.
  keep={'Recepción','Testero de tienda','Frontón encalado','Paso del despacho','Portal de carga','Testero de lavado','Cierre bajo cubierta','Ventanilla de control','Retorno de control','Cubierta con faldón','Conducto de caldera','Sombrerete','Hoja abierta','Marquesina de carga','Pie de marquesina','Cuna de ladrillo','Tanque horizontal','Luna salpicada','Cartel esmaltado','Rótulo de la cooperativa','Tabla de banco','Pata remachada'}
  pieces[:]=[v for v in pieces if v[0] in keep]
  for x,X,y,Y in [(-8.64,8.64,-5.35,1.14),(-1.42,8.64,1.14,3.98),(.775,3.225,3.98,5.3)]:box('Solera lejana','gres',x,X,y,Y,-.29,0)
  for g in perfiles.values():
   v=np.array(g)[:,[0,2,1]];grid=v.reshape(-1,8,3)
   prism('Rampa lejana','gres',[grid[0,0],grid[-1,0],grid[-1,-1],grid[0,-1]],[0,0,-.17])
 return pieces,road
def mapped(k,v,f,uv=None):
 p=v[list(f)];n=unit(np.cross(p[1]-p[0],p[2]-p[0]))
 if uv is not None:return np.array(uv)
 axis=np.argmax(np.abs(n));a=p[:,[1,2] if axis==0 else [0,2] if axis==1 else [0,1]].copy()
 a[:,1]*=-1
 if k=='azul' and axis!=2:return np.column_stack((a[:,0]/3.70,.47-p[:,2]*.31))
 if k=='placa' and axis==1:return np.column_stack(((p[:,0]+2.69)/1.78,(3.56-p[:,2])/.70))
 if k=='duro':
  # Las fibras de wood_brown discurren sobre V. Al girar el corte se conserva el largo de la pieza.
  long=np.argmax(np.ptp(v,axis=0))
  ax=([1,2],[0,2],[0,1])[axis]
  if ax[0]==long:a=np.column_stack((-a[:,1],a[:,0]))
  a+=np.array([.31,.47])*np.sin(v[0].sum()*7.2)
 return a/roles[k][1]



