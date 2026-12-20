"""Enseñar el lateral de las cabinas y la cara posterior del expositor, junto a las otras cuatro vistas."""
import lados16 as lat
from lados16 import *
LADOS.extend([
 (9,'Sillamäe · Banco y toallero por el lado del mar',(5.30,-4.85),(1.95,-.8,.80)),
 (6,'Begunitsy · Detrás del panel, junto a la bomba',(-5.48,3.98),(-3.85,.46,1.31))])
if __name__=='__main__':
 op=sys.argv[1]
 lv.PRINCIPALES|={'V'+str(k)for k in range(47,47+len(LADOS))}
 if op=='preparar':
  bd.elegir=vistas_extra
  bd.preparar(*sys.argv[2:])
 elif op=='retorno':bd.recibir(sys.argv[2])
 elif op=='comprobar':bd.comprobar(sys.argv[2])
 else:raise ValueError(op)
