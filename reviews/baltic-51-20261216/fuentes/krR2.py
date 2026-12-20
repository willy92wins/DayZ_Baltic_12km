from gargantaR2 import *
import curso25
from curso25 import cv,un,CubicSpline,radius
cc0=complemento
@lru_cache(40)
def complemento(i):
 if i in catalog or i in abrigo():return cc0(i)
 return geom(i,odol(i))
ki=[16826258,16826259]
piv=np.array([5879.8,1235.6])
AZ=np.array([1.,-1.])/np.sqrt(2);NR=cv(AZ)
def frontera(i,idx=1):
 t=complemento(i)[idx].reshape(-1,3)
 a=t[cKDTree(complemento(i-1)[idx].reshape(-1,3)).query(t)[0]<.0001]
 b=t[cKDTree(complemento(i+1)[idx].reshape(-1,3)).query(t)[0]<.0001]
 return [np.unique(q,axis=0)for q in (a,b)]
def orillas(i):
 t=complemento(i)[1]
 # Caras originales consecutivas. Identificar las dos cadenas de borde por conectividad.
 p,b=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
 p0,p1=frontera(i)
 assert len(p0)==len(p1)==2
 ix=b.reshape(-1,3)
 v=np.unique(np.sort(ix[:,[0,1,1,2,2,0]].reshape(-1,2),1),axis=0,return_counts=True)
 adj=collections.defaultdict(list)
 for a,b in v[0][v[1]==1]:
  adj[a].append(b);adj[b].append(a)
 assert len(adj)==len(p) and all(len(z)==2 for z in adj.values())
 q=cKDTree(p)
 rows=[]
 for pt in p0:
  last=q.query(p0)[1];end=q.query(p1)[1]
  path=[q.query(pt)[1]]
  while path[-1]not in end:
   path.append(next(i for i in adj[path[-1]] if i not in path and i not in last))
  rows.append(p[path])
 assert sum(len(a)for a in rows)==len(p)
 return sorted(rows,key=lambda a:float((a[len(a)//2,::2]-piv)@NR))
def info0(i):
 oris=orillas(i)
 print('shape',[len(o)for o in oris])
 for j,v in enumerate(oris):
  q=v[:,::2]-piv
  rel=np.c_[q@AZ,q@NR,v[:,1],v[:,1]-alturas(*v[:,::2].T),v[:,1]-calc(complemento(i)[0],v[:,::2])]
  print(j,'límites',np.round([rel.min(0),rel.max(0)],3))
  print(rel[(rel[:,0]>-8)&(rel[:,0]<6)][::3].round(3))
if __name__=='__main__':
 cambiar(bajo)
 for n in ki:info0(n)
