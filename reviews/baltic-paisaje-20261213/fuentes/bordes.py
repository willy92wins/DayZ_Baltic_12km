from fuente import *
def extremos():
 t=np.load('laminas.npy',mmap_mode='r')
 pts=np.ascontiguousarray(t.reshape(-1,3));code=pts.view('V24').reshape(-1)
 _,q=np.unique(code,return_inverse=True)
 ids=q.reshape(-1,3).astype('int64');k=np.roll(ids,-1,1)
 code=(np.minimum(ids,k)<<32) | np.maximum(ids,k)
 _,starts,mult=np.unique(code,return_index=True,return_counts=True)
 p=starts[mult==1];i,j=np.divmod(p,3)
 a=t[i,j];u=t[i,(j+1)%3]-a
 print('Bordes externos candidatos',len(a),len(code)*3)
 cloud=[a,a+u];segments=[np.arange(len(a)),np.arange(len(a))];t=[np.zeros(len(a)),np.ones(len(a))]
 # Intersect every exposed straight edge with vertical, horizontal and diagonal grid lines.
 for c in [np.array([1.,0,0]),np.array([0.,0.,1.]),np.array([1.,0.,1.])]:
  x=a@c/6;d=u@c/6
  left=np.floor(np.minimum(x,x+d)).astype(int)+1;right=np.ceil(np.maximum(x,x+d)).astype(int)-1
  n=np.maximum(0,right-left+1)
  r=np.repeat(np.arange(len(a)),n);ix=np.arange(len(r))-np.repeat(np.cumsum(n)-n,n)
  f=(left[r]+ix-x[r])/d[r];cloud.append(a[r]+f[:,None]*u[r]);segments.append(r);t.append(f)
 e=np.vstack(cloud)
 ix=np.concatenate(segments);distance=np.concatenate(t)
 order=np.lexsort((distance,ix));ia,ib=order[:-1],order[1:]
 gap=suelo(h,e[:,0],e[:,2])-e[:,1]
 cross=(ix[ia]==ix[ib])&(gap[ia]*gap[ib]<0)
 ia,ib=ia[cross],ib[cross]
 f=gap[ia]/(gap[ia]-gap[ib])
 p=e[ia]+(e[ib]-e[ia])*f[:,None]
 print('Cortes de agua',len(p))
 e=np.vstack([e,p]);e=e[(e[:,0]>=0)&(e[:,0]<=12282)&(e[:,2]>=0)&(e[:,2]<=12282)]
 np.save('extremos.npy',e)
 free=suelo(h,e[:,0],e[:,2])-e[:,1]
 print('Cortes',len(e),'sumergidos',np.sum(free>0),np.percentile(free,[0,20,50,80,100]))
if __name__=='__main__':extremos()
