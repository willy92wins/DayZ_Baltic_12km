from taller_v import *
@functools.lru_cache(None)
def terreno():return np.load(RES/'h.npy',mmap_mode='r')
def cota(k,x,y):
 import fusion_o as o
 reg=REG[k]
 a=A(reg['matrix'][:9]).reshape(3,3);p=A(reg['origen'])
 assert np.max(abs(a[:,1]-[0,1,0]))<.0002
 q=A([x,0,y])@a+p
 return float(o.cot(q[None,[0,2]],terreno())[0]-p[1])
def base_suelo(t,n,mat,x,y,X,Y,z,ancho=.09,hincar=.045):
 abajo=cota(t.k,x,y)-hincar
 t.span(n,mat,(x,y,abajo),(X,Y,z),ancho,ancho,solid=True)
 return abajo
