"""Acumulación discontinua de finos, escombro y vegetación fuera de la banda de rodadura."""
from apoyos_r import *
def margen(m):
 if m.lod>2:return
 f=[(-10.98,9.133),(-9.5,9.48),(-7.48,9.59),(-5.941,9.73),(-4.965,9.786),(-3.6,9.999),(-1.79,10.41),(-.92,10.341),
    (.716,10.284),(2.286,10.095),(3.62,9.776),(4.72,9.36),(6.327,9.318),(7.5,9.022),(8.352,8.86),(9.58,8.871),(10.61,8.494),(11.81,8.399)]
 gen=np.random.default_rng(411)
 # Proyectar el mismo parche sobre las caras del firme y el terreno de delante.
 for j,(x,y)in enumerate(f):
  u=gen.uniform(-.139,.11)
  g=gen.uniform(-13,10);l=gen.uniform(2.42,4.52);a=gen.uniform(.921,1.949)
  for forma in ('baldosa','tierra'):
   if m.lod==1 or j%3!=1:
    huella_en(m,forma,'grava',x,y+u,l,a,g,.0056+.0012*(j%3),2)
   if j in (0,3,6,9,11,13,16):
    huella_en(m,forma,'vertedero',x-.263,y+.083,l*.971,.821,g,.0093+.0007*(j%2),1)
 if m.lod>1:return
 # Las piedras van medio enterradas y ninguna interfiere con el paso del jugador.
 m.group='Basamento de grava y desconchones'
 for j in (0,2,4,7,10,11,13,16,17):
  x,y=f[j]
  for i in range(5 if j%2 else 4):
   a=x+gen.uniform(-.435,.454);b=y+gen.uniform(-.031,.355)
   if sh.contains_xy(manzanas(m.k),a,b):continue
   n=5 if i%2 else 4
   ancho=gen.uniform(.039,.108)
   rotar=gen.uniform(-2.1,2.1)
   theta=np.arange(n)*np.pi*2/n+rotar+gen.uniform(-.25,.25,n)
   vec=np.stack((np.cos(theta),np.sin(theta)*.696),1)*ancho
   axy=np.array([a,b])
   z0=altura_k(m.k,axy)
   pie=np.c_[vec+axy,np.full(n,z0-.023)]
   tapa=np.c_[vec*gen.uniform(.39,.73,size=(n,1))+axy,np.full(n,z0+ancho*.347)]
   m.face(tapa[:4],'sillarK',UP)
   if n==5:m.face(tapa[[3,4,0]],'sillarK',UP)
   for k in range(n):
    m.face([pie[k-1],pie[k],tapa[k],tapa[k-1]],'sillarK',np.r_[vec[k],0.])
 sembrar(m,[(-10.931,9.41,.626,.184,.334,5,.134),(-5.416,10.04,.884,.223,.04,5,.113),(3.589,9.976,.59,.132,-.04,5,.164),(8.902,9.211,.772,.219,-.069,8,.183),(11.13,8.732,.577,.292,-.14,6,.193),(12.357,7.364,1.431,.236,1.019,9,.221),(11.783,6.77,.963,.281,.47,7,.153)],219)
