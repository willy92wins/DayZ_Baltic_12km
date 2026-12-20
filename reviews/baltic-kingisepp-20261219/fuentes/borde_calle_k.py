"""Entregas de la plaza, basadas en los dos pavimentos originales de la cuesta de Kingisepp."""
from forma_k import *
from kingisepp import DAT
from functools import lru_cache
VEGA=4.4073969+.025-4.56
IZ=-5.97
DE=5.28
EJE=2.40
DESC=-6.882
@lru_cache(2)
def cotas(cara):
 assert cara in [-1,1]
 with np.load(DAT/'calzada_k.npz')as f:
  a,b=[np.unique(f[str(i)+'_paso'].reshape(-1,3),axis=0)for i in [19395613,19395614]]
  a=a[(a[:,1]+13)*cara>0]
  b=b[(b[:,1]+13)*cara>0]
  assert len(a)==len(b)==8 and max(abs(a[-1]-b[0]))<.00044
  u=np.vstack((a[:-1],b))
  u[:,2]-=4.56
  return u
def labio(x,cara=1):
 t=cotas(cara)
 assert t[0,0]<=x<=t[-1,0]
 return np.array([x,*[np.interp(x,t[:,0],t[:,j])for j in (1,2)]])
def eje_ext(a,b,cara=1):
 x=cotas(cara)[:,0]
 return np.array([a,*x[(x>a+.004)&(x<b-.004)],b])
def frente(x):
 u=labio(x)
 # Dos centímetros hacia dentro del firme y 3 mm por encima para tapar la unión sin pértiga de contacto.
 return u-.022*V+.003*UP
def paño(m,p,t):
 for ids in ((0,1,2),(0,2,3)):
  q=p[list(ids)]
  assert abs(normal(q)[2])>.945
  m.face(q,t,UP)
  m.prism(q,-.869*UP,None,'concrete',True)
  m.roadface(q,'concrete_ext')
def central(m):
 # El tramo horizontal desde el umbral permite girar con una carretilla.
 m.group='Paso · calle'
 t=eje_ext(-EJE,EJE)
 # El primer vértice nativo está a 25 mm del extremo. Se mantiene la continuidad de la arista.
 t=np.array([-EJE,*[x for x in t if -EJE+.055<x<EJE-.055],EJE])
 for a,b in pairwise(t):
  p,q=frente(a),frente(b)
  A,B=np.array([a,DESC,0.]),np.array([b,DESC,0.])
  for s,r in pairwise([0.,.5,1.]):
   x=p+(A-p)*s;y=q+(B-q)*s;X=p+(A-p)*r;Y=q+(B-q)*r
   paño(m,np.array([x,y,Y,X]),'muelleK')
  paño(m,np.array([A,B,[b,-6.2,0],[a,-6.2,0]]),'muelleK')
  if m.lod<=2:
   for j in (.21,.81):
    d=p+(A-p)*j;e=q+(B-q)*j
    # Canto roído de las juntas del hormigón.
    m.face([d+.006*UP,e+.006*UP,e+.021*V+.006*UP,d+.021*V+.006*UP],'aceroK',UP)
def ala(m,sgn):
 # Dos cuñas laterales de pavimento enlazadas al fondo real de las aceras existentes.
 m.group='Retorno de acera '+str(sgn)
 A,E=sgn*EJE,IZ if sgn<0 else DE
 Y=-9.285 if sgn<0 else -9.277
 xx=eje_ext(*sorted((A,E)))
 for a,b in pairwise(xx):
  def perfil(x):
   t=(x-A)/(E-A)
   p=frente(x)
   z=t*VEGA
   if sgn<0:p[2]=max(VEGA,p[2])
   else:p[2]=(1.-t)*frente(A)[2]+t*VEGA
   return np.array([p,[x,DESC,z],[x,-6.20,z]])
  l,h=perfil(a),perfil(b)
  for j in range(2):
   p,q,X,Y1=l[j],h[j],l[j+1],h[j+1]
   if j==0:
    r=(p+X)*.5;s=(q+Y1)*.5
    paño(m,np.array([p,q,s,r]),'muelleK')
    paño(m,np.array([r,s,Y1,X]),'muelleK')
   else:paño(m,np.array([p,q,Y1,X]),'muelleK')
 # El testero y el bordillo reciben el extremo de cada acera.
 p=frente(E);p[2]=VEGA
 q=np.array([E,Y,VEGA])
 m.face([p,q,q-.182*UP,p-.182*UP],'sillarK',sgn*U)
