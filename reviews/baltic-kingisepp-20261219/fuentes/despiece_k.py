"""Despiece para la GPU. El origen, los LOD de contacto y la posición se conservan en cada recorrido."""
from sintesis_k import *
from uso_k import rozamiento
from distancia_k import reducir
from aligerar import interiores_ocultos
from material_k import PIEZAS
from solar_k import POSE,rot
from functools import lru_cache
PIEZAS.update(K11='baltic_kingisepp_vault',K12='baltic_kingisepp_stalls',K21='baltic_kingisepp_freight')
LOTE={'K01':['K01','K11','K12'],'K02':['K02','K21']}
RAIZ={v:k for k,g in LOTE.items()for v in g}
CENTROS={k:CEN[p] for k,p in RAIZ.items()}
def implantar(pose,c):
 punto,a,h=pose
 r=rot(a);m=np.eye(3);m[::2,::2]=r
 return np.r_[m.ravel(),np.r_[punto[0],h,punto[1]]+c[[0,2,1]]@m].astype('<f4')
def posicion(k):return implantar(POSE[RAIZ[k]],CENTROS[k])
def nave(m):mercado(m);cubierta_puesta(m)
FASES={'K01':[accesos,costados,extremos],'K11':[cubierta,porches],'K12':[nave,rozamiento],
 'K02':[accesos,costados,extremos,cubierta,porches],'K21':[almacen,rozamiento]}
def hacer(k,i):
 m=Villa(i,RAIZ[k])
 for func in FASES[k]:func(m)
 m.antes=m.counts()['tris']
 interiores_ocultos(m)
 return reducir(m)
def ensamblada(k,lod=1):
 t=Villa(lod,k)
 for n in LOTE[k]:
  m=hacer(n,lod)
  t.respaldo.update(m.respaldo)
  for tag in ('faces','solids','shadows','road'):getattr(t,tag).extend(getattr(m,tag))
 return t
def geometria(m):
 a=m.counts();a['antes']=getattr(m,'antes',a['tris'])
 return a
if __name__=='__main__':
 for k in FASES:
  m=hacer(k,1)
  print(k,geometria(m)['tris'],len(m.solids),len(m.shadows),len(m.road),posicion(k)[9:],flush=True)
