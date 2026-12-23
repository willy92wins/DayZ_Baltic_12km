from cerrajeria_v import *
def aro(t,n,k,centro,frente,R,r,M=20,N=6,tier=2):
 v=unit(A(frente,float));u=unit(np.cross(v,[0,0,1]if abs(v[2])<.9 else [1,0,0]));w=np.cross(v,u)
 pts=[];ns=[];fs=[];uv={};sm={}
 for i in range(M):
  a=tau*i/M;d=u*cos(a)+w*sin(a)
  for j in range(N):
   b=tau*j/N;q=cos(b)*d+sin(b)*v
   pts.append(centro+R*d+r*q);ns.append(q)
 for i in range(M):
  for j in range(N):
   f=[(x%M)*N+y%N for x,y in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
   sm[len(fs)]=[ns[a]for a in f]
   uv[len(fs)]=[(tau*R*x/M,tau*r*y/N)for x,y in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
   fs.append(f)
 t.mesh(n,k,pts,fs,tier=tier,smooth=sm,uv=uv)
def volante(t,P,normal,R=.088,mat='red',brazos=3):
 q=unit(A(normal,float));u=unit(np.cross(q,[0.,0.,1.]if abs(q[2])<.9 else [0.,1.,0.]));w=np.cross(q,u)
 P=A(P)
 aro(t,'Volante de llave',mat,P,q,R,R*.114,20,6)
 for i in range(brazos):
  a=i*tau/brazos+.35
  t.rod('Radio de válvula',mat,P,P+R*(cos(a)*u+sin(a)*w),R*.092,7,tier=2)
 t.rod('Eje de válvula','iron',P-q*.06,P+q*R*.18,R*.24,12,tier=2)
 t.rod('Tuerca de válvula','steel',P+q*R*.18,P+q*R*.24,R*.126,6,tier=2)
def manometro(t,P,normal,r=.128,peak=.33):
 q=unit(A(normal,float));u=unit(np.cross([0,0,1],q));v=np.cross(q,u);P=A(P,float)
 def p(a,R,off):return P+r*(cos(a)*u*R+sin(a)*v*R+q*off)
 t.rod('Caja de instrumento','black',P-q*r*.53,P,r,24,tier=2)
 t.rod('Esfera esmaltada','enamel',P-q*r*.01,P+q*r*.04,r*.929,28,tier=2)
 aro(t,'Bisel de acero','steel',P+q*r*.036,q,r*.93,r*.069,26,6)
 for i in range(31):
  a=pi*(1.202-1.397*i/30)
  t.span('Graduación','black'if i<25 else'red',p(a,.849,.051),p(a,.675 if i%5==0 else .785,.051),r*(.043 if i%5==0 else .021),r*.02,tier=1)
 ang=pi*(1.202-1.397*peak)
 t.span('Aguja','black',p(ang,-.175,.084),p(ang,.73,.084),r*.038,r*.025,tier=1)
 t.rod('Pivote','iron',P+q*r*.04,P+q*r*.105,r*.09,12,tier=1)
