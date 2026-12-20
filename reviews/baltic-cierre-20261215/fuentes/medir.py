from canal import *
def metric(a,h,tag=''):
 w=river(a,'Z1',h,area)
 p=components(w.buffer(.002).buffer(-.004).buffer(.002))[0]
 xy=np.array(p.exterior.coords);abs0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
 u=np.arange(0.,abs0[-1],.035)
 def at(k):return np.stack([np.interp(k,abs0,y)for y in xy.T],axis=1)
 m=at(u);ar,b=nearC(m);v=s[b]
 for scale in [.55,1.3]:
  ok=(ar<7.7)&(m[:,0]>11319.5)&(m[:,1]>6694.)&(m[:,1]<6772)
  L=m-at(u-scale);R=at(u+scale)-m
  angle=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',L,R)/np.maximum(1e-8,np.linalg.norm(L,axis=1)*np.linalg.norm(R,axis=1)),-1.,1.)))
  print(tag,scale,'p95 p99 max',np.round(np.percentile(angle[ok],[95,99,100]),1),'longitud>50º',round(np.sum(angle[ok]>50)*.035,3))
  if scale<1.:
   for j in range(13):
    i=np.argmax(angle*ok)
    if angle[i]<27.:break
    print(m[i].round(2),round(v[i],2),round(angle[i],1),round(ar[i],2),round(float(suelo(h,*m[i])-w0),3))
    ok&=abs(u-u[i])>1.3
 return p

