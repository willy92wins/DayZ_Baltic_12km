from acabar import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def stones(g,db):
 log={}
 for i in [16832978,16832979]:
  m=pose(i)
  t=tri(obj(i).lods[5],m)
  u,f=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
  a=f.reshape(-1,3);b=np.roll(a,1,1)
  n,c=connected_components(coo_matrix((np.ones(a.size),(a.ravel(),b.ravel())),shape=(len(u),len(u))),directed=False)
  gaps=[]
  for h,dds in [(grid,dbs),(g,db)]:
   bottom=suelo(h,*u[:,::2].T)
   base=np.maximum(bottom,np.minimum(*[lamina(d.local('lechos',*win['SU']),u[:,::2])for d in dds]))
   d=u[:,1]-base
   gaps.append([[round(float(d[c==k].min()),5),int((d[c==k]<0).sum())]for k in range(n)])
  print('piedras',i,n,gaps[1][:20])
  log[str(i)]=dict(componentes=n,antes=gaps[0],ahora=gaps[1])
 save(P/'anclajes.json',log)
if __name__=='__main__':
 db,ad,report=dbcompiled(P/'finales')
 print('texturas',obj(railID).lods[0].textures)
 print('nuevo',od.ODOL.from_bytes((P/'finales/native/output/blt_06_0106.p3d').read_bytes(),strict=True).lods[0].textures)
 stones(np.load(P/'alturas_finales.npy'),db)
