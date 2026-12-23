from valvulas_v import *
def editar(d,cut,swap):
 p=d/'architecture.py'
 cut(p,'def bench(x,y,length','for z in (1.41,1.68):')
 cut(p,"box('Registro con cenicero'","for i in range(4):\n    for j in range(3):")
 cut(p,"stick('Tubo de humos'","box('Chimenea de ladrillo'")
 cut(p,"for z in (6.14,6.37):","# Turn firebox")
 cut(p,'def pail(x,y,z,r):',"box('Placa de la baña'")
 cut(p,'# End boards of a slatted duckboard','for x in (4.11,4.24')
 swap(p,("box('Chimenea de ladrillo','brick',x,y+.28,3.14,.68,.78,3.35","box('Chimenea de ladrillo','brick',x,y+.28,3.14,.68,.78,2.95"))
def filtrar(n,q):return n not in ('Hoja abierta','Jamba rebajada','Dintel','Gozne')
def paño(t,x,y,z,s,i):
 # Un único paño recorre el gancho. Las dos faldas son desiguales y el dobladillo continúa hasta el canto.
 tejido=material_local(t,'data/linen',.71);W=.372+.052*cos(i*2);H=.714+.094*sin(i*1.35)
 pts=[];uv=[];fs=[];normals={}
 # s apunta al interior de la sala. El dorso corto roza la tabla, sin atravesarla.
 camino=[(-.021+.025*v,(-.474*H)*(v**.86),.7*v)for v in np.linspace(1.,.04,9)]
 camino+=[(-.021*cos(a),.024*sin(a),0)for a in np.linspace(0,pi,9)]
 camino+=[(.021+.100*(v**.44),-H*v,v)for v in np.linspace(.035,1.,19)]
 L=len(camino);N=14
 for j,(d,h,v)in enumerate(camino):
  trasera=j<9;w=.073+W*v**.72
  for k in range(N+1):
   u=k/N-.5
   cresta=sin(14*u+.51*i+v*1.992)+.31*cos(28*u-.23*i+v)
   fold=(.007 if trasera else .036)*cresta*v**.47
   xx=x+w*u+.027*sin(i+3*v)*v
   yy=y+s*(d+fold+(.025 if not trasera else .006)*abs(u)*v)
   zz=z+h-.017*abs(u)*2+v*v*(.051*sin(4*u+i)+.021*cos(15*u-.4*i))
   pts.append((xx,yy,zz));uv.append(((i%2)*.5+.014+.472*k/N,.015+.966*j/(L-1)))
 for j in range(L-1):
  for k in range(N):
   a=j*(N+1)+k;fs.append([a,a+1,a+N+2,a+N+1])
 P=A(pts);ns=np.zeros_like(P)
 for f in fs:
  a,b,c=P[f[:3]];ns[f]+=unit(np.cross(b-a,c-a))
 normals={l:[unit(ns[v])for v in f]for l,f in enumerate(fs)}
 t.mesh('Lino tendido',tejido,pts,fs,tier=2,twosided=True,smooth=normals,uv={i:[uv[j]for j in f]for i,f in enumerate(fs)})
 # Punto de costura y presilla que engancha en la espiga. Centrada en el pasador real de cada P3D.
 aro(t,'Presilla',tejido,(x,y,z-.007),(0,1,0),.02,.004,14,5,1)
 for n in range(0,N):
  a=P[-N-1+n];b=P[-N+n]
  t.rod('Ribete',tejido,a,b,.0027,6,tier=1)
def tubos(t):
 x,y=7.49,.8
 registro(t,6.731,.80,.187,s=.628)
 for z in (1.505,2.468,3.049):
  torno(t,'Collar de humo','iron',x,y,z,[(.17,0),(.194,.016),(.194,.067),(.17,.072)],22)
 t.rod('Tubo de humos','black',(x,y,1.175),(x,y,3.236),.167,26,tier=4)
 t.rod('Tubo físico','iron',(x,y,1.175),(x,y,3.236),.167,12,visible=False,solid=True)
 for z in (1.141,1.289):t.box('Borde del cestillo','iron',(6.696,.8,z),(.028,1.024,.036),tier=2)
 for y0 in np.linspace(.313,1.293,12):t.rod('Varilla de la cesta','iron',(6.704,y0,1.131),(6.704,y0,1.293),.008,8,tier=2)
 for z,w in ((4.44,1.),(5.921,.904),(6.066,.965)):
  tabla(t,'Imposta de chimenea','brick',(x,y,z),(w,w-.072,.137),.034,tier=3)
 torno(t,'Salida vitrificada','brick',x,y,6.113,[(.32,0),(.30,.122),(.261,.177),(.249,.407),(.286,.436),(.286,.489),(.197,.489),(.197,.11)],24,tier=4)
 t.rod('Boca','black',(x,y,6.153),(x,y,6.302),.211,22,tier=4)
 for dx in [-.222,.222]:t.rod('Soporte de capucha','iron',(x+dx,y,6.592),(x+dx,y,6.857),.018,10,tier=3)
 torno(t,'Capucha de cinc','iron',x,y,6.815,[(.401,0),(.41,.036),(.058,.223)],24,tier=4,cerrar=True)
 t.rod('Cierre físico del tiro','brick',(x,y,6.071),(x,y,6.793),.257,10,solid=True,visible=False)
def detalle(t):
 paso(t,'Vestuario','x',-3.12,.05,1.95,2.43,'paint',-1)
 paso(t,'Tendedero','x',3.15,-2.75,-1.25,2.42,'oak',1)
 paso(t,'Lavado','y',2.93,-1.89,-.62,2.21,'plank',1)
 paso(t,'Vapor','x',-.3,3.35,4.60,2.18,'oak',1)
 p=t.prop
 for x,y,a in ((-4.995,2.648,0),(-5.544,-2.574,180),(.663,2.671,0)):
  p('long_bench',x,y,0,a)
 for j,(x,y,z,s,short,xx)in enumerate([(-4.11,2.995,1.23,-1,False,[-.647,.334]),(-4.6,-2.976,1.414,1,True,[-.346,.345]),(-.552,3.004,1.45,-1,True,[.195])]):
  p('wall_hanger_short'if short else'wall_hanger',x,y,z,0 if s==1 else 180)
  for n,a in enumerate(xx):paño(t,x+a*s,y+s*(.036 if short else .042),z+(.382 if short else .612),s,j*2+n)
 for x in (5.352,6.999):
  p('sink',x,-2.807,.543,180)
  t.rod('Desagüe','iron',(x,-2.935,.018),(x,-2.935,.661),.026,14,tier=2)
  p('bucket',x,-2.686,0,31)
 # Banco de dos alturas con apoyo real bajo el nivel superior.
 t.box('Bancada de vapor','plank',(5.441,2.656,.218),(2.903,.539,.436),solid=True,walk=True)
 p('long_bench',5.441,2.656,.436)
 h=p('long_bench',5.441,2.04,0)
 p('bucket',4.368,2.035,h,-14)
 p('plasticbucket',5.734,1.421,0,-36)
 p('bucket',7.434,-1.241,0,-26)
 tubos(t)
