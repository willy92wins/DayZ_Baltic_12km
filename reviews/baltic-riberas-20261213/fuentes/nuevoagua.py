from dosrios import *
Q=A/'agua04'
meta=read(Q/'agua.json')
def comprobar():
 for t in meta:
  k=str(t['oid'])+'.npy'
  p=np.load(Q/k);prev=np.load(A/'agua03'/k)
  assert np.allclose(p.min((0,1)),prev.min((0,1)),atol=.00001,rtol=0.)
  assert np.allclose(p.max((0,1)),prev.max((0,1)),atol=.00001,rtol=0.)
  assert area(prev).difference(area(p)).area<.00001
  print(k,round(area(p).difference(area(prev)).area,5))
def ampliar(v,pts):
 z=v.copy()
 for x,y in markers:
  i=np.flatnonzero((np.abs(pts[:,0]-x)<60)&(np.abs(pts[:,1]-y)<60))
  _,n,_=capas(Q,x,y)
  z[i]=np.maximum(z[i],lamina(n,pts[i]))
 return z
if __name__=='__main__':comprobar()
