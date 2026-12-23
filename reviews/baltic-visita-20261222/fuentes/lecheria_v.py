from valvulas_v import *
def editar(d,cut,swap):
 p=d/'lecheria.py'
 cut(p,"  for s in [l-.052,r+.052]","   if mode=='win':",'''  if mode=='win':
    for s in [l-.052,r+.052]:part('Jamba cepillada','pintura',s-.048,s+.048,max(0,z-.10),Z+.10,.255,col=False)
    part('Dintel','pintura',l-.109,r+.109,Z,Z+.125,.307,col=False)
    for edge in [l-.052,r+.052]:part('Taco de encuentro','pintura',edge-.054,edge+.054,Z-.086,Z+.007,.275,col=False)
''')
 cut(p,' for x,y,Y,h in [(-2.83',' # Glazed counter')
 cut(p,' bench(5.39',' def vessel(')
 cut(p,' def churn(',' def pipe(')
 cut(p," pipe('Grifo de lavado'"," # Horizontal jacketed vessel")
 cut(p," beam('Caja de manómetro'"," for x in (5.52,7.94):")
 cut(p," for xx in (5.51,8.094):"," for x in [-7.75,-4.08,.12,4.27,8.05]:")
 cut(p," for x in [-7.85,-5.32]:"," for j in range(10):")
 cut(p," for x in [-8.05,-2.93]:"," if level==4:")
 swap(p,("box('Repisa de cobro','madera',-8.05,-2.93,-1.93,-1.48","box('Repisa de cobro','madera',-8.05,-2.93,-2.403,-1.482"),
 ("(x,-1.90,.92)","(x,-2.296,.92)"))
 swap(p,('1.55,phys=True,sides=24','1.55,phys=True,sides=40'),('1.575,sides=24','1.575,sides=40'))
def filtrar(n,q):return n not in ('Luna salpicada','Salida del tanque','Retorno exterior','Colector','Registro de entregas')
def vidrios(t):
 # Una pieza por luz de carpintería. En los huecos rotos solo los fragmentos conservados tienen volumen.
 ventanas=[('x',-5.15,-7.75,-4.13,1.02,3.23,{2,5}),('x',-5.15,.03,3.68,1.02,3.23,{0,1}),('x',-5.15,4.42,8.04,1.02,3.23,{4}),
 ('y',-8.52,-3.9,-1.89,1.19,2.98,{2}),('y',8.52,-3.9,-1.89,1.19,2.98,{1}),
 ('x',1.06,-6.48,-4.48,1.25,2.85,set()),('x',1.06,5.58,7.64,1.38,2.89,{1}),
 ('x',3.88,-.95,-.10,1.15,2.28,set()),('x',3.88,5.8,7.82,1.16,2.45,{0}),
 ('y',-1.4,1.55,3.42,1.25,2.45,{1}),('y',8.53,1.55,3.42,1.25,2.45,set()),
 ('x',-1.64,-7.96,-3.04,.98,2.55,set())]
 rotas=0
 for j,(axis,fijo,lo,hi,z,Z,rotos)in enumerate(ventanas):
  w=np.linspace(lo,hi,max(3,round((hi-lo)/.54)+1))
  def pt(x,y,h):return [x,fijo+y,h]if axis=='x'else [fijo-y,x,h]
  def panel(x,X,z,Z):
   wh=[X-x,.012,Z-z];t.box('Paño de vidrio','glass',pt((x+X)/2,0,(z+Z)/2),wh if axis=='x'else [wh[1],wh[0],wh[2]],solid=True)
  def astilla(seq):
   pts=[pt(u,v,h)for v in (-.006,.006)for u,h in seq]
   fs=[[0,1,2],[5,4,3],[0,3,4,1],[1,4,5,2],[2,5,3,0]]
   if np.cross(np.subtract(pts[1],pts[0]),np.subtract(pts[2],pts[0]))@np.subtract(pts[3],pts[0])>0:fs=[q[::-1]for q in fs]
   t.mesh('Vidrio roto','glass',pts,fs,solid=True,tier=3)
   for a,b in zip(seq,seq[1:]+seq[:1]):
    if a[0]!=b[0] and a[1]!=b[1]:t.span('Canto de cristal','enamel',pt(a[0],0,a[1]),pt(b[0],0,b[1]),.0028,.0035,tier=2)
  for i,(l,r)in enumerate(zip(w,w[1:])):
   l+=.01 if i>0 else 0;r-=.01 if i+2<len(w) else 0
   panel(l,r,Z-.424,Z)
   H=Z-.439;W=r-l;g=H-z
   if fijo==-1.64 and i==4:
    panel(l,r,1.6935,H)
    t.box('Pasadocumentos','oak',pt((l+r)*.5,0,1.665),(W,.089,.057))
    continue
   if i not in rotos:panel(l,r,z,H);continue
   rotas+=1;offset=.15+.037*((i+3*j)%7)
   a=(l,z);b=(r,z);c=(r,H);d=(l,H)
   astilla([a,(l,z+g*offset),(l+W*.253,z+g*.114)])
   astilla([a,b,(r-W*.203,z+g*.084)])
   astilla([b,(r,z+g*(.502-offset)),(r-W*.18,z+g*.131)])
   astilla([c,d,(l+W*.535,H-g*offset)])
   astilla([d,(l,H-g*.385),(l+W*.135,H-g*.134)])
   if (i+j)%2:astilla([c,(r-W*.195,H-g*.184),(r,H-g*.33)])
 t.datos.append(dict(roturas=rotas))
