from fuenteS import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
Piv=np.array([8430.,7560.]);Rho=np.array([[1.,1.],[-1.,1.]])/2**.5
ice=[16832978,16832979]
def proj(v):return (v[...,::2]-Piv)@Rho
def rev(q):return q@Rho.T+Piv
def groups(t):
 u,f=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
 f=f.reshape(-1,3);b=np.roll(f,1,1)
 n,c=connected_components(coo_matrix((np.ones(f.size),(f.ravel(),b.ravel())),shape=(len(u),len(u))),directed=False)
 return [u[c==k]for k in range(n)]
@lru_cache(None)
def piedras(i):return triangles(i,odol(i).lods[5],lambda t:True)
@lru_cache(None)
def ports(i):
 v=prim(i)[1].reshape(-1,3)
 banks=[]
 for j in (i-1,i+1):
  p=v[cKDTree(prim(j)[1].reshape(-1,3)).query(v)[0]<.0001]
  p=np.unique(p,axis=0)
  if len(p)==2:p=p[proj(p)[:,1].argsort()]
  banks.append(p)
 return banks
def out():
 cambiar(bajo)
 for i in ribS[1:4]:
  print(i,'puertos',[(proj(r).round(2).tolist(),r[:,1].round(3).tolist())for r in ports(i)],'agua',model(i),[len(l.faces)for l in odol(i).lods])
 for i in ice:
  t=piedras(i)
  for a in groups(t):
   A=proj(a)
   print(i,*np.round(A.min(0),2),*np.round(A.max(0),2),*np.round([a[:,1].min(),a[:,1].max(),np.min(a[:,1]-alturas(*a[:,::2].T))],2))
 r0=odol(iT)
 ts=triangles(iT,r0.lods[-3],lambda t:True)
 print('rail',len(ts))
 for a in sorted(groups(ts),key=lambda a:-len(a))[:12]:print(len(a),a.min(0).round(2),a.max(0).round(2))
 print('enlaces',len(read(w/'reviews/baltic-cruces-20261214/evidencia/hilo.json')['coordenadas']))
if __name__=='__main__':out()
