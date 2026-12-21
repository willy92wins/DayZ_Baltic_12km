"""Geometría en metros, ejes Blender. Una pieza agrupa sus caras visibles y su colisión."""
from math import sin,cos,pi
import numpy as np
from materia import roles
unit=lambda v:v/np.linalg.norm(v)
def build(level=1):
 pieces=[];road=[]
 def mesh(n,k,v,f,phys=False,detail=4,uv=None):
  if level>detail:return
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
  g=np.asarray(cotas).reshape(3,8,3)[:,:,[0,2,1]]
  for j in range(7):
   for lane in range(2):
    a,b,c,d=g[lane,j],g[lane+1,j],g[lane+1,j+1],g[lane,j+1]
    slab('Tablero del umbral '+nombre,[a,b,c],deep=.30)
    slab('Tablero del umbral '+nombre,[a,c,d],deep=.30)
 for x,X,y,Y in [(-7.74,.4,-4.73,.4),(2.6,7.74,-4.73,.4),(-7.74,7.74,.4,1.9),(-7.74,-3.875,1.9,4.74),(-2.125,7.74,1.9,4.74)]:flat('Solera entablada',x,X,y,Y)
 # Facing of the foundation, returning round each doorway.
 for y in [-4.78,4.76]:
  gap=(.4,2.6) if y<0 else (-3.875,-2.125)
  for a,b in [(-7.76,gap[0]),(gap[1],7.76)]:box('Muro de arranque','piedra',a,b,y-.055,y+.055,-.78,.09,True)
 for x in [-7.76,7.76]:box('Testero del basamento','piedra',x-.065,x+.065,-4.725,4.705,-.77,.075,True)
 def wall(n,axis,o,a,b,h,holes):
  # Segment walls at doors and daylight apertures; trim is outside the opening.
  def part(name,k,l,r,z,Z,depth=.17,offset=0,col=True,detail=4):
   if axis=='x':box(name,k,l,r,o-depth/2+offset,o+depth/2+offset,z,Z,col,detail)
   else:box(name,k,o-depth/2+offset,o+depth/2+offset,l,r,z,Z,col,detail)
  cursor=a
  for l,r,z,Z,mode in holes+[(b,b,0,h,'end')]:
   if l>cursor:part(n,'cal',cursor,l,0,h)
   if mode=='end':break
   if z>0:part(n,'cal',l,r,0,z)
   if Z<h:part(n,'cal',l,r,Z,h)
   for s in [l-.052,r+.052]:part('Jamba cepillada','pintura',s-.048,s+.048,max(0,z-.10),Z+.10,.255,col=False)
   part('Dintel','pintura',l-.10,r+.10,Z,Z+.11,.29,col=False)
   if mode=='win':
    part('Vierteaguas','madera',l-.11,r+.11,z-.096,z,.36,col=False)
    part('Luna salpicada','vidrio',l,r,z,Z,.011,col=False)
    for s in np.linspace(l,r,max(3,round((r-l)/.54)+1))[1:-1]:part('Mainel','pintura',s-.027,s+.027,z,Z,.115,col=False,detail=3)
    part('Travesaño','pintura',l,r,Z-.46,Z-.40,.130,col=False,detail=3)
   elif mode=='shutter':
    part('Persiana de material','cierre',l,r,.14,Z,.085,col=True)
    for s in (l+.14,r-.14):part('Carril de persiana','hierro',s-.055,s+.055,.02,Z,.15,offset=-.065,col=False)
    for h1 in [.35,.51,.68]:part('Listón de reparación','madera',l+.09,(l+r)/2+.34,h1,h1+.115,.10,offset=-.095,col=False,detail=2)
   cursor=r
 # Main hall features garage, recessed entry alcove, and rear drying gallery.
 wall('Fachada del depósito','x',-4.33,-4.58,.4,3.54,[(-4.18,-1.47,0,2.62,'shutter'),(-1.05,-.10,1.12,2.65,'win')])
 wall('Fachada de señales','x',-4.33,2.6,7.66,3.54,[(5.20,7.00,1.03,2.67,'win')])
 wall('Umbral remetido','x',-3.57,.29,2.71,3.54,[(.4,2.6,0,2.75,'door')])
 for x in [.32,2.68]:box('Retorno de soportal','cal',x-.074,x+.074,-4.36,-3.55,-.37,3.54,True)
 wall('Testero de radio','y',7.61,-4.33,4.49,3.54,[(-2.7,-.85,1.04,2.68,'win'),(.54,2.48,1.04,2.68,'win')])
 wall('Entrada de escala','y',-4.52,-4.33,4.49,3.54,[(-2.84,-1.35,1.12,2.65,'win'),(-.4,.94,0,2.45,'door')])
 wall('Salida de servicio','x',4.49,-4.58,.38,3.54,[(-3.875,-2.125,0,2.48,'door'),(-1.64,-.35,1.05,2.62,'win')])
 wall('Galería de secado','x',2.94,.38,7.66,3.54,[(.8,2.4,0,2.48,'door'),(3.12,5.28,1.02,2.63,'win')])
 for x in (.46,3.75,7.49):box('Pilar de galería','madera',x-.10,x+.10,4.34,4.57,0,3.55,True)
 # Gabled roof. Each slope, ridge, rake, fascia and ribs are individual members.
 y0,y1=-4.85,4.87;peak=5.28;eave=3.47;mid=.01
 def roof(y):return peak-(peak-eave)*abs(y-mid)/(y1-mid)
 for y in [y0,y1]:
  q=[(-4.73,y,eave),(7.98,y,eave),(7.98,mid,peak),(-4.73,mid,peak)]
  prism('Faldón de junta alzada','zinc',q,(0,0,.135),True)
  beam('Canalón de borde','hierro',(-4.72,y,3.48),(7.96,y,3.48),.116,.135,sides=8)
  for x in np.arange(-4.58,7.96,.535):beam('Junta engatillada','zinc',(x,y,eave+.149),(x,mid,peak+.149),.036,.047,detail=2)
  for x in [-4.73,7.85]:beam('Tabla de borde','cal',(x,y,eave+.02),(x,mid,peak+.02),.16,.19)
 for x in [-4.52,7.61]:prism('Piñón cerrado','cal',[(x,-4.46,3.5),(x,4.55,3.5),(x,mid,5.25)],(.11,0,0),True)
 for x in np.arange(-4.32,7.65,2.35):
  beam('Tirante de cercha','madera',(x,-4.29,3.37),(x,4.43,3.37),.14,.20)
  for y in [-4.29,4.43]:
   beam('Par de cercha','madera',(x,y,3.42),(x,.01,5.12),.14,.17)
   beam('Tornapunta','madera',(x,y*.55,3.42),(x,.01,4.99),.11,.12,detail=3)
  beam('Pendolón','madera',(x,.01,3.42),(x,.01,5.12),.13,.14)
 for x in (-4.45,7.55):
  beam('Bajante','hierro',(x,-4.62,.26),(x,-4.62,3.49),.091,sides=8,detail=2)
  beam('Codo del bajante','hierro',(x,-4.62,.27),(x,-4.83,.17),.092,sides=8,detail=2)
 # Square lookout at the seaward end; two flights rise to the open back door.
 cx=-6.08;cy=-2.56
 for x in [-7.55,-4.66]:
  for y in [-4.05,-1.13]:
   box('Dado del vigía','piedra',x-.20,x+.20,y-.20,y+.20,.02,.54,True)
   beam('Pata del vigía','madera',(x,y,.45),(cx+(x-cx)*.90,cy+(y-cy)*.90,6.83),.23,.25,True)
 for x1,y1,x2,y2 in [(-7.55,-4.05,-4.66,-4.05),(-7.55,-1.13,-7.55,-4.05)]:
  for a,b in [(0,1),(1,0)]:
   aa=[(x1,y1),(x2,y2)]
   beam('Cruz de San Andrés','madera',(*aa[a],1.22),(*aa[b],4.03),.14,.16)
   beam('Riostra alta','madera',(*aa[a],4.1),(*aa[b],6.63),.14,.16)
  beam('Zuncho a media altura','madera',(x1,y1,4.04),(x2,y2,4.04),.19,.24)
 deck=6.9
 flat('Balconada del vigía',-7.94,-4.25,-4.56,-.63,deck,.24)
 for y in [-4.52,-.69]:
  for x in np.linspace(-7.89,-4.32,5):
   if y> -1 and x<-6.8:continue
   beam('Balaustre','hierro',(x,y,deck),(x,y,7.91),.043,sides=6,detail=3)
  for h in [7.39,7.90]:
   beam('Pasamanos','hierro',(-7.89 if y<-1 else -6.45,y,h),(-4.32,y,h),.05,sides=6)
 for x in [-7.89,-4.32]:
  for h in [7.39,7.90]:beam('Retorno de baranda','hierro',(x,-4.52,h),(x,-.69,h),.05,sides=6)
  for y in [-3.23,-1.91]:beam('Balaustre','hierro',(x,y,deck),(x,y,7.91),.043,sides=6,detail=3)
 for y in [-3.85,-1.25]:
  for a,b in ([(-7.29,-4.85)] if y<-3 else [(-6.19,-4.85)]):
   box('Faldón rojo del puesto','rojo',a,b,y-.066,y+.066,deck,7.83,True)
   box('Ventana panorámica','vidrio',a,b,y-.018,y+.018,7.83,9.12)
  for x in np.linspace(-7.28,-4.86,5):
   if y>-2 and x<-6.20:continue
   box('Montante del mirador','pintura',x-.047,x+.047,y-.072,y+.072,7.81,9.21)
 for x in [-7.28,-4.86]:
  box('Costado de cabina','rojo',x-.067,x+.067,-3.86,-1.21,deck,7.83,True)
  box('Paño de vidrio','vidrio',x-.018,x+.018,-3.86,-1.21,7.83,9.12)
  for y in np.linspace(-3.85,-1.25,5):box('Montante lateral','pintura',x-.07,x+.07,y-.041,y+.041,7.81,9.21)
 q=[(-7.61,-4.15,9.16),(-4.52,-4.15,9.16),(-4.52,-.93,9.16),(-7.61,-.93,9.16)]
 for i in range(4):prism('Sombrerete de cinc','zinc',[q[i],q[(i+1)%4],(cx,cy,9.96)],(0,0,.085))
 beam('Aguja de radio','hierro',(cx,cy,10.03),(cx,cy,11.60),.056,sides=8)
 for a in q:beam('Tensor de antena','hierro',(cx,cy,10.68),(a[0],a[1],9.23),.019,sides=5,detail=2)
 # Double switchback stair along the west side. Keep the deck footprint clear below the upper flight.
 for flight,(x0,x1,yA,yB,zA,zB) in enumerate([(-6.25,-4.94,-.66,4.00,0,3.45),(-7.68,-6.37,4.00,-.66,3.45,6.90)]):
  for j in range(20):
   ya=yA+(yB-yA)*j/20;yb=yA+(yB-yA)*(j+1)/20;z=zA+(zB-zA)*(j+1)/20
   # Narrow tread nosing; actual Roadway follows the walking ramp.
   box('Peldaño de escala','madera',x0,x1,min(ya,yb),max(ya,yb),z-.095,z,False)
  for x in [x0+.055,x1-.055]:
   beam('Zanca','madera',(x,yA,zA-.09),(x,yB,zB-.09),.13,.23)
   beam('Pasamanos de escala','hierro',(x,yA,zA+.94),(x,yB,zB+.94),.055,sides=6)
   for t in np.linspace(0,1,9):
    y=yA+(yB-yA)*t;h=zA+(zB-zA)*t;beam('Pie de pasamanos','hierro',(x,y,h-.05),(x,y,h+.94),.045,sides=6,detail=3)
  aa=np.array([(x0,yA,zA),(x1,yA,zA),(x1,yB,zB),(x0,yB,zB)])
  if yB<yA:aa=aa[::-1]
  road.extend([aa[[0,1,2]],aa[[0,2,3]]])
  prism('Soporte bajo peldaños','madera',aa-[0,0,.12],[0,0,-.055],True)
 flat('Descansillo de escala',-7.72,-4.91,4.0,4.73,3.45,.17)
 # Fixtures specific to a civilian rescue station: rope fenders, four quartered rings and hooks.
 def ring(n,c,r,t,mode='vertical',detail=2):
  c=np.array(c);v=[];f=[];major=(28 if level==1 else 16) if mode=='horizontal' else (32 if level==1 else 20);minor=(7 if level==1 else 5)if mode=='horizontal'else (8 if level==1 else 6)
  for i in range(major):
   ang=i*2*pi/major;rad=np.array([cos(ang),0,sin(ang)]) if mode=='vertical' else np.array([cos(ang),sin(ang),0]);axis=np.array([0,1,0]) if mode=='vertical' else np.array([0,0,1])
   for j in range(minor):
    al=j*2*pi/minor;v.append(c+(r+t*cos(al))*rad+t*sin(al)*axis)
  for i in range(major):
   for j in range(minor):
    a=i*minor+j;b=i*minor+(j+1)%minor;h=((i+1)%major)*minor;f.append([a,h+j,h+(j+1)%minor,b])
  if mode=='vertical':f=[z[::-1]for z in f]
  for k in ['aro','lona'] if mode=='vertical' else ['cordel']:
   selected=[q for i,q in enumerate(f) if mode=='horizontal' or (k=='lona')==((i//minor)%(major//4)<max(1,major//16))]
   mesh(n,k,v,selected,detail=detail)
 for x,y,z in [(3.40,-4.53,1.72),(5.84,2.78,1.68),(-4.27,4.67,1.65)]:
  ring('Corona con cintas', (x,y,z),.31,.077)
  box('Gancho de la corona','hierro',x-.044,x+.044,y-.031,y+.06,z+.29,z+.44,False,2)
 # Front-facing enamel sign; measures 1.10 x .55 m.
 x0,x1=3.89,5.0;y=-4.442;z0,z1=1.48,2.035
 box('Respaldo de la señal','hierro',x0-.025,x1+.025,y,y+.042,z0-.025,z1+.025)
 mesh('Placa esmaltada nº 01','placa',[(x0,y-.006,z0),(x1,y-.006,z0),(x1,y-.006,z1),(x0,y-.006,z1)],[[0,1,2,3]],uv=[[(0,1),(1,1),(1,0),(0,0)]])
 # Bench and radio on east side, timber lockers and netting on the rear elevation.
 for x in [6.82,7.28]:
  for y in [-2.7,-.1]:box('Pata de banco','madera',x-.06,x+.06,y-.06,y+.06,0,.86)
 box('Banco de radio','madera',6.66,7.42,-2.87,.11,.80,.92,True)
 box('Receptor de banda marina','hierro',6.84,7.29,-2.38,-1.68,.92,1.28)
 for t in [-2.26,-1.84]:beam('Mando de sintonía','hierro',(6.83,t,1.07),(6.795,t,1.07),.077,sides=8,detail=2)
 for j in range(6):box('Escala de frecuencias','cal',6.822,6.84,-2.25+j*.076,-2.232+j*.076,1.16,1.21,False,1)
 for x in [4.1,5.43,6.76]:
  for z in [.47,1.16]:box('Anaquel de redes','madera',x-.55,x+.55,2.02,2.65,z,z+.08)
  for y in [2.10,2.56]:
   for i in [-.48,.48]:box('Pie de estante','madera',x+i-.04,x+i+.04,y-.045,y+.045,0,1.48)
  for j in range(3):ring('Cabo en adujas',(x,2.32,1.272+.059*j),.202+j*.011,.033,'horizontal')
 # Industrial pendant lights and hinged weather lamps.
 for x in [-2.35,1.2,4.76]:
  beam('Suspensión de lámpara','hierro',(x,.01,4.78),(x,.01,3.14),.025,sides=5,detail=2)
  beam('Pantalla de esmalte','hierro',(x,.01,3.10),(x,.01,3.17),.34,sides=12,detail=2)
  beam('Globo de lámpara','cal',(x,.01,2.98),(x,.01,3.09),.13,sides=8,detail=2)
 # Perfil continuo de tablas y goterón de la marquesina remetida.
 for x in [.255,2.745]:
  box('Pilastra de acceso','pintura',x-.09,x+.09,-4.76,-4.50,-.40,3.05,True)
  beam('Ménsula a cartabón','madera',(x,-4.53,2.39),(x,-4.91,2.92),.11,.15)
 box('Friso del soportal','pintura',.12,2.88,-4.85,-4.53,2.86,3.05)
 prism('Visera de acceso','zinc',[(.06,-4.96,2.99),(2.94,-4.96,2.99),(2.94,-3.77,3.35),(.06,-3.77,3.35)],(0,0,.085),True)
 beam('Goterón de marquesina','hierro',(.06,-4.96,3.0),(2.94,-4.96,3.0),.052,sides=6)
 for x in [-7.58,-6.46,-5.04]:
  for y in [4.13,4.62]:
   box('Pie de descansillo','madera',x-.079,x+.079,y-.079,y+.079,.03,3.32,True)
  beam('Jabalcón bajo descansillo','madera',(x,3.7,2.70),(x,4.49,3.32),.11,.12)
 for x in [-7.66,-4.98]:
  for y in [4.05,4.69]:
   beam('Poste de descansillo','hierro',(x,y,3.42),(x,y,4.43),.062,sides=8)
  beam('Guardacuerpo','hierro',(x,4.05,4.43),(x,4.69,4.43),.057,sides=8)
 for z in [3.95,4.43]:beam('Antepecho de giro','hierro',(-7.66,4.69,z),(-4.98,4.69,z),.053,sides=8)
 # Fine filaments collapse at a distance; the headers and two draped hems stay.
 for x in [2.67,4.26,5.85]:
  L=1.57;y=4.37
  def knot(j,i):
   t=j/12;h=.94+.13*sin(pi*t+.5);u=i/8
   return (x+L*t+.031*sin(u*pi*1.5),y+.08*sin(pi*t)*u,2.81-.22*sin(pi*t)-u*h)
  for j in range(12):
   beam('Relinga de redes','cordel',knot(j,0),knot(j+1,0),.029,sides=5,detail=3)
   beam('Peso del paño','cordel',knot(j,8),knot(j+1,8),.025,sides=5,detail=2)
  for i in range(8):
   for j in range(13):
    if (i+j)%2==0:
     for step in [-1,1]:
      if 0<=j+step<=12:
       aa=np.array(knot(j,i));bb=np.array(knot(j+step,i+1));ww=unit(np.cross(bb-aa,[0,1,0]))*.008
       mesh('Paño de red remendada','cordel',[aa-ww,aa+ww,bb+ww,bb-ww],[[0,1,2,3],[3,2,1,0]],detail=1)
 for x in [.51,3.75,7.49]:
  beam('Soporte de soga','hierro',(x,4.47,3.2),(x,4.37,2.81),.046,sides=6)
 beam('Cable del secadero','cordel',(.51,4.37,2.81),(7.49,4.37,2.81),.026,sides=6)
 def rope(n,pts,d=.023,k='cordel',detail=2):
  for a,b in zip(pts,pts[1:]):beam(n,k,a,b,d,sides=6,detail=detail)
 for x,y,z in [(3.40,-4.53,1.72),(5.84,2.78,1.68),(-4.27,4.67,1.65)]:
  pts=[]
  for t in np.linspace(0,2*pi,41):
   rr=.377+.066*abs(sin(t*2+.6));pts.append((x+cos(t)*rr,y-.014-.016*cos(2*t),z+sin(t)*rr))
  rope('Rabiza de salvavidas',pts,.025)
  for t in [.0,.5*pi,pi,1.5*pi]:
   beam('Presilla de amarre','lona',(x+cos(t)*.32,y-.077,z+sin(t)*.32),(x+cos(t)*.40,y-.033,z+sin(t)*.40),.033,sides=6,detail=2)
  beam('Gancho doblado','hierro',(x,y,z+.38),(x,y-.091,z+.346),.052,sides=8)
 # Main working bench, face toward entering visitors; drawer carcass, vice and hand tools.
 for x in [4.66,6.42]:
  for y in [.49,1.09]:box('Pata de banco de aparejos','madera',x-.065,x+.065,y-.065,y+.065,0,.82)
 box('Encimera de aparejos','madera',4.49,6.58,.33,1.24,.80,.935,True)
 box('Travesaño de banco','madera',4.57,6.51,.49,.59,.22,.33)
 for x in [4.79,5.48,6.15]:
  box('Cajón de boyas','pintura',x-.27,x+.27,.37,1.16,.52,.78)
  for xx in (x-.065,x+.065):beam('Patilla del cajón','hierro',(xx,.343,.68),(xx,.392,.68),.018,sides=6,detail=2)
  beam('Tirador de cajón','hierro',(x-.075,.343,.68),(x+.075,.343,.68),.035,sides=6,detail=2)
 for yy in (.39,1.14):
  box('Guía de cajón','duro',4.54,6.53,yy,yy+.065,.768,.812)
 for yy in (.613,.925):
  box('Junta de banco','hierro',4.503,6.567,yy,yy+.006,.93,.936,False,1)
 for xx in (4.619,6.453):
  for yy in (.462,.842,1.113):beam('Clavo de banco','hierro',(xx,yy,.933),(xx,yy,.937),.018,sides=6,detail=1)
 for xx in (4.692,4.876):
  for yy in (.41,.624):beam('Tirafondo','hierro',(xx,yy,1.02),(xx,yy,1.048),.028,sides=6,detail=1)
 box('Pie de tornillo de banco','hierro',4.65,4.91,.37,.65,.935,1.03)
 box('Mandíbula fija','hierro',4.68,4.90,.47,.57,1.01,1.16)
 box('Mordaza móvil','hierro',4.68,4.90,.32,.396,1.01,1.16)
 beam('Husillo de mordaza','hierro',(4.79,.24,1.055),(4.79,.51,1.055),.057,sides=8)
 beam('Maneral','hierro',(4.69,.251,.98),(4.88,.251,1.12),.027,sides=8,detail=2)
 for j in range(3):
  x=5.28+j*.15
  beam('Aguja de remallar','madera',(x,.61,.955),(x+.10,.85,.955),.031,.02,detail=2)
 def ellipsoid(n,k,c,r,detail):
  vs=[];fs=[];a,b,h=r;cx,cy,cz=c;vs.append((cx,cy,cz-h))
  for zz in [-.8,-.4,0,.4,.8]:
   for i in range(12):
    t=i*pi/6;s=(1-zz*zz)**.5;vs.append((cx+a*s*cos(t),cy+b*s*sin(t),cz+h*zz))
  vs.append((cx,cy,cz+h))
  for j in range(12):
   i=1+j;l=1+(j+1)%12;fs.extend([[0,l,i],[i+48,l+48,61]])
   for m in range(4):fs.append([i+m*12,l+m*12,l+(m+1)*12,i+(m+1)*12])
  mesh(n,k,vs,fs,detail=detail)
 for j in range(3):
  x=5.815+j*.246;y=(.86,.646,.995)[j]
  ellipsoid('Boyarín de corcho pintado','aro',(x,y,1.052),(.105,.105,.118),2)
  # Aro de asiento bajo cada corcho. Los tres apoyan sobre el banco.
  beam('Asiento del flotador','cordel',(x,y,.935),(x,y,.952),.12,sides=12,detail=1)
  beam('Espiga del boyarín','cordel',(x,y,1.15),(x,y,1.22),.038,sides=6,detail=2)
 # Pegboard and a receiver face are near the eye line. Walkways remain clear.
 for xx in (6.878,7.36):
  for yy in (.589,1.904):box('Pie de armario','hierro',xx-.029,xx+.029,yy-.029,yy+.029,0,.292)
 box('Armario de señales','pintura',6.82,7.42,.51,1.97,.28,1.82,True)
 for z in [.54,1.04,1.53]:
  box('Bandeja de señales','madera',6.69,6.88,.62,1.83,z,z+.08)
 for x in [3.82,4.38]:box('Patillas de receptor','hierro',x-.037,x+.037,2.42,2.56,1.24,1.31)
 box('Radio de galena','hierro',3.65,4.54,2.31,2.65,1.30,1.73)
 box('Dial lechoso','lona',3.92,4.47,2.286,2.315,1.55,1.65)
 for x in [3.79,4.19,4.37]:beam('Mando de baquelita','hierro',(x,2.32,1.42),(x,2.253,1.42),.074,sides=8)
 for x in [3.82,4.35]:beam('Antena telescópica','hierro',(x,2.61,1.7),(x+.15,2.61,2.25),.018,sides=5,detail=2)
 # Una misma veta sigue el largo de los pies y de cada superficie de trabajo.
 nombres={'Pata de banco','Banco de radio','Anaquel de redes','Pie de estante','Pata de banco de aparejos','Encimera de aparejos','Travesaño de banco','Aguja de remallar','Bandeja de señales'}
 pieces[:]=[(n,('duro' if k=='madera' and n in nombres else k),v,f,c,u) for n,k,v,f,c,u in pieces]
 return pieces,road
def mapped(k,v,f,uv=None):
 p=v[list(f)];n=unit(np.cross(p[1]-p[0],p[2]-p[0]))
 if uv is not None:return np.array(uv)
 axis=np.argmax(np.abs(n));a=p[:,[1,2] if axis==0 else [0,2] if axis==1 else [0,1]].copy()
 a[:,1]*=-1
 if k in ('cal','cierre') and axis!=2:a=a[:,::-1]
 if k=='duro':
  # Las fibras de wood_brown discurren sobre V. Al girar el corte se conserva el largo de la pieza.
  long=np.argmax(np.ptp(v,axis=0))
  ax=([1,2],[0,2],[0,1])[axis]
  if ax[0]==long:a=np.column_stack((-a[:,1],a[:,0]))
  a+=np.array([.31,.47])*np.sin(v[0].sum()*7.2)
 return a/roles[k][1]



