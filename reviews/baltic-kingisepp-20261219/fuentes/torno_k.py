"""Torno de caras vistas. Sin tapas enterradas ni tubos solapados entre espiras."""
from forma_k import *
def reel(f,r=.646,con_cable=True):
 m=f.m
 h=r+.009;a=r*.663
 n=(40 if r>.6 else 32)if m.lod==1 else 14 if m.lod==2 else 10
 R=r*(.813 if con_cable else .43)
 def rueda(r,y,t):return [r*cos(t),y,h+r*sin(t)]
 def aro(y,r,Y,R,t,cara=0):
  for j in range(n):
   z=(j*2*pi)/n;Z=((j+1)*2*pi)/n
   pts=[rueda(r,y,z),rueda(r,y,Z),rueda(R,Y,Z),rueda(R,Y,z)]
   u=f.p(pts);e=cara*f.v if cara else f.u*cos(z)+UP*sin(z)
   uv=None
   if t=='devanado':
    v=(y+a)/.256;w=(Y+a)/.256
    co=np.array([j,j+1,j+1,j])*4/n
    uv=np.stack([co,np.array([v,v,w,w])+.052*co/4],axis=1)
   m.face(u,t,e,uv)
   if t=='maderaK'and cara:
    g,k,p,q=m.faces[-1];assert k=='tablon'
    # Las vetas atraviesan el disco por completo, nunca convergen en triángulo.
    q[:,0]=(p-f.o)@f.u/3.26+.453+.328*r
    q[:,1]=-p[:,2]/3.91+.561
 if con_cable and m.lod<=2:aro(-a,R,a,R,'devanado')
 else:aro(-a,R,a,R,'grafitoK'if con_cable else 'maderaK')
 for s in (-1,1):
  y=(a+.098)*s
  if m.lod>=2:
   f.tube((0,s*a,h),(0,y,h),r,'maderaK',n)
   if m.lod==2:f.circle(0,h,r*.242,y+.005*s,'hierroK',10,s)
   continue
  aro(s*a,R*.976,s*a,r,'maderaK',-s)
  aro(s*a,r,y-.012*s,r,'colaK')
  if m.lod==1:aro(y-.012*s,r,y,r-.012,'maderaK',s)
  else:aro(y-.012*s,r,y,r-.012,'colaK',s)
  aro(y,r-.012,y,r*.267,'maderaK',s)
  if m.lod<=2:
   g=y+.016*s
   aro(y,r*.292,g,r*.292,'aceroK')
   aro(g,r*.292,g,r*.118,'aceroK',s)
   f.circle(0,h,r*.122,g-.001*s,'grafitoK',16,s)
  else:f.circle(0,h,r*.272,y,'hierroK',10,s)
 f.box(-r*.874,r*.874,-a-.096,a+.096,0.,h+r*.83,None,'wood',True)
 if m.lod==1:
  for t0 in np.arange(6)*pi/3:
   x=.234*r*sin(t0);z=h+.234*r*cos(t0)
   f.tube((x,-a-.112,z),(x,-a-.139,z),.023,'cobreK',6,close=False)
   f.circle(x,z,.023,-a-.139,'cobreK',6)
  rastro(f,.0,h+r*.444,-a-.102,r*.91,r*.39,'estiba')
  if con_cable and r>.64:
   # Un extremo que se ha soltado del carrete cae dentro de su calzo.
   puntos=[((R+.011)*cos(t),-.217+t*.006,h+(R+.011)*sin(t))for t in np.linspace(.92,-.13,9)]
   for t in np.linspace(.1,1.,10):
    ca=np.array(puntos[8]);cb=np.array([R+.011,-.216,.054]);cc=np.array([R+.071,-.329,.022]);cd=np.array([R+.124,-.419,.013])
    puntos.append(ca*(1-t)**3+3*cb*t*(1-t)**2+3*cc*t*t*(1-t)+cd*t**3)
   arco_tubo(f,puntos,.0125,'grafitoK',6)
  for s in (-1,1):
   x=s*r*.578
   f.section([(x-.091,.0),(x+.091,.0),(x+.076*s,r*.192),(x-.038*s,r*.151)]if s==1 else[(x-.091,0.),(x+.091,0.),(x+.038,r*.151),(x-.076,r*.192)],-a-.14,a+.141,'colaK','wood')
 sombra(f,.0,0,.005,r*2.35,a*3.48)
def tambor(f,c='verdeK'):
 m=f.m
 if m.lod>1:
  n=14 if m.lod==2 else 9
  f.tube((0,0,.002),(0,0,.903),.303,c,n)
  if m.lod==2:
   for z in (.016,.29,.61,.867):f.tube((0,0,z),(0,0,z+.032),.315,'cobreK',n,close=False)
  return
 n=24
 llanta='cobreK'
 # Radio variable, dobladillo rebordeado y hundimiento de la tapa.
 rz=[(.29,.004,llanta),(.31,.011,llanta),(.31,.025,llanta),(.302,.034,c)]
 if m.lod<=2:
  for z in (.283,.609):
   rz.extend([(.302,z-.018,c),(.313,z-.007,c),(.316,z+.007,llanta),(.314,z+.017,c),(.302,z+.031,c)])
 rz.extend([(.302,.866,c),(.31,.883,llanta),(.31,.906,llanta),(.294,.912,c),(.289,.893,c)])
 def v(r,z,a):return [cos(a)*r,sin(a)*r,z]
 for j in range(n):
  a,b=j*2*pi/n,(j+1)*2*pi/n
  for (r,z,mat),(R,Z,_)in pairwise(rz):
   xy=np.array([j,j+1,j+1,j])*(2*pi*.302)/(n*BANDA[mat][3])
   vs=f.p([v(r,z,a),v(r,z,b),v(R,Z,b),v(R,Z,a)])
   uv=banda_uv(mat,xy,np.array([1-z,1-z,1-Z,1-Z]))
   m.face(vs,mat,None,uv)
  top=np.array([[.0,.0,.893],v(.289,.893,a),v(.289,.893,b)])
  m.face(f.p(top),c,UP,banda_uv(c,top[:,0]*.321+.44,.5+top[:,1]*1.32))
 f.box(-.246,.246,-.246,.246,.0,.91,None,'metalplate',True)
 if m.lod<=2:
  f.tube((.014,.194,.893),(.014,.194,.926),.052,'aceroK',12)
  if m.lod==1:
   f.tube((.014,.194,.925),(.014,.194,.941),.034,'grafitoK',6)
   f.tube((-.102,-.166,.89),(-.102,-.166,.905),.024,'aceroK',8)
