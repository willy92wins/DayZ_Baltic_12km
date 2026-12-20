from anden20 import *
from anden_frontera import rodillos,equipajes
from aligerar import interiores_ocultos
from anexos_k import par
from material_k import COLORES
from distancia_k import reducir
from itertools import pairwise
from functools import lru_cache
def lienzo(m):
 # Sillares derrumbados en el trasdós, sin crear un segundo muro invisible.
 r=np.random.default_rng(20261220)
 for j,(x,y,a,l)in enumerate([(-9.8,20.72,-81.,4),(-16.17,19.41,-6.,3),(9.72,22.26,83.,4),(12.48,19.37,7.2,2)]):
  for i in range(l):
   ax=x+1.273*i*math.cos(math.radians(a));ay=y+1.273*i*math.sin(math.radians(a))
   z=float(suelo(K,[ax,ay])-K.y)
   f=m.en('Derrumbe del patio '+str(j),ax,ay,z,a+r.normal(0.,3.7))
   h=[1.41,.84,.53,.29][min(i+j%2,3)]+r.normal(0.,.07)
   f.box(-.668,.651,-.536,.548,-.714,h,'sillarK','concrete',True)
   if m.lod<=2:
    f.box(-.636,.626,-.601,.606,h-.064,h+.128,'sillarK','concrete',True)
    if m.lod==1:
     for b in np.arange(.09,h-.08,.37):
      f.box(-.639,.612,-.56,.566,b,b+.035,'colaK')
     f.panel(-.608,.598,-.162,h-.012,-.563,'hiedra')
     for z2 in (-1,1):
      dx,dy=r.uniform(-.45,.45),r.uniform(.7,1.53)*z2
      punto=f.pt(dx,dy,0.)
      base=suelo(K,punto[:2])-K.y-z
      f.box(dx-.274,dx+.298,dy-.229,dy+.241,base-.287,base+.159,'sillarK')
def bordes(m,k):
 l=SIT[k]
 for j in range(len(CAMINOS[k])):
  a,u,t,w=senda(k,j,[.58,.91,1.42,2.38][m.lod-1])
  seed='MGSAVKWE'.index(k)*.531+j*.21
  e=1+.069*np.cos(t*1.14+seed)+.066*np.sin(t*.622+seed)
  # Terminar con dos pequeños abanicos de grava sobre terreno, lejos de las fachadas.
  e*=.36+.64*alisar(np.minimum(t,t[-1]-t)/(1.31*w))
  d=np.linspace(-1.,1.,[7,5,4,3][m.lod-1])
  p=a[:,None,:]+u[:,None,:]*d[None,:,None]*e[:,None,None]*w
  b=suelo(l,p)-l.y
  b+=.012+j*.0038
  if k in 'WE':
   from plata20 import via
   b-=.087*(1.-alisar(sh.distance(via(k),sh.points(p))/.71))
  if k=='S' and j==1:
   b=np.where(b+l.y<1.46,b-.06,b)
  q=np.concatenate([p,b[:,:,None]],-1)
  m.group='Rodadas '+str(j)
  for a1 in range(len(t)-1):
   for j1 in range(len(d)-1):
    indices=[(a1,j1),(a1,j1+1),(a1+1,j1+1),(a1+1,j1)]
    f=np.array([q[v]for v in indices]);r=np.array([[t[b]/18.721+seed,(d[c]+1.)*.5]for b,c in indices])
    for tri in [[0,1,2],[0,2,3]]:
     v=f[tri]
     if abs(np.linalg.det(v[1:,:2]-v[0,:2]))<.0001:continue
     Mesh.face(m,v,'camino',UP,r[tri])
PIEZAS20={'W':'blc_narva_customs','E':'blc_ivangorod_yard','S':'blc_ladoga_boatyard','M':'blc_mga_signals','A':'blc_koporie_platform','V':'blc_koporie_houses','K':'blc_koporie_court','G':'blc_gdov_yard'}
CENTROS20={n:np.zeros(3)for n in PIEZAS20}
def construir(k,i):
 m=Villa(i,'K01')
 {'S':nave,'M':mga,'A':estacion,'V':aldea,'G':gdov,'K':lienzo,'W':rodillos,'E':equipajes}[k](m)
 bordes(m,k)
 m.antes=m.counts()['tris']
 interiores_ocultos(m)
 for g,t,p,uv in m.faces:
  a=uv[1]-uv[0];b=uv[2]-uv[0]
  assert abs(a[0]*b[1]-b[0]*a[1])>1.e-12,(g,t,p,uv)
  assert len(set(map(tuple,p.round(5))))==len(p),(g,t,p)
  assert np.max(np.abs(uv))<40 and np.isfinite(uv).all()
 if i>=3:reducir(m)
 return m
PALETA=COLORES+('camino',)
if __name__=='__main__':
 for k in sys.argv[1:] or PIEZAS20:
  for i in range(1,5):
   m=construir(k,i);print(k,i,m.antes,m.counts()['tris'],len(m.solids),len(m.road),len(m.counts()['materiales']),flush=True)
