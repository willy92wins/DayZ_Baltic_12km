from oficio_v import *

def arco(t,n,k,centro,frente,radio,alto,z0,fondo,N=16,**kw):
 # Panel macizo con remate de arco elíptico. Eje vertical = Z.
 a=A(centro,float);v=unit(A(frente,float));u=np.cross([0,0,1.],v);w=np.array([0,0,1.])
 xy=[(-radio,z0),(radio,z0)]+[(radio*cos(pi*i/N),alto*sin(pi*i/N))for i in range(N+1)]
 puntos=[a+x*u+z*w+d*v for d in (-fondo,0.)for x,z in xy]
 m=len(xy)
 pol=[list(reversed(range(m))),list(range(m,2*m))]
 for i in range(m):
  j=(i+1)%m;pol.append([i,j,j+m,i+m])
 t.mesh(n,k,puntos,pol,**kw)

def codo(t,n,key,nodos,r,M=16,grosor=.006,tier=3,**kw):
 # Barrido hueco para caños, grifería y canalones con pared en la boca.
 p=A(nodos,float);e=[unit(b-a)for a,b in zip(p,p[1:])]
 tang=[e[0]]+[unit(a+b)for a,b in zip(e,e[1:])]+[e[-1]]
 u=unit(np.cross(tang[0],[1,0,0] if abs(tang[0][0])<.9 else [0,1,0]))
 pts=[];ns=[];fs=[];uv={};sm={};L=[0]
 for j,v in enumerate(tang):
  if j:L.append(L[-1]+np.linalg.norm(p[j]-p[j-1]))
  w=unit(np.cross(v,u));u=np.cross(w,v)
  for R in [r,r-grosor]:
   for i in range(M):
    q=cos(i*tau/M)*u+sin(i*tau/M)*w;pts.append(p[j]+R*q);ns.append(q if R==r else -q)
 for j in range(len(p)):
  for i in range(M):
   a=2*M*j+i;b=2*M*j+(i+1)%M
   if j==0:fs.append([a,a+M,b+M,b])
   if j==len(p)-1:fs.append([a,b,b+M,a+M]);continue
   for d in (0,M):
    ind=[a+d,b+d,b+d+2*M,a+d+2*M];vals=[(r*tau*l/M,L[h]) for l,h in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
    if d:ind.reverse();vals.reverse()
    uv[len(fs)]=vals;sm[len(fs)]=[ns[i]for i in ind];fs.append(ind)
 t.mesh(n,key,pts,fs,tier=tier,smooth=sm,uv=uv,**kw)

def registro(t,x,y,z,F=(-1,0,0),s=1.,acabado='aged'):
 # Tapa de fundición con marco atornillado, junta negra, tirador de madera y cajón de ceniza.
 v=unit(A(F,float));u=np.cross([0,0,1.],v)
 def p(a,b,h):return A([x,y,z])+s*(a*u+b*v+[0,0,h])
 def eje(tag,mat,a,b,r,N=12,**kw):t.rod(tag,mat,p(*a),p(*b),s*r,N,tier=2,**kw)
 def esp(tag,mat,a,b,h,w,d,H,**kw):tabla(t,tag,mat,p(a,b,h),s*A([w,d,H]),.011*s,yaw=math.degrees(math.atan2(-u[1],u[0])),**kw)
 for R,H,z0,d,D,key in [(.57,.33,-.57,.048,.057,'rust'),(.49,.26,-.493,.062,.025,'black'),(.456,.23,-.464,.093,.041,acabado),(.39,.17,-.398,.115,.03,'coal'),(.36,.14,-.37,.124,.012,acabado)]:
  arco(t,'Puertecilla del hogar',key,p(0,d,1.05),v,R*s,H*s,z0*s,D*s,tier=3)
 for i in range(11):
  a=i*pi/10;h=1.05+.29*sin(a)
  eje('Tornillo del cerco','steel',(.53*cos(a),.045,h),(.53*cos(a),.063,h),.014,6)
 for i in [-1,1]:
  for h in (.53,.73,.93):eje('Perno','iron',(i*.533,.04,h),(i*.533,.068,h),.019,6)
 for h in (.71,1.04):
  eje('Pernio','iron',(-.459,.099,h-.079),(-.459,.099,h+.079),.031)
  esp('Fleje','iron',-.36,.133,h,.245,.023,.049,tier=2)
  eje('Remache','steel',(-.27,.14,h),(-.27,.154,h),.012,8)
 # Casquillo, palanca de hierro acodada y maneta torneada con virolas.
 eje('Eje del pestillo','aged',(.33,.096,.842),(.33,.197,.842),.035,18)
 eje('Casquillo de bronce','rust',(.33,.132,.842),(.33,.157,.842),.052,18)
 eje('Tuerca del cierre','coal',(.33,.191,.842),(.33,.215,.842),.032,6)
 eje('Tope del cierre','iron',(.33,.215,.842),(.33,.223,.842),.016,10)
 eje('Muelle de retenida','aged',(.368,.151,.772),(.388,.151,.91),.018,12)
 camino=[p(*q)for q in ((.33,.183,.842),(.28,.183,.863),(.236,.188,.912),(.205,.198,.988),(.197,.211,1.027),(.186,.224,1.042))]
 codo(t,'Brazo de palanca','aged',camino,.018*s,12,.006*s,tier=2)
 m1=camino[-1];m2=p(.092,.305,1.169)
 borde=m1
 for l,r,R,mat in [(0.113,.023,.023,'aged'),(.15,.024,.027,'rust'),(.27,.025,.025,'oak'),(.66,.026,.031,'oak'),(.835,.031,.034,'oak'),(.96,.034,.027,'oak'),(1.,.026,.018,'aged')]:
  c=m1+(m2-m1)*l
  t.rod('Puño del pestillo',mat,borde,c,r*s,14,R*s,tier=2)
  borde=c
 for j in range(5):
  lado=-.128+.056*j
  esp('Estriación fundida','aged',lado,.129,.905,.014,.013,.124-.016*abs(j-2),tier=2)
 esp('Cenicero','iron',0,.044,.27,.87,.10,.281,tier=3)
 esp('Compuerta','coal',0,.103,.27,.77,.033,.206,tier=3)
 for i in range(-4,5):esp('Toma de aire','iron',i*.077,.129,.277,.033,.025,.135,tier=2)
 for i in [-1,1]:eje('Pie de asa','steel',(i*.122,.12,.257),(i*.122,.204,.257),.013)
 eje('Asa','steel',(-.135,.204,.257),(.135,.204,.257),.014)
