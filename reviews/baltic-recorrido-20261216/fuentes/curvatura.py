from perfilar import *
from scipy.ndimage import maximum_filter as ma
def ajustar(A):
 p=marea();w=np.maximum(p['agua'],p['vista'])
 g=rastros()
 falta=ndi.distance_transform_edt(w<-70,return_distances=False,return_indices=True)
 y=w[tuple(falta)];wet=(A<y)&(w>-70)
 reserve=barreras()|(G0<.96)|((w<1.10)&(G0<1.6))|(w<-70)
 allowed=(~reserve)&(ma(g['orilla'],5)>0)&(ma(abs(A-G0),5)>.06)
 wet=wet.ravel();n=2048
 a,b=np.where(ma(allowed,3));v=a*n+b
 E=[];f=wet[v]
 for d,j,k in [(1,-n,n+1),(n,-1,n+1),(n+1,1,n)]:
  ok=(f!=wet[v+d]);i=v[ok];e=i+d
  E.append(np.stack([i,e,i+j,i+k],axis=1))
 E=np.vstack(E)
 def tag(a,b):
  return np.minimum(a,b)*np.int64(n+2)+abs(a-b)
 a,b,c,d=E.T
 ix=tag(a,b);k=np.argsort(ix)
 to=[]
 for q in (c,d):
  u=np.where(wet[q]==wet[a],b,a)
  clave=tag(u,q);idx=k[np.minimum(len(k)-1,np.searchsorted(ix[k],clave))]
  to.append(np.where(ix[idx]==clave,idx,len(a)))
 left,right=to;ok=(left<len(a))&(right<len(a))
 verts,ij=np.unique(E[:,:2].ravel(),return_inverse=True)
 i,j=ij.reshape(-1,2).T
 def cen(T):return T.ravel()[verts].astype(float)
 h0=cen(G0)-cen(y);ht=cen(A)-cen(y)
 # La zona ya mojada se mantiene mojada y con su calado. Los lechos no se hacen más profundos de lo necesario.
 iswet=wet[verts];sgn=np.where(iswet,-1.,1.)
 p0=np.log(np.maximum(1.e-6,abs(ht)))
 low=np.where(iswet,np.maximum(.051,-h0),np.minimum(np.maximum(0,h0),.096))
 high=np.where(iswet,np.maximum(-h0,np.maximum(-ht,.76)),np.minimum(4.5,np.maximum(h0+.08,ht+.5)))
 low=np.minimum(abs(ht),low)
 high=np.maximum(abs(ht),high)
 low=np.maximum(1.e-6,low)
 use=cen(allowed).astype(bool)
 low=np.where(use,np.log(low),p0);high=np.where(use,np.log(np.maximum(high,1.e-6)),p0)
 x0=np.stack([a%n,a//n],axis=1)
 dx=np.stack([b%n,b//n],axis=1)-x0
 ids=np.arange(len(a));comb=[]
 # Minimizar la diferencia entre la longitud del arco y la de sus cuerdas de 2 y 3 segmentos.
 near=np.stack([np.r_[left,len(a)],np.r_[right,len(a)]],1)
 t2=np.where(near[left,0]==ids,near[left,1],near[left,0])
 for u,v,coef,mask in [(ids,left,1.3,ok),(ids,right,1.3,ok),(left,right,-1.,ok),(t2,right,-.20,ok&(t2<len(a)))]:comb.append((u[mask],v[mask],coef))
 def evaluate(x,show=False):
  f=1./(1.+np.exp(x[j]-x[i]));pt=x0+dx*f[:,None]
  gr=np.zeros_like(pt);cost=0
  for u,v,coef in comb:
   vec=pt[u]-pt[v];length=np.sqrt(np.sum(vec*vec,axis=1)+.0001)
   cost+=np.sum(length)*coef
   w0=vec*(coef/length[:,None])
   for t in (0,1):
    gr[:,t]+=np.bincount(u,w0[:,t],minlength=len(f))-np.bincount(v,w0[:,t],minlength=len(f))
  val=(gr*dx).sum(1)*f*(1.-f)
  grad=np.bincount(i,val,minlength=len(x))-np.bincount(j,val,minlength=len(x))
  if show:
   n1=normal(pt[left[ok]]-pt[ok]);n2=normal(pt[ok]-pt[right[ok]])
   turn=np.degrees(np.arccos(np.clip(np.sum(n1*n2,1),-1,1)))
   print('longitud sobrante',int(cost),'cambios',np.percentile(turn,[50,90,99]).round(1),'de 45',int((turn>45).sum()))
  return grad+.008*(x-p0)+.025*(np.exp(x)-np.exp(p0))*np.exp(x)
 x=p0;mom=np.zeros_like(x);u=0.
 print('cruces',len(x),len(a))
 for step in range(94):
  gr=evaluate(x,step==0)
  mom=.89*mom+.11*gr;u=.97*u+.03*gr**2
  x=np.clip(x-(.047 if step<50 else .022 if step<80 else .009)*mom/(np.sqrt(u)+1.e-6),low,high)
 evaluate(x,True)
 t=A.copy()
 t.ravel()[verts[use]]=(cen(y)+sgn*np.exp(x))[use]
 # No aumentar la altura de ningún triángulo que contribuya al paso anterior.
 t=np.minimum(t,G0)
 t=np.maximum(t,G0-5.22)
 t[(G0-t)<.024]=G0[(G0-t)<.024]
 t=G0-margen(G0-t)
 evaluate(np.log(np.maximum(1.e-6,abs(cen(t)-cen(y)))),True)
 return t
if __name__=='__main__':
 t=ajustar(np.load(D/'t2.npy'));np.save(D/'t3.npy',t);balance(t)
 grupo(pts,'tercero',T=t)
