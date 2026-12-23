from cerrajeria_v import *
from pigmentos_v import citrico
import random
rng=random.Random(231222)
def local(name,scale):return (pathwin('blt_once_pe01/'+name+'_co.paa'),'',scale)
arcilla=local('maceta',.52);cascara=None
foliar=(pathwin('dz/gear/cultivation/data/pepper_plant_co.paa'),'',.24)
tierra=(pathwin('dz/structures_bliss/underground/terrain/data/en_soil_co.paa'),'',1.43)
ramo=(pathwin('dz/plants_bliss/bush/data/b_sambucusnigra_leaves_ca.paa'),'',1.)
mata=(pathwin('dz/gear/cultivation/data/pepper_plant_4_ca.paa'),'',1.)
brotes=[];limones=[];camas=[];leños=[]
CORTEZA=(pathwin('dz/plants_bliss/tree/data/t_malusdomestica_3s_trunk_co.paa'),'',.9)
def madera(t,n,curva,perfil,lados,lev):
 # Un tubo de sección variable, sin separar las caras en la rodilla ni en el codo.
 v=A(curva);dirs=np.diff(v,axis=0);dirs=dirs/np.linalg.norm(dirs,axis=1)[:,None]
 paso=np.concatenate(([0.],np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))))/.84
 e=np.eye(3)[np.argmin(abs(dirs[0]))]
 vs=[];nv=[];fs=[];uv={};sm={}
 for j,p in enumerate(v):
  d=unit(dirs[max(0,j-1)]+dirs[min(len(dirs)-1,j)])
  e=unit(e-d*np.dot(d,e));f=np.cross(d,e)
  for i in range(lados):
   a=tau*i/lados
   u=cos(a)*e+sin(a)*f;nv.append(u)
   vs.append(p+perfil[j]*(1+.045*cos(3*a+j*.61))*u)
 for j in range(len(curva)-1):
  for i in range(lados):
   a=j*lados+i;b=j*lados+(i+1)%lados
   c=[a,b,b+lados,a+lados]
   sm[len(fs)]=[nv[g]for g in c]
   uv[len(fs)]=[(X/lados*.407+.433,-paso[Y])for X,Y in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
   fs.append(c)
 if n!='Brote':fs.append(list(range(len(vs)-lados,len(vs))))
 t.mesh(n,CORTEZA,vs,fs,tier=lev,smooth=sm,uv=uv)
def arboles(t):
 for n,a,b,c in leños:
  if n=='Cepa':
   u=(b-a);w=(c-b)
   madera(t,n,[a-.049*unit(u),a+u*.211,b-.167*u,b+.134*w,c+.036*unit(w)],[.083,.062,.047,.045,.036],9,4)
  else:
   e=A([.023*sin(5*b[0]),.037*cos(6*b[1]),.033*sin(2*b[0]+b[1])])
   madera(t,n,[a-.012*unit(b-a),b+e,c+.01*unit(c-b)],[.030,.0185,.0085],6,2)
 for a,b in brotes:madera(t,'Brote',[a-.005*unit(b-a),b],[.009,.003],4,2)
def ajustar(m):
 fuera='Hoja plegada|Bastidor|Pletina|Gozne|Caldera|Placa del tiro|Cierre del hogar|Rejilla|Imposta|Boca negra|Banco|Pata|Repisa|Tiesto torneado|Semillero de tierra|Plantón|Follaje de cítricos|Restos de cultivo|Sustrato|Limón|Mango de fresno|Espiga|Paleta'.split('|')
 fuera+=['Pie de cítrico','Tronco inclinado','Rama vieja','Ramilla','Brote']
 for n,mat,v,f,l,c,r,b in m.parts:
  if n in ('Pie de cítrico','Rama vieja'):
   a=v[:len(v)//2].mean(0);elbow=v[len(v)//2:].mean(0)
  if n in ('Tronco inclinado','Ramilla'):
   end=v[len(v)//2:].mean(0)
   assert np.linalg.norm(v[:len(v)//2].mean(0)-elbow)<1.e-6
   leños.append(('Cepa' if n=='Tronco inclinado'else 'Renuevo',a,elbow,end))
  if n=='Brote':brotes.append([v[:4].mean(0),v[4:].mean(0)])
  if n=='Limón':limones.append((v[24:32].mean(0),float(np.ptp(v[24:32,0]))*.5))
  if n=='Sustrato':camas.append(bounds(v))
  if n=='Chimenea':
   v[v[:,2]>8,2]=7.63
 m.parts[:]=[p for p in m.parts if p[0]not in fuera]
 assert (len(limones),len(brotes),len(camas))==(32,160,5)
def suaves(pts,faces):
 V=A(pts);N=np.zeros_like(V)
 for f in faces:
  a,b,c=V[f[:3]];N[f]+=unit(np.cross(b-a,c-a))
 return {i:[unit(N[j]) for j in f]for i,f in enumerate(faces)}
def rama(t,p,dr,w,doble=True,hoja=False,uv0=0,tier=2):
 # En lugar del plano: dos alas alabeadas que se doblan en el nervio central.
 v=unit(np.cross(dr,[0.,0.,1.]))*w
 z=unit(np.cross(v,dr))
 if not hoja:
  a=.85*sin(p[0]*15+p[1]*4+dr[2]*6)
  v=cos(a)*v+sin(a)*w*z;z=unit(np.cross(v,dr))
 pts=[p+dr*d+v*x+z*w*(.23*sin(d*pi)-.11*abs(x)-d*d*.12)for d in (0.,.47,1.)for x in (-1,0,1)]
 if hoja:
  # Ajustar la raíz al pie del tallo del cuadrante exacto de la textura.
  mid=(.123,.362,.631,.875)[uv0]
  bot,top=(.473,.014) if uv0<2 else (.971,.523)
  uv=[(u,v)for v in (bot,(bot+top)*.5,top)for u in (uv0*.25+.003,mid,(uv0+1)*.25-.003)]
 else:
  # Dos brotes de saúco del atlas. El arranque del nervio central nace en la rama.
  rows=[(11,83,147,211),(12,85,183,109),(13,87,176,3)] if uv0==0 else [(316,401,470,465),(316,406,470,290),(318,403,471,97)]
  uv=[(u/475,v/475) for l,m,r,v in rows for u in (l,m,r)]
 fs=[[i,i+1,i+4,i+3]for i in (0,1,3,4)]
 t.mesh('Mata del bancal'if hoja else 'Ramaje joven',mata if hoja else ramo,pts,fs,tier=tier,twosided=doble,smooth=suaves(pts,fs),uv={i:[uv[j]for j in f]for i,f in enumerate(fs)})
def hoja(t,p,dr,w,tier=1):
 a=unit(np.cross(dr,[0,0,1.]));n=unit(np.cross(a,dr));P=[p]
 for d,h in ((.27,.82),(.61,1.),(.83,.56)):
  for k in (-1,0,1):P.append(p+d*dr+w*(k*h*a+n*(sin(pi*d)*.66-.22*abs(k))))
 P.append(p+dr)
 fs=[[0,1,2],[0,2,3]]+[[i,i+3,i+4,i+1]for i in (1,2,4,5)]+[[7,10,8],[8,10,9]]
 # El nervio y la punta se sitúan dentro del contorno real de la hoja de la primera columna.
 uv=[(.261,.153)]+[(m+w0*l,z)for m,w0,z in [(.268,.077,.247),(.262,.073,.359),(.262,.045,.449)] for l in (-1,0,1)]+[(.259,.535)]
 t.mesh('Hoja lanceolada',foliar,P,fs,tier=tier,twosided=True,smooth=suaves(P,fs),uv={i:[uv[j]for j in f]for i,f in enumerate(fs)})
def limon(t,p,r,origen):
 # Perfiles de 5, 10 y 20 lados. Las coronas densas están en la parte visible y se aligeran hacia los polos.
 pts=[];sm={};fs=[];uv={}
 r=r*rng.uniform(1.03,1.15)
 prof=[(.047,-1.23,5),(.168,-1.146,10),(.48,-.996,20),(.788,-.732,20),(.968,-.362,20),(1,.076,20),(.872,.56,20),(.581,.961,20),(.297,1.101,10),(.077,1.145,5)]
 nn=[];cintas=[];zeta=.57*sin(17*p[0]+p[1]);inicio=.047*sin(12*p[0])
 for j,(q,h,m)in enumerate(prof):
  cinta=[]
  for i in range(m):
   a=tau*i/m+zeta;dr=q*(1+.024*sin(3*a+j*.24))
   cinta.append(len(pts))
   pts.append(p+r*A([dr*cos(a)+.045*h,dr*sin(a),h]))
   nn.append(unit(A([q*cos(a),q*sin(a),h*.80])))
  cintas.append(cinta)
 def unir(items):
  f=[];st=[]
  for j,i in items:
   m=prof[j][2]
   f.append(cintas[j][i%m]);st.append((i/m+inicio,.093+.846*j/(len(prof)-1)))
  sm[len(fs)]=[nn[h]for h in f];uv[len(fs)]=st;fs.append(f)
 for j,(prev,nxt)in enumerate(zip(cintas,cintas[1:])):
  k=j+1
  for i in range(min(len(prev),len(nxt))):
   if len(prev)==len(nxt):unir([(j,i),(j,i+1),(k,i+1),(k,i)])
   elif len(prev)<len(nxt):
    unir([(j,i),(j,i+1),(k,2*i+1)])
    unir([(j,i),(k,2*i+1),(k,2*i)])
    unir([(j,i+1),(k,2*i+2),(k,2*i+1)])
   else:
    unir([(k,i+1),(k,i),(j,2*i+1)])
    unir([(k,i),(j,2*i),(j,2*i+1)])
    unir([(k,i+1),(j,2*i+1),(j,2*i+2)])
 for l in (cintas[0][::-1],cintas[-1]):
  uv[len(fs)]=[(.47+.018*cos(a*tau/5),(.095 if l[0]<10 else .928)+.017*sin(a*tau/5))for a in range(5)]
  sm[len(fs)]=[nn[i]for i in l];fs.append(l)
 t.mesh('Limón maduro',cascara,pts,fs,smooth=sm,uv=uv,tier=2)
 t.rod('Pedúnculo','oak',p+[0,0,r*.98],origen,.0035,6,tier=1)
 for z in range(5):
  ang=z*tau/5+.84;u=A([cos(ang),sin(ang),0]);v=A([-sin(ang),cos(ang),0])
  verts=[p+r*A(q) for q in ([0,0,1.173],u*.18-v*.104+[0,0,1.17],u*.39+[0,0,1.075],u*.18+v*.104+[0,0,1.17])]
  t.mesh('Cáliz','green',verts,[[0,1,2,3]],tier=1)
def plantacion(t):
 arboles(t)
 for j,(a,b)in enumerate(brotes):
  for i in range(1+(j%2==0)):
   offs=rng.uniform(-1.32,1.32)+i*2.88;seed=a+(b-a)*(.62+i*.32)
   theta=math.atan2((b-a)[1],(b-a)[0])+offs
   rumbo=A([cos(theta),sin(theta),rng.uniform(-.51,1.12)])*rng.uniform(.413,.604)
   rama(t,seed,rumbo,rng.uniform(.167,.227),uv0=(i+j)%2)
  for i in (0,3):
   a0=rng.random()*1.34+i*2.39
   hoja(t,a+(b-a)*(.13+i*.26),A([cos(a0),sin(a0),rng.uniform(-.88,.75)])*rng.uniform(.11,.185),rng.uniform(.023,.043))
 # Colgar los frutos de las ramillas laterales, fuera de la horquilla gruesa.
 centros=[]
 for j,(p,r)in enumerate(limones):
  a,b=min(brotes,key=lambda q:np.linalg.norm(q[0]-p))
  assert np.linalg.norm(a-p)<.062
  q=a+(b-a)*(.44+.26*((j*.618)%1))
  c=q+unit(b-a)*.021-[0,0,.078+r*.81]
  limon(t,c,r,q);centros.append(c)
 t.datos.append(dict(frutos=centros))
 for (x,y,z),(X,Y,Z)in camas:
  ni=int((X-x)*5.5);nj=7
  def surf(x,y):return .526+sin(7*x+y)*.012+cos(21*y+x)*.016
  coords=[]
  for i,u in enumerate(np.linspace(x,X,ni+1)):
   for j,v in enumerate(np.linspace(y,Y,nj+1)):
    edge=i in (0,ni)or j in (0,nj)
    h=.478 if edge else surf(u,v)+rng.uniform(-.012,.013)
    coords.append((u,v,h))
  fs=[]
  for i in range(ni):
   for j in range(nj):
    l=i*(nj+1)+j;fs.append([l,l+nj+1,l+nj+2,l+1])
  t.mesh('Humus de bancal',tierra,coords,fs,tier=4,smooth=suaves(coords,fs))
  for i in range(int((X-x)*7)):
   u=rng.uniform(x+.115,X-.115);v=rng.uniform(y+.105,Y-.105)
   z=surf(u,v)-.045
   for a in range(1+i%2):
    th=i*1.52+a*1.57;h=rng.uniform(.143,.369)
    rama(t,A([u,v,z]),A([cos(th)*h*.33,sin(th)*h*.33,h]),h*.39,hoja=True,uv0=i%4,tier=1)
def plantones(t):
 h=t.prop('workbench_dz',9.27,3.98,0,tier=4)
 assert abs(h-.95)<.0002
 datos=[]
 for i in range(11):
  x=8.27+.395*(i%6)+rng.uniform(-.041,.048)
  y=(3.713 if i<6 else 4.262)+rng.uniform(-.042,.042)
  r=rng.uniform(.09,.139);H=r*rng.uniform(1.38,1.67)
  prof=[(.6*r,0),(.66*r,.011),(.67*r,.032),(.92*r,.745*H),(.995*r,.78*H),(r,.965*H),(.974*r,H),(.89*r,H),(.853*r,H-.007),(.548*r,.026),(.49*r,.019)]
  torno(t,'Barro cocido',arcilla,x,y,h,prof,24,cerrar=True)
  lleno=i not in (0,3,7,9)
  if lleno:
   T=H*rng.uniform(.773,.872)
   torno(t,'Tierra de tiesto',tierra,x,y,h,[(r*.66,T-.038),(r*.827,T-.004),(r*.62,T+.005),(r*.33,T+.008)],18,cerrar=True,ondular=lambda j,a:(0,.0036*sin(3*a+i)))
   p=A([x,y,h+T]);D=p+A([.013*sin(i),.021*cos(i),rng.uniform(.074,.21)])
   t.rod('Tallo','paint',p,D,.0038,6,.002,tier=2)
   for j in range(8):
    a0=i*9+j*2.39
    hoja(t,p+(D-p)*(.11+j*.125),A([cos(a0),sin(a0),.16+j*.156])*rng.uniform(.057,.111),rng.uniform(.019,.032),2)
  datos.append(dict(x=x,y=y,r=r,base=h,fondo=h+.019,sustrato=lleno))
 t.datos.append(dict(macetas=datos))
 for x,y,a in ((8.25,3.989,.085),(9.39,4.047,-.093)):
  v=A([cos(a),sin(a),0]);u=A([-sin(a),cos(a),0]);o=A([x,y,h+.023])
  t.rod('Mango de fresno','oak',o,o+v*.17,.023,12,.015,tier=1)
  t.rod('Espiga','iron',o+v*.17,o+v*.255-[0,0,.011],.008,10,tier=1)
  pts=[o+v*s+u*e+[0,0,b]for s,e,b in ((.245,-.033,-.006),(.245,0,-.013),(.245,.033,-.006),(.337,-.05,-.005),(.337,0,-.022),(.337,.05,-.005),(.465,0,-.014))]
  t.mesh('Paleta cóncava','steel',pts,[[0,3,4,1],[1,4,5,2],[3,6,4],[4,6,5]],tier=2,twosided=True)
def detalle(t):
 for s,xx,w in [(-1,-4,1.20),(1,4,1.15)]:
  y=s*5.34
  paso(t,'Puerta de jardín'if s<0 else 'Acceso de viveristas','x',y,xx-w,xx+w,2.60,'vidrio',s)
  puntos=[(xx+w*cos(i*pi/15),y,2.61+.36*sin(i*pi/15))for i in range(16)]
  t.mesh('Montante en abanico','glass',puntos,[list(range(16))],twosided=True)
  for i in (2,4,6,9,11,13):t.rod('Radio del tragaluz','green',(xx,y,2.62),puntos[i],.015,7,tier=3)
 registro(t,9,0,0)
 t.box('Caldera física','iron',(8.942,0,.737),(.126,1.123,1.235),visible=False,solid=True)
 for z,over in [(3.88,.08),(7.52,.045),(7.657,.076)]:
  tabla(t,'Imposta de chimenea','brick',(10.575,0,z),(1.11+2*over,1.16+2*over,.143),.039,solid=z>7.6)
 torno(t,'Corona de chimenea','brick',10.575,0,7.701,[(.556,0),(.552,.12),(.475,.23),(.45,.534),(.49,.562),(.49,.707),(.465,.76),(.35,.76),(.34,.055)],26,tier=4)
 t.rod('Boca hollinada','black',(10.575,0,7.743),(10.575,0,7.789),.37,24,tier=4)
 t.rod('Tiro físico','brick',(10.575,0,7.72),(10.575,0,8.448),.458,12,visible=False,solid=True)
 global cascara
 cascara=citrico(t)
 plantacion(t);plantones(t)
 # No alternar el material de ramillas y hojas cientos de veces. No mover los paños de vidrio.
 follaje={v[0].lower():i for i,v in enumerate([ramo,foliar,mata])}
 for l in t.vis:
  indices=[i for i,q in enumerate(l.faces)if q.texture.lower()in follaje]
  grupo=sorted([l.faces[i]for i in indices],key=lambda q:follaje[q.texture.lower()])
  for q,i in zip(grupo,indices):l.faces[i]=q
