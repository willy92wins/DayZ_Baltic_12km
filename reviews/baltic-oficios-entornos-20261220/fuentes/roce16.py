"""Desgaste discontinuo de la superficie usando los dos atlas ya presentes en el mapa."""
from cantero16 import *
ZONAS={'carril':(1024,0,2048,384),'hojas':(0,512,768,1152),'grava':(768,512,1536,1152),'grasa':(1536,832,2048,1152)}
# Las manchas del quiosco y de la cartelera evitan la acera, que tiene su propio envejecido.
TRABAJO={
 1:[(-4.33,-2.61,2.52,1.08,-25,'grava'),(-2.51,-3.14,1.98,.91,25,'hojas'),(4.05,-2.09,2.81,1.4,-12,'grava')],
 2:[(-2.96,-1.23,1.76,.94,-74,'carril'),(-1.67,-2.28,1.72,.94,-9,'hojas'),(1.33,1.72,1.81,1.2,-4,'hojas')],
 3:[(-1.23,-.83,.98,.69,-14,'grava'),(1.193,-.516,1.191,.481,27,'grasa')],
 4:[(-1.659,.247,1.004,1.393,48,'grasa'),(.861,-1.56,1.441,.927,-43,'grasa'),(2.247,-1.564,1.2,1.601,27,'grava')],
 5:[(-3.012,-1.12,1.269,1.136,43,'grasa'),(.116,-.386,1.68,.884,-73,'grasa'),(1.665,-2.07,2.475,1.03,-69,'carril')],
 6:[(-5.501,-.442,1.277,1.771,25,'hojas'),(-6.516,-1.11,2.559,.909,23,'grava')],
 7:[(-1.509,-.346,2.775,1.36,-14,'hojas'),(3.352,2.338,1.792,1.514,38,'grava')],
 8:[(-3.032,-.337,1.446,1.568,12,'grasa'),(2.911,-3.177,2.381,1.78,-15,'grava')],
 9:[(-2.624,-2.201,1.561,1.773,-53,'grava'),(3.1,-.314,1.722,1.205,74,'grava')],
 10:[(1.61,-.58,2.76,.942,-74,'carril'),(-1.81,.259,1.42,1.03,-58,'hojas')],
 11:[(-4.06,.062,1.527,1.271,27,'hojas'),(-.12,6.51,2.931,1.133,77,'grava'),(1.991,-.7,1.156,1.04,-23,'grava')],
 12:[(-3.898,-.261,1.818,1.114,-17,'grasa'),(2.944,-.148,1.88,1.484,24,'grasa'),(-.182,-2.579,1.814,1.621,-72,'grava')],
 13:[(-.83,.116,1.273,.737,-8,'hojas'),(.612,-.32,1.05,.853,-34,'grava')],
 14:[(-2.619,1.12,2.876,1.896,-41,'hojas'),(1.064,.511,1.881,1.038,-18,'grasa')],
 15:[(-1.933,-.308,1.52,1.17,61,'hojas'),(.642,-.398,1.741,1.526,4,'grasa')],
 16:[(-1.891,-.278,1.21,1.942,-47,'grava'),(4.718,-.152,2.67,1.259,-14,'grava'),(3.679,1.722,1.07,1.74,16,'grava')]}
def ajuste(m,s,v,w,d,g,t,h=.011):
 # Cortar cada mancha exactamente en las diagonales de los triángulos del DEM de seis metros.
 # No hay superficies de collision ni variación de cota transitable.
 l=m.l;dir=giro(-g);xy=np.array([s,v])
 p=np.array([[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]])*[w,d]@dir+xy
 a,b,c,e=ZONAS[t];mar=7.;tref=[(a+c)/2,(b+e)/2]
 def uv(lc):return (tref+(lc-xy)@dir.T/[w,d]*[c-a-mar*2,b-e+mar*2])/2048.
 pol=sh.Polygon(l.w(p));r,u,R,U=np.floor(np.array(pol.bounds)/6).astype(int)
 for col in range(r,R+1):
  for row in range(u,U+1):
   o=np.array([col,row])*6.
   for tri in [[[0,0],[6,0],[0,6]],[[6,0],[0,6],[6,6]]]:
    pp=pol.intersection(sh.Polygon(np.asarray(tri)+o))
    if pp.is_empty or pp.area<.00012:continue
    q=l.l(np.asarray(pp.exterior.coords)[:-1])
    z=l.h(q)
    if np.min(z)+l.xyz[1]<1.46:continue
    a1=np.c_[q,z+h]
    for j in range(1,len(q)-1):
     tri=[0,j,j+1];v2=q[tri]
     if abs(np.linalg.det(v2[1:]-v2[0]))<.00017:continue
     Mesh.face(m,a1[tri],'barrio',ARRIBA,uv(v2))
def roce(m):
 i=m.l.i
 if m.lod>2:return
 m.group='Pátina de uso'
 for j,q in enumerate(TRABAJO[i]):
  if m.lod==1 or j%2==0:ajuste(m,*q,.012+.0024*j)
 if m.lod>1:return
 rnd=np.random.default_rng(i*129)
 for j,(w,p,b)in enumerate(PASOS[i]):
  if not b:continue
  f,d=curva(i,j);k=.88
  while k<d-.84:
   x,z=f(k);dx,dz=f(k,1)
   g=degrees(atan2(dz,dx))+rnd.uniform(-11.,11.)
   a=.076*rnd.normal()
   x-=a*dz;z+=a*dx
   if i!=15 or k>2.32:
    if np.min([math.hypot(x-u,z-v)for u,v,*_ in TRABAJO[i]])>1.17:
     ajuste(m,x,z,rnd.uniform(1.26,2.818),w*rnd.uniform(.78,1.312),g,'grava'if i not in (10,12)else 'carril',.009+rnd.random()*.0018)
   k+=rnd.uniform(1.672,2.77)
origpar=cp.ext.par
def paleta(k):
 if k!='barrio':return origpar(k)
 co,rv=origpar('camino')
 return co.replace('camino_ca','barrio_ca'),rv
def construir(k,j):
 i=int(k[1:]);m=cp.ext.Villa(j,'K01');m.l=lugar(i)
 FUNCIONES[i-1](m)
 m.antes=m.counts()['tris']
 cp.ext.interiores_ocultos(m);roce(m)
 if j>=3:cp.ext.reducir(m)
 for g,t,p,uv in m.faces:
  a,b=uv[1]-uv[0],uv[2]-uv[0]
  assert abs(a[0]*b[1]-b[0]*a[1])>1.e-12,(k,g,t,p,uv)
  assert len(set(map(tuple,p.round(5))))==len(p)
  assert np.max(abs(uv))<40 and np.isfinite(uv).all()
 if j==1:
  from control16 import limites
  choques=limites(m)
  assert not choques,(i,choques)
 return m
def compilar(caja):
 assert caja.parent==T and caja.name.startswith('piezas')
 cp.BASE=BASE;cp.ext.PIEZAS20=PIEZAS;cp.ext.CENTROS20={k:np.zeros(3)for k in PIEZAS}
 cp.ext.construir=construir;cp.ext.par=paleta
 cp.ext.PALETA=cp.ext.PALETA+('barrio',)
 cp.compilar(caja)
if __name__=='__main__':compilar(T/sys.argv[1])