def pretil(m,cara):
 # El borde del firme tiene faldón propio. El pretil va por fuera de las caras de rodadura.
 a,b=(2.51,19.12)if cara==1 else (-4.65,18.22)
 tr=eje_ext(a,b,cara)
 alt=V*cara
 m.group='Barandas sobre la calle '+str(cara)
 for i,(x,y) in enumerate(pairwise(tr)):
  A,B=labio(x,cara),labio(y,cara)
  p=A+.030*alt;q=B+.030*alt
  if cara==1 and x<DE:
   # El pretil arranca en bisel tras el ancho útil del vado.
   if i==0:p+=.018*UP
  t=np.array([p,q,q+.171*alt,p+.171*alt])
  m.prism(t+.089*UP,-1.62*UP,[None,None,'sillarK','sillarK','sillarK','sillarK'],'concrete',True)
  paso=q-p;longitud=np.linalg.norm(paso)
  n=max(1,int(round(longitud/1.49)))if m.lod<3 else 1
  for j in range(n):
   u=p+j*paso/n;v=p+(j+1)*paso/n
   borde=np.array([u+.002*U,v-.002*U,v-.002*U+.21*alt,u+.002*U+.21*alt])-.018*alt
   m.prism(borde+.126*UP,-.086*UP,'sillarK',None,True)
 # Baranda tubular de dos largueros y casquillo. Reducción a un perfil en distancia.
 inicio=3.08 if cara==1 else .27
 tr=eje_ext(inicio,b,cara)
 vv=[labio(x,cara)+.116*alt for x in tr]
 for j,(A,B)in enumerate(pairwise(vv)):
  m.prism([A+.105*UP-.029*alt,B+.105*UP-.029*alt,B+1.01*UP-.029*alt,A+1.01*UP-.029*alt],.058*alt,None,'guard')
  for h,r,t in [(1.006,.035,'verdeK'),(.544,.022,'aceroK')]:
   if h<.7 and m.lod>=3:continue
   if m.lod==1:m.tube(A+h*UP,B+h*UP,r,t,9,close=False)
   else:m.beam(A+h*UP,B+h*UP,r*1.9,r*1.9,t)
  pp=[A]
  if np.linalg.norm(B-A)>2.02:pp.append((A+B)*.5)
  if j==len(vv)-2:pp.append(B)
  for P in pp:
   m.box(P+[-.033,-.033,.118],P+[.033,.033,1.014],'verdeK',None,True)
   if m.lod==1:
    m.box(P+[-.069,-.066,.12],P+[.069,.066,.148],'aceroK')
    m.tube(P+.929*UP,P+1.046*UP,.051,'cobreK',8)
def remate(m):
 for s in (-1,1):
  ala(m,s);pretil(m,s)
 # Frente medido en el ODOL del local de la otra acera, plano orientado a 181,3 grados.
 f=m.en('Tienda · comestibles',-12.015,-19.2806,3.051,181.3)
 placa(f,.0,-.041,.0,3.754,.618,'tienda','verdeK',.06)
 if m.lod<=2:
  for s in (-1,1):
   f.box(-1.9,1.9,-.071,.041,s*.304-.017,s*.304+.017,'colaK')
   pernos(f,[(s*1.812,z)for z in (-.226,.226)],-.044,.014)
  f.box(-1.91,1.91,-.129,.071,.309,.338,'aceroK',None,True)
