from biomas import *
from reenvio import tramo
ids=[0,1,4,41,85,86,88,89,90,91,92,93,94,95,96,98,100,103,104,105,109,110,126,129,142,164,185,186,187,197,215,266,273,317,318,342,485,489,513,520,794,910,1033,1078,1085,1177,1616,1666,1684,2124,2339,2405,2525,2623,2648]
def rutas_tierra():
 fd=read(D/'curvas_v3.json')['retirar']
 p=[]
 for i,g in ejes.items():
  q=equi(g,1.3);s=cum(q)
  ok=np.ones(len(q),bool)
  for a,b in fd.get(str(i),[]):ok&=(s<a)|(s>b)
  p.append(q[ok])
 return np.vstack(p)
@lru_cache(1)
def tablero():
 capas={}
 for name,v in [('pista',rutas_tierra()),('sendero',np.vstack([equi(p,1.35)for p in caminos().values()])),('carretera',np.vstack([equi(p,2.)for p in tramovia()])),('tren',np.vstack([equi(p,2.)for p in atlas['tracks']]))]:
  capas[name]=cKDTree(v)
 return capas
def origenes():
 p=read(D/'pueblos.json')['puntos'];return np.array([a[:2]for a in p]),[a[2]for a in p]
def considerar():
 xy,nom=origenes();a=xy[ids];u=celda(*a.T)
 d=tablero();z=terreno_final()
 w=vigente()['agua']
 dst=ndi.distance_transform_edt(~w[::3,::3])*6
 dist=np.column_stack([d[k].query(a)[0]for k in ('carretera','pista','sendero','tren')])
 for j,v in enumerate(ids):
  n=nom[v];m=celda(*xy[v]);print(v,n.get('name:en',n['name']),*(dist[j].round().astype(int).tolist()),int(dst[m]),'h' if hum[m]else 'r'if rv[m]else '-',round(denso[m],1))
if __name__=='__main__':considerar()
