from pulido import *
import shutil
import scipy.ndimage as ndi
from soportes import setbounds
from entrega import lodblocks
from pasos import keypoints
def lips(i):
 t=only('vista',i)
 v,it=np.unique(t.reshape(-1,3).round(6),axis=0,return_inverse=True)
 f=it.reshape(-1,3)
 e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1)
 seg,count=np.unique(e,axis=0,return_counts=True)
 for a,b in seg[count==1]:
  w=v[[a,b]];u=w[:,::2];mid=u.mean(0)
  d=normal(u[1]-u[0]);n=np.array([-d[1],d[0]])
  ids=next(set(x)-{a,b}for x in f if a in x and b in x)
  if (v[list(ids)[0],::2]-mid)@n>0:n=-n
  yield w,d,n
def survey(i):
 x,z=pose(i)[3,::2];allw=localT('vista',x,z,35);allb=localT('gravaV',x,z,35)
 pool=[]
 for w,d,n in lips(i):
  u=w[:,::2];p=np.linspace(*u,10)
  a=lamina(allw,p-.03*n);b=lamina(allw,p+.03*n)
  bottom=np.maximum(floor(p),lamina(allb,p))
  wet=(np.minimum(a,b)>bottom+.005)&(a-b>.034)
  if not np.any(wet):continue
  pool.extend((p[k,0],p[k,1],(a-b)[k],n[0],n[1]) for k in np.flatnonzero(wet))
 if pool:
  q=np.array(pool);print(i,len(q),q.min(0).round(2),q.max(0).round(2))
 return pool
def sheet(i):
 # Marco transversal de la boca. Usar la arista horizontal más larga del testero activo.
 w,d,n=max([(w,d,n) for w,d,n in lips(i)if np.ptp(w[:,1])<.001 and np.linalg.norm(w[1]-w[0])<8],key=lambda pair:pair[0][:,::2].mean(0)@([0,1] if i in (16831530,16831544)else [1,0]))
 print(i,'marco',w.round(2),d.round(2),n.round(2))
 return w,d,n
if __name__=='__main__':
 for i in [16831529,16831530,16831541,16831543,16831544,16832289,16830688,16817669]:
  survey(i)
  if i in (16831530,16831541,16831544):sheet(i)
