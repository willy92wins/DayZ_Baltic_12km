from pliussa_alto import *
from aluvion import afinar
from agrupar_solidos import calcular
def preparar(tag,sol):
 root=D/tag;root.mkdir(exist_ok=True)
 o,t,v,a,r=proponer(log=False)
 r=afinar(o,t,r);archivo=root/(patron+'-fuente.npz')
 if not archivo.exists():np.savez_compressed(archivo,v=v,a=a,r=r,idx=np.flatnonzero(t!=tfin),z=t[t!=tfin])
 with np.load(archivo)as d:
  assert np.array_equal(d['r'],r)and np.array_equal(d['a'],a) and np.array_equal(d['v'],v)
  x=tfin.copy();x.ravel()[d['idx']]=d['z'];assert np.array_equal(x,t)
 if not(root/'altura_prueba.npy').exists():np.save(root/'altura_prueba.npy',t)
 assert np.array_equal(np.load(root/'altura_prueba.npy'),t)
 save(root/'puntos.json',dict(entrada=sha(o.caja/'altura_prueba.npy'),modelo=sha(archivo),alturas=code(t.tobytes()),controles=controles,largo=o.L,
   curva=o.raw[::8],juntas=o.juntas,previo=o.g0,recorrido=o.sta))
 if sol:calcular(D/sol,patron,.00788,crudo=tag)
if __name__=='__main__':preparar(*sys.argv[1:])
