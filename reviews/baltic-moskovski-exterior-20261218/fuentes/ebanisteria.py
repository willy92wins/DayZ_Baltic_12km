"""Herrajes de época, tableros y radiadores de fundición de la sala pública."""
from oficina import *
def servicio(f):
 m=f.m
 if m.lod!=1:
  f.box(-.985,.456,-.066,.022,.068,2.741,'roble')
  f.panel(-.894,.365,.106,2.626,-.071,'puerta',uv=rectuv('puerta'))
  f.box(-1.032,.507,-.087,.01,2.714,2.829,'marfil')
  return
 # Premarco, dos tapajuntas y vierteaguas. La pintura de la hoja sigue la
 # profundidad de los cuatro paneles. Mismas coordenadas del rótulo estampado.
 f.box(-.985,.456,-.063,.01,.071,2.741,[None,None,'roble','roble',None,'roble'])
 for x in (-.99,.362):
  madera(f,x,x+.106,-.128,-.052,.074,2.641)
 f.box(-.991,.469,-.124,-.054,2.626,2.754,['roble',None,'roble','roble',None,'roble'])
 f.box(-1.032,.51,-.161,.01,2.746,2.831,['marfil','marfil','marfil','marfil',None,'marfil'])
 def xs(u):return -.894+1.259*(u-5)/426
 def zs(v):return 2.626-2.520*(v-5)/818
 def tablero(x,X,z,H,y):
  uv=coords([[x,H],[X,H],[X,z],[x,z]])+[854,1220]
  f.panel(xs(x),xs(X),zs(H),zs(z),y,'puerta',uv=uv/2048)
 # Largueros y travesaños empaquetados en la textura de la puerta.
 for a,b in [(5,36),(201,229),(394,431)]:tablero(a,b,5,823,-.096)
 for x in (36,229):
  for a,b in [(5,44),(396,429),(781,823)]:tablero(x,x+165,a,b,-.096)
  for y in (44,429):
   def aro(d,prof):
    uv=coords([[x+d,y+352-d],[x+165-d,y+352-d],[x+165-d,y+d],[x+d,y+d]])
    p=coords([[xs(u),prof,zs(v)]for u,v in uv])
    return p,(uv+[854,1220])/2048
   p,uv=aro(0,-.096);q,v=aro(18,-.071)
   for i in range(4):
    j=(i+1)%4
    f.face([p[i],p[j],q[j],q[i]],'puerta',-1,[uv[i],uv[j],v[j],v[i]])
   f.face(q,'puerta',-1,v)
 # La placa original ocupa un plano único que salva el montante central.
 f.box(xs(78),xs(358),-.115,-.092,zs(265),zs(177),['bronce','bronce',None,'bronce',None,'bronce'])
 tablero(78,358,177,265,-.115)
 # Escudo de latón y pomo con vástago. Taladros cerrados por el propio cuerpo.
 f.box(.213,.342,-.112,-.084,1.051,1.321,['bronce','bronce','bronce','bronce',None,'bronce'])
 f.tube([.277,-.111,1.217],[.277,-.162,1.217],.031,'hierro',7,.026,False)
 f.tube([.277,-.158,1.217],[.277,-.191,1.217],.051,'bronce',9,.054,False)
 f.tube([.277,-.191,1.217],[.277,-.207,1.217],.054,'bronce',9,.031,False)
 f.circle(.277,1.217,.031,-.207,'bronce',9)
 f.circle(.276,1.107,.018,-.113,'carbon',6)
 for z in (.361,2.29):
  f.tube([-.882,-.117,z],[-.882,-.117,z+.163],.022,'bronce',6,close=False)
 # Tablones clavados a los cercos, con dirección de veta longitudinal.
 for i,(l,r) in enumerate([(1.833,1.435),(.761,.839)]):
  a=-.993;b=.475;v=unit([b-a,0.,r-l]);u=cross(v,V)*(.066 if i else .079)
  c=coords([a,-.177,l]);d=coords([b,-.177,r])
  ring=coords([c-u,d-u,d+u,c+u])
  f.m.prism(f.p(ring),f.v*.053,[None,'madera','madera','madera','madera','madera'])
  f.face(ring,'madera',-1,coords([[.192,1288],[.777,1288],[.777,1248],[.192,1248]])/A([1,2048])+[i*.179,-i*.027])
  for x in (-.927,.404):
   z=l+(r-l)*(x-a)/(b-a)
   f.circle(x,z,.014,-.1785,'hierro',6)
