"""Vistas laterales de los accesorios tapados en la primera lectura. Usar el mismo ZIP ya verificado."""
import banco16 as bd
from banco16 import *
LADOS=[
 (4,'Ust-Luga · El neumático y los cabos de amarre',(-4.026,-.588),(-1.11,.70,.591)),
 (5,'Mgá · Giro por el patio de servicio',(6.89,2.69),(1.07,-1.061,.841)),
 (8,'Narva-Jõesuu · El tambor manual desde la orilla',(-1.45,-3.91),(-2.31,.119,.888)),
 (15,'Saba · Bajada desde el talud',(-9.579,-.69),(-.76,-.8,1.30))]
def vistas_extra(raiz,sel):
 assert sel is None
 ev=Evaluar(raiz);fichas=[];aux=[]
 for k,c in enumerate(LADOS,47):
  ev.cargar(c[0]);f,v=toma(ev,k,c)
  assert v['ground']>1.36 and v['desnivel']<.148 and v['clear']>.387 and -.001<=v['support']<1.6 and v['fraccion']>.42,f[0]
  fichas.append(f);aux.append(v)
 return fichas,aux
if __name__=='__main__':
 op=sys.argv[1]
 lv.PRINCIPALES|={'V'+str(k)for k in range(47,47+len(LADOS))}
 if op=='preparar':
  bd.elegir=vistas_extra
  bd.preparar(*sys.argv[2:])
 elif op=='retorno':bd.recibir(sys.argv[2])
 elif op=='comprobar':bd.comprobar(sys.argv[2])
 elif op=='medir':vistas_extra(T/sys.argv[2],None)
 else:raise ValueError(op)
