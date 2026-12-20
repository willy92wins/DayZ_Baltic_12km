from rematarP import *
def libre(k,t,st=.0325):
 d=zona(k,st)
 x,z,l=spots[k];st=d['step']
 B=raster(t,x,z,st,len(d['x']))
 X,Z,G,J=(d[j] for j in ('x','z','h','j'))
 buf=np.maximum(B,G)
 if k=='abajo':q=[[12158.,8136.],[12162.,8138.15],[12166.,8142.]]
 else:q=[[12210.,8166.],[12218.,8172.]]
 ix=[np.unravel_index(np.argmin(np.hypot(X-i,Z-j)),B.shape)for i,j in q]
 out={}
 for j,w in (('h','w'),('j','u')):
  spans=[]
  for b in (d[j],np.maximum(B,d[j])):
   wet=d[w]>b+.008
   dist=edt(wet)*st
   lo,hi=0.,min(float(dist[i])for i in ix)
   for _ in range(10):
    mid=(lo+hi)*.5
    a=ndi.label(dist>mid)[0];pts=[int(a[i])for i in ix]
    if min(pts)>0 and max(pts)==min(pts):lo=mid
    else:hi=mid
   spans.append(round(2*lo,3))
   print(k,w,np.round([dist[i]for i in ix],2),spans[-1],len(moderno.sizes(wet,st)))
  out[w]=spans
 return out
if __name__=='__main__':
 fijar()
 for k,i in [('arriba',16828843),('abajo',16828856)]:libre(k,np.load(outp/f'{i}.npy'))
