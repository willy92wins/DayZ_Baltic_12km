from sDiseno import *
from sPiezas import entrada,points
import itertools
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
def separa(t):
 v,u=np.unique(t.reshape(-1,3).round(5),axis=0,return_inverse=True)
 ix=u.reshape(-1,3)
 a,b=ix.ravel(),np.roll(ix,1,1).ravel()
 G=coo_matrix((np.ones(len(a)),(a,b)),shape=(len(v),len(v)))
 n,k=connected_components(G,directed=False)
 return sorted((t[k[ix[:,0]]==j] for j in range(n)),key=len,reverse=True)
def rangos(i):
 m=entrada(i)
 for j,l in enumerate(m.lods):
  print(j,len(l.points),len(l.faces),len(l.selections))
  if j not in (0,3):continue
  pp=points(l)+pose(i)[-1]
  for k,g in itertools.groupby(enumerate(l.faces),lambda u:(u[1].material or u[1].texture).split(chr(92))[-1]):
   a0=list(g)
   pts=pp[[v.point_index for _,f in a0 for v in f.vertices]]
   print(k,len(a0),a0[0][0],a0[-1][0],pts.min(0).round(2),pts.max(0).round(2))
   if len(a0)>250 and ('gravel' in k or 'riberas' in k):
    for t in separa(pts.reshape(-1,3,3))[:9]:print(' ',len(t),t.min((0,1)).round(2),t.max((0,1)).round(2))
if __name__=='__main__':
 for i in sys.argv[1:]:rangos(int(i))
