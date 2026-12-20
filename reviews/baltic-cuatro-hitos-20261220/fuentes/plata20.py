"""Calzada de Narva. Envolventes exteriores de los modelos de pavimento del WRP padre, en metros X,Z."""
from campo20 import *
CAL={"W":"POLYGON ((2305.039 6901.064, 2287.212 6903.835, 2278.272 6905.357, 2269.346 6907.001, 2257.47 6909.382, 2248.584 6911.307, 2239.719 6913.352, 2230.876 6915.515, 2220.15 6918.306, 2220.15 6930.927, 2228.024 6928.633, 2265.763 6919.931, 2306.864 6912.925, 2305.039 6901.064))","E":"POLYGON ((2545.655 6864.291, 2542.474 6864.589, 2539.341 6865.007, 2527.421 6866.841, 2529.246 6878.702, 2568.31 6877.691, 2604.468 6889.407, 2620.5 6896.163, 2620.5 6882.988, 2603.234 6875.966, 2594.464 6872.65, 2585.596 6869.688, 2579.621 6867.975, 2576.612 6867.212, 2570.549 6865.901, 2567.494 6865.362, 2561.335 6864.547, 2558.231 6864.281, 2555.11 6864.117, 2551.974 6864.06, 2548.822 6864.116, 2545.655 6864.291))"}
@lru_cache(None)
def via(k):
 return sh.union(sh.from_wkt(CAL[k]).buffer(.18),trozos(k,122)['carreteras'].buffer(6.32))
def firme(l,p):
 # El dominio del vértice de altura son los seis triángulos incidentes.
 cel=np.array([[0,6],[6,0],[6,-6],[0,-6],[-6,0],[-6,6],[0,6]])
 return sh.intersects(via(l.n),sh.polygons(p[:,None,:]+cel))
def tierra(l,p,viejo,prev,ancla):
 # Suelo de los apoyos con transición por las propias líneas de nivel.
 # Relajar el resto de la ladera en la rejilla que realmente renderiza el juego.
 x,z=l.inv(p).T
 y=prev.copy();a=len(np.unique(p[:,0]))
 forma=(len(p)//a,a)
 if l.n=='W':
  g=((z>-5.9)&(z<10.78)&(x>=-7.9)&(x<9.43))
  c=((z>=-22.8)&(z<-5.9)&(x>=-8.6)&(x<11.1))
  y[g]=l.y+.012;y[c]=l.y+.072
  fija=(g|c)
  fuerza=(((x+2.6)/25.)**2+((z+7.)/38.)**2)
  fuerza=np.minimum(fuerza,((x-8.)/29.)**2+((z+8.)/38.)**2)
  amplitud=(x>=-12.65)&(z<26.)&(z>-35.)&(x<39.)
 else:
  g=(x>-13.5)&(x<26.)&(z>-7.)&(z<11.68)
  y[g]=l.y+.009+.133*np.clip((x[g]-5.41)/6.,0.,1.)
  fija=g;amplitud=(z>-12)&(z<39.)&(x>-31.)&(x<28.)
  fuerza=((z-5.)/32.)**2+(np.maximum(np.abs(x-4.)-13.,0.)/17.)**2
 amplitud&=~ancla&(fuerza<1.38)
 y[~amplitud]=viejo[~amplitud]
 libre=amplitud&~fija
 peso=np.clip(.007+.044*fuerza**2,.007,.28)
 kernel=np.array([[.0,.22,.06],[.22,0.,.22],[.06,.22,.0]])
 for _ in range(31):
  suave=ndi.convolve(y.reshape(forma),kernel,mode='nearest').ravel()
  yr=suave*(1.-peso)+viejo*peso
  y[libre]=np.maximum(viejo[libre]-.062,yr[libre])
 return y
