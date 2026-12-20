from geometria import *
from scipy.spatial import cKDTree
pool.update({int(a['ids']):a for a in fijos})
db=dict(np.load(P/'scenes.npz'))
zt=16817669;oid=16830688
def close(T,x,z,r):
 return (T[:,:,0].min(1)<x+r)&(T[:,:,0].max(1)>x-r)&(T[:,:,2].min(1)<z+r)&(T[:,:,2].max(1)>z-r)
def localT(key,x,z,r=20):
 t=db[key];return t[close(t,x,z,r)]
def only(key,i):
 return db[key][db[key+'id']==i]
def floor(p):
 return suelo(grid,*p.T)
def survey():
 native=tri(obj(oid).lods[0],pose(oid))
 start=1428,1154
 groups=[terrain(grid,*start,12),native,*(localT(k,*start,10)for k in ('gravaV','grava','vista','agua'))]
 xs=np.arange(1423,1433.01,.5);zs=np.arange(1150,1159.01,.25)
 pts=np.array(np.meshgrid(xs,zs)).reshape(2,-1).T
 t,n,g,a,v,w=[lamina(G,pts).reshape(len(zs),-1)for G in groups]
 print('   X ',''.join('%4.1f '%(x-1420)for x in xs))
 for j,z in enumerate(zs):
  print('%5.2f '%(z-1150)+''.join(('%s%3.0f '%('TNG'[np.argmax([t[j,k],n[j,k],g[j,k]])],min(99,(v[j,k]-max(t[j,k],n[j,k],g[j,k]))*100)))if v[j,k]>-1 else '    . ' for k,x in enumerate(xs)))
 np.savez(P/'survey.npz',t=t,n=n,g=g,a=a,v=v,w=w,xs=xs,zs=zs)
if __name__=='__main__':survey()
