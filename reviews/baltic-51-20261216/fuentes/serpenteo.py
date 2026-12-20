from codos import *
orig=np.asarray([12192,8154],float)
start=np.array([[-1.625,-.01953125],[1.625,-.00683594]])+orig
end=np.array([[22.216796875,20.037109375],[21.982421875,16.0478515625]])+orig
def cv(x):return np.stack([-x[...,1],x[...,0]],-1)
def un(x):return x/lens(x)[...,None]
def draw(q):
 t=np.r_[0,np.cumsum(lens(np.diff(q,axis=0)))]
 c=CubicSpline(t,q,bc_type=((1,un(cv(start[1]-start[0]))),(1,un(cv(end[1]-end[0])))))
 r=np.linspace(0,t[-1],2101);a=c(r);u=np.r_[0,np.cumsum(lens(np.diff(a,axis=0)))]
 return CubicSpline(u,a),u[-1]
def radius(c,s):
 v=c(s,1);u=c(s,2)
 return np.sum(u*cv(v),axis=-1)/(lens(v)**3)
def level(j,L):
 return 2.39864349+.02529937*fade((j/L-.551)/.47)/fade(.449/.47)
def widths(c,L,s):
 x=c(s);T=un(c(s,1));N=cv(T);y=level(s,L)
 rr=np.linspace(0,4,161)
 avail=[]
 for m in (-1,1):
  Q=x[:,None,:]+N[:,None,:]*(m*rr[None,:,None])
  h=alturas(*Q.transpose(2,0,1))
  r=rr[np.argmax(np.column_stack([h>y[:,None]-.012,np.ones(len(y),bool)]),axis=1).clip(0,len(rr)-1)]
  avail.append(r)
 return np.asarray(avail),y-alturas(*x.T)
def approx():
 return np.vstack([start.mean(0),orig+np.array([[.19,2.38],[1.74,5.02],[4.30,6.18],[9.,6.20],[13.2,5.86],[16.,6.47],[17.71,8.48],[18.,12.12],[18.75,16.19],[20.,17.54]]),end.mean(0)])
def report(c,L):
 s=np.linspace(0,L,int(L*1.5))
 cur=radius(c,s)
 r,d=widths(c,L,s)
 print('length',L,'radius',1/np.max(abs(cur)),'depth',d.min(),'width',r.sum(0).min())
 for i in range(len(s)):
  if i%2==0 or d[i]<.24 or r[:,i].min()<.8:print(*np.r_[s[i],c(s[i])-orig,cur[i],d[i],r[:,i]].round(2))
if __name__=='__main__':report(*draw(approx()))