def lechera(t,x,y,z,j):
 metal='steel'
 profile=[(.184,0),(.204,.009),(.211,.020),(.211,.049),(.20,.059),(.20,.409),(.206,.427),(.20,.451),(.19,.489),(.139,.564),(.126,.589),(.126,.625),(.145,.639),(.147,.657),(.12,.67)]
 torno(t,'Cántaro repujado',metal,x,y,z,profile,32,cerrar=True,tier=3)
 aro(t,'Cerco de cántaro','iron',(x,y,z+.426),(0,0,1),.20,.008,32,tier=2)
 torno(t,'Tapa engatillada','iron',x,y,z,[(.152,.653),(.152,.674),(.134,.683),(.075,.696)],32,cerrar=True)
 a=[.12,-.31,.35,-.32,.49][j];dir=A([cos(a),sin(a),0]);u=A([-sin(a),cos(a),0])
 base=A([x,y,z]);h=base+[0,0,.54]
 for s in (-1,1):
  t.rod('Pivote de asa','iron',h+dir*s*.114,h+dir*s*.213,.024,12,tier=2)
  t.rod('Remache','steel',h+dir*s*.202,h+dir*s*.218,.017,8,tier=2)
 # El asa pivota de una oreja a la otra, descansa contra el hombro o queda en pie.
 b=(.16,.91,-.12,.66,.28)[j]
 arco_asa=[h+dir*.204*cos(phi)+(u*cos(b)+[0,0,sin(b)])*.229*sin(phi)for phi in np.linspace(0,pi,29)]
 codo(t,'Asa basculante','iron',arco_asa,.0095,10,.005,2)
 codo(t,'Empuñadura de asa','aged',arco_asa[11:18],.0145,10,.005,2)
 for tag in (.074,.386):
  aro(t,'Nervio bajo de cántaro','aged',(x,y,z+tag),(0,0,1),.1995,.0039,28,5,1)
 for sign in (-1,1):
  aro(t,'Ojo de asa','iron',h+dir*sign*.201,dir,.023,.006,14,6,2)
 puntos=[base+dir*q+[0,0,h0]for q,h0 in ((-.061,.68),(-.057,.72),(-.039,.739),(.039,.739),(.057,.72),(.061,.68))]
 codo(t,'Tirador de la tapa','steel',puntos,.008,8,.004,2)
 t.rod('Lechera física','steel',base,base+[0,0,.686],.196,10,.149,visible=False,solid=True)