def reposabrazos(f,x):
 # Banda de fundición continua desde el respaldo al pie. Radio de la curva 78 mm.
 m=f.m
 perfil=[(.224,.646),(.068,.622),(-.057,.623),(-.172,.658),(-.227,.655),(-.269,.633),(-.291,.59),(-.285,.539),(-.242,.433)]
 q=coords(perfil)
 d=np.gradient(q,axis=0)
 n=coords([-d[:,1],d[:,0]]).T/np.linalg.norm(d,axis=1)[:,None]
 l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 for j in range(len(perfil)-1):
  for i in range(4):
   a,b=[(1,1),(1,-1),(-1,-1),(-1,1)][i]
   c,h=[(1,1),(1,-1),(-1,-1),(-1,1)][(i+1)%4]
   def punto(k,a,b):return [x+.028*a,*(q[k]+.023*b*n[k])]
   p=coords([punto(j,a,b),punto(j+1,a,b),punto(j+1,c,h),punto(j,c,h)])
   centro=[x,*q[j]]
   # Las dovelas de los cantos son planas. Las laterales están en el mismo plano.
   uv=coords([[l[j],.391],[l[j+1],.391],[l[j+1],.411],[l[j],.411]])+[.049*x,.003*i]
   m.face(f.p(p),'hierro',f.p(p[:1])[0]-f.pt(*centro),uv)
def asiento(f,w=2.69):
 m=f.m;l=m.lod
 a=w*.5
 if l<=2:
  for x in (-a+.103,a-.103):
   f.box(x-.035,x+.035,-.284,.217,.364,.417,[None,None,'hierro','hierro','hierro','hierro'])
   f.beam([x,.129,.179],[x,.268,.935],.053,.085,'hierro',ends=False)
   f.beam([x,-.285,.009],[x,-.159,.385],.062,.081,'hierro',ends=False)
   f.beam([x,.20,.009],[x,.099,.385],.062,.081,'hierro',ends=False)
   if l==1:
    f.box(x-.043,x+.043,-.313,-.202,0.,.041,[None,'hierro','hierro','hierro','hierro','hierro'])
    f.box(x-.043,x+.043,.167,.255,0.,.041,[None,'hierro','hierro','hierro','hierro','hierro'])
    reposabrazos(f,x)
 if l==1:
  # Conservar las pequeñas luces entre tablillas y el perfil de las testas.
  for i in range(5):
   v=-.263+i*.098
   z=.416-.014*sin(pi*.25*i)
   f.box(-a+.02,a-.02,v,v+.087,z,z+.041,[None,'roble','roble','roble','roble','roble'],seed=w*.27+i*.217)
  for i in range(6):
   z=.476+i*.079;v=.131+i*.0148
   f.box(.001-a,a-.01,v,v+.045,z,z+.066,'roble',seed=w*.724-i*.382)
  f.box(-a+.038,a-.038,-.243,.236,.028,.44,None,'wood',True)
  f.box(-a+.038,a-.038,.143,.27,.437,.917,None,'wood',True)
 else:
  f.box(-a,a,-.27,.20,.401,.459,'roble')
  f.box(-a,a,.151,.22,.461,.931,'roble')
def radiador(f,x):
 f.box(x-.693,x+.693,-.204,-.052,.211,.824,None,'castiron')
 # Colectores con retorno a pared, pasamuros y purgador.
 for z in (.273,.753):
  f.tube([x-.876,-.113,z],[x+.781,-.113,z],.042,'hierro',6,close=False)
  f.tube([x-.872,-.113,z],[x-.872,.015,z],.034,'pino',6,close=False)
  f.tube([x-.872,-.072,z],[x-.872,.004,z],.042,'hierro',6,.074,False)
  f.tube([x+.757,-.113,z],[x+.808,-.113,z],.047,'bronce',6,.04,False)
  f.tube([x+.808,-.113,z],[x+.822,-.113,z],.04,'hierro',6,.004,False)
 for j,u in enumerate(np.linspace(x-.654,x+.654,11)):
  # Aletas de perfil redondeado, con UV continuas entre las cinco caras curvas.
  reg=coords([[-.038,-.051],[-.046,-.171],[-.027,-.20],[.027,-.20],[.046,-.171],[.038,-.051]])
  d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(reg,axis=0),axis=1))]
  def p(i,z):return [u+reg[i,0],reg[i,1],z]
  def uv(i,z):return [z/1.76+.073*x+.139*j,.279+d[i]*.169+.018*sin(u*7.31)]
  for i in range(len(reg)-1):
   k=i+1
   f.face([p(i,.211),p(k,.211),p(k,.81),p(i,.81)],'pino',0,
     [uv(i,.211),uv(k,.211),uv(k,.81),uv(i,.81)])
  for inds in [(0,1,4,5),(1,2,3,4)]:
   f.m.face(f.p([p(k,.81)for k in inds]),'pino',Z,[[.13*u+reg[k,1]*.408,.303+.167*reg[k,0]]for k in inds])
 for a in (x-.586,x+.57):f.box(a-.035,a+.035,-.171,-.074,.076,.279,[None,None,'hierro','hierro','hierro','hierro'])
 f.tube([x+.784,-.113,.772],[x+.784,-.113,.878],.024,'bronce',6,close=False)
 f.tube([x+.784,-.113,.861],[x+.784,-.113,.904],.062,'teja',7,.069,False)
 for z,r in [(.861,.062),(.904,.069)]:
  for i in range(7):
   ring=[(0,0)]+[(r*cos(2*pi*j/7),r*sin(2*pi*j/7)) for j in (i,i+1)]
   f.m.face(f.p([[x+.784+a,-.113+b,z]for a,b in ring]),'teja',Z if z>.89 else -Z,[[.628+a*.44,.968+.31*b]for a,b in ring])
