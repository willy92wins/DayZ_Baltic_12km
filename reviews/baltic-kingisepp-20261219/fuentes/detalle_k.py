"""Anclaje de palés y continuidad de las ménsulas a pie de calle."""
from forma_k import *
def apoyar(m,nombre,editar,zreal):
 # Girar el palé y lo que hay encima como un solo objeto. La base apoya en el plano medido bajo los patines.
 x,y,z,a=m.sitios[nombre]
 f=Frame(m,(x,y,z),[cos(radians(a)),sin(radians(a)),0])
 pila=('faces','solids','shadows')
 pos={k:len(getattr(m,k))for k in pila}
 editar(f)
 p=f.p([[i,j,0.]for i in [-.55,0,.55]for j in (-.41,.41)])
 dh=np.array([zreal(m.k,X,Y)-z for X,Y,b in p])
 e=p[:,:2]-[x,y];a,b=np.linalg.lstsq(e,dh,rcond=None)[0]
 n=unit(np.array([-a,-b,1.]));h=unit(cross(n,U));r=np.stack([cross(h,n),h,n])
 assert np.linalg.det(r)>.99999 and n[2]>.99
 caida=(dh-e@[a,b]).min()-.007
 def mover(p):return (p-f.o)@r+f.o+[0,0,caida]
 q=mover(p+[.0,.0,.002])
 pie=(q[:,2]-np.array([zreal(m.k,X,Y)for X,Y,h in q]))
 assert pie.max()<-.001 and pie.min()>-.03,(nombre,pie)
 for k in pila:
  ar=getattr(m,k)
  for j in range(pos[k],len(ar)):
   g,v,p,uv=ar[j];ar[j]=(g,v,mover(p),uv)
def curvar(f,d):
 m=f.m
 if m.lod>1:return False
 # Dos cuartos de arco de radio 32 cm con una sola piel de tubo en la curva.
 a=np.linspace(0,pi/2,5)
 q=[(0.,-.32*(1-cos(u)),d+.04+.32*sin(u),cos(u),sin(u))for u in a]
 q=[(0.,0.,d-.21,1.,0.)]+q+[(0.,-.90-.29*sin(u),d+.07+.29*cos(u),-sin(u),cos(u))for u in a]+[(0.,-1.19,d+.02,-1.,0.)]
 def p(s,t):
  x,y,z,ny,nz=s
  return [x+.059*cos(t),y+.059*ny*sin(t),z+.059*nz*sin(t)]
 for A,B in pairwise(q):
  for j in range(9):
   t,T=(j*2*pi/9,(j+1)*2*pi/9)
   s=.5*(t+T)
   v=f.u*cos(s)+sin(s)*(.5*(A[3]+B[3])*f.v+.5*(A[4]+B[4])*UP)
   m.face(f.p([p(A,t),p(A,T),p(B,T),p(B,t)]),'verdeK',v)
 return True
def forja(f,d):
 for a,b in [(d-.13,d-.08),(.81,.845)]:
  f.tube((0,0,a),(0,0,b),.118,'hierroK',11)
 for x in (-.134,.134):
  for y in (-.132,.132):f.tube((x,y,.427),(x,y,.466),.023,'cobreK',6)