def tuberias(t):
 # Doblados de radio largo. Los extremos del colector entran en la solera por dos manguitos.
 def conducto(n,k,q,d):
  pts=[q[0]]
  for a,b,c in zip(q,q[1:],q[2:]):
   u=unit(np.subtract(a,b));v=unit(np.subtract(c,b))
   assert abs(np.dot(u,v))<.0001
   r=min(d*1.52,np.linalg.norm(np.subtract(a,b))*.43,np.linalg.norm(np.subtract(c,b))*.43)
   pts.extend([A(b)+r*(u*(1-sin(t1))+v*(1-cos(t1)))for t1 in np.linspace(0,pi/2,9)])
  codo(t,n,k,pts+[q[-1]],d*.5,16,.004,3)
 conducto('Salida de tanque','aged',[(-4.18,2.48,1.36),(-3.62,2.48,1.36),(-3.62,2.48,2.45),(-3.62,1.12,2.45)],.097)
 conducto('Retorno de tanque','aged',[(-6.71,2.48,2.08),(-6.71,2.48,2.79),(-6.71,1.12,2.79)],.080)
 conducto('Colector de llenado','steel',[(5.52,1.23,0),(5.52,1.23,1.96),(7.94,1.23,1.96),(7.94,1.23,0)],.06)
 for x in (5.52,7.94):
  t.rod('Pasatubo','iron',(x,1.23,0),(x,1.23,.045),.068,18,.046,tier=2)
 for x in (5.72,7.46):
  for d in (-.016,.016):t.rod('Racor','aged',(x+d-.01,1.23,1.96),(x+d+.01,1.23,1.96),.046,16,tier=2)
  t.rod('Junta de racor','coal',(x-.006,1.23,1.96),(x+.006,1.23,1.96),.042,14,tier=2)
 # En la tapa del tanque, refuerzo estampado con varillas de apriete y asidero.
 aro(t,'Cerco de tanque','aged',(-4.17,2.48,1.37),(1,0,0),.673,.014,38,7)
 for a in np.arange(12)*tau/12:
  yy=2.48+.715*cos(a);h=1.37+.715*sin(a)
  t.rod('Tuerca del depósito','iron',(-4.18,yy,h),(-4.151,yy,h),.028,6,tier=2)
 for s in (-1,1):
  x=-5.81+.12*s
  t.rod('Pata del tirador','iron',(x,2.48,2.314),(x,2.48,2.39),.015,12,tier=2)
 t.rod('Manija del depósito','aged',(-5.952,2.48,2.39),(-5.668,2.48,2.39),.021,12,tier=2)
 for x,z in [(-3.62,2.45),(-6.71,2.79)]:
  t.rod('Casquillo de pared','aged',(x,1.13,z),(x,1.21,z),.091,18,.079,tier=2)
