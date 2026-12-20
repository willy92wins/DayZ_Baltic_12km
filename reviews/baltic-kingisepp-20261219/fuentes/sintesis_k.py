from bases_k import *
from fabrica_k import *
from cubierta_k import *
from portada_k import *
from mercado_k import mercado
from patina_k import cubierta_puesta
from almacen_k import almacen
def construir(k,lod):
 m=Villa(lod,k)
 for parte in [accesos,costados,extremos,cubierta,porches]:parte(m)
 if k=='K01':mercado(m);cubierta_puesta(m)
 else:almacen(m)
 return m
if __name__=='__main__':
 for k in ('K01','K02'):
  for l in range(1,6):
   m=construir(k,l)
   print(k,l,m.counts()['tris'],len(m.solids),len(m.shadows),len(m.road),m.counts()['materiales'])