def hoja(t):
 # Conservar el formulario original del autor. Añadir pliegue, bordes y respuesta de papel con la pinza en contacto.
 mat=(pathwin('blt_once_vo01/hoja_co.paa'),pathwin('dz/gear/consumables/data/loot_paper.rvmat'),.56)
 U=[0,.031,.18,.475,.5,.534,.89,.974,1.];V=[0,.06,.37,.657,.68,.864,.959,1.]
 vs=[];fs=[];uv={}
 for j,v in enumerate(V):
  for i,u in enumerate(U):
   x=-1.95+.37*u+.003*v
   z=2.42-.50*v+.0027*sin(37*u)*v**9
   if i==0 and j>=6:x+=.009
   if i==8 and j==7:z+=.026
   y=.937-.0017*(1+sin(u*9+v*3))-.003*(j==4)-.002*(i==4)-max(0,v-.8)**2*(.68+.54*cos(5.5*u))
   vs.append((x,y,z))
   if i and j:
    n=len(vs)-1;m=len(U)
    uv[len(fs)]=[(U[i-1],v),(u,v),(u,V[j-1]),(U[i-1],V[j-1])]
    fs.append((n-1,n,n-m,n-m-1))
 t.mesh('Registro de entregas',mat,vs,fs,tier=3,uv=uv,twosided=True)
 for xx in (-1.819,-1.709):
  t.rod('Remache de la pinza','aged',(xx,.928,2.411),(xx,.921,2.411),.0068,10,tier=1)
 codo(t,'Resorte de la pinza','iron',[(-1.796,.928,2.407),(-1.796,.917,2.427),(-1.781,.912,2.439),(-1.748,.912,2.439),(-1.733,.917,2.427),(-1.733,.928,2.407)],.004,8,.002,1)
def detalle(t):
 tuberias(t);hoja(t)
 paso(t,'Tienda','x',-5.15,-2.725,-.875,2.50,'vidrio',-1)
 paso(t,'Cooperativa','x',3.88,.775,3.225,2.66,'paint',1)
 paso(t,'Caja','y',-2.84,-1.27,-.11,2.19,'paint',-1,abierto=0,inversa=True)
 vidrios(t)
 # El cromado de la balanza no entra en el plano del mostrador.
 p=t.prop
 p('scale',-4.307,-2.097,1.02,90)
 for xx in (-8.028,-2.96):tabla(t,'Canto de repisa','oak',(xx,-1.941,.98),(.077,.91,.106),.013)
 p('kitchen_unit_a_dz',-5.447,-1.211,0,180)
 p('cashier',-5.822,-1.195,.88,90)
 p('office_chair',-5.769,-.505,0,-12)
 p('fridge',-7.99,.524,0,7)
 p('class_case_a_closed',-7.152,.627,0,0)
 p('wall_board_02',-7.18,.934,1.437,180)
 p('shelf_dz',-3.48,.384,0,90)
 p('school_clock',-3.79,.941,1.972,0)
 p('long_bench',2.509,-4.628,0,180)
 p('shelf_1side',8.116,-.474,0,0)
 p('metalcrate',7.024,.458,0,93)
 p('metalcrate_02',6.184,.412,0,86)
 p('kitchen_unit_a_dz',4.756,.633,0)
 bot='dz/gear/drinks/milkbottle.p3d'
 for x,y,z in [(-6.87,-2.18,1.02),(-6.731,-2.132,1.02),(-6.78,-1.964,1.02),(4.65,.581,.88),(4.842,.74,.88),(5.07,.598,.88)]:
  p(bot,x,y,z,round(77*x)%360)
 # La zona húmeda queda en una única pared. El corredor paralelo no se estrecha frente al lavabo.
 p('lab_sink',4.681,1.706,0,180)
 h=p('workbench_dz',6.782,1.856,0,180)
 for j,(x,y,z)in enumerate([(5.943,1.857,h),(6.613,1.823,h),(7.582,1.741,h),(-.87,4.66,.705),(-.31,4.64,.705)]):lechera(t,x,y,z,j)
 manometro(t,(6.63,1.379,2.213),(0,1,0),.161,.41)
 t.rod('Racor de presión','iron',(6.63,1.229,1.943),(6.63,1.289,2.15),.034,16,tier=2)
 for x,y,z in [(-3.62,2.48,1.77),(5.52,1.23,1.639)]:
  t.rod('Cuerpo de válvula','iron',(x,y,z),(x,y+.16,z),.044,16,tier=2)
  volante(t,(x,y+.193,z),(0,1,0),.13,'red',4)
 t.datos.append(dict(holgura_balanza_vidrio=2.097-.411/2-1.64-.006,corredor_lavado=3.88-.085-(1.856+.50)))
