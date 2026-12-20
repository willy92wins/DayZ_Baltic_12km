from via import *
from scipy.interpolate import CubicSpline
from scipy import sparse
import clarabel as cl
def sector(k):
 v=lines()[k];s=v['s'];arr=[c['s']for c in v['crossings']]
 assert 1<=len(arr)<=2
 rows=[r for r in inv if r['key']==k and r['a'] is not None and r['b']>=np.searchsorted(s,min(arr)-48.) and s[r['a']]<=max(arr)+48.]
 lo=max(min(r['a']for r in rows),np.searchsorted(s,min(arr)-55.))
 hi=min(max(r['b']for r in rows),np.searchsorted(s,max(arr)+55.))
 assert not v['steel'][lo:hi+1].any()
 return int(lo),int(hi),rows
def setup(k):
 v=lines()[k];lo,hi,rows=sector(k);s=v['s'][lo:hi+1]
 dist=np.min(np.abs(s[:,None]-np.array([q['s']for q in v['crossings']])),axis=1)
 mask=(dist>47)|(np.arange(len(s))<3)|(np.arange(len(s))>=len(s)-3)
 return lo,hi,rows,s,dist,mask
def qp(u,F,b,d,A,h):
 from scipy.sparse import csc_matrix as sp
 cfg=cl.DefaultSettings();cfg.verbose=False;cfg.max_iter=140;cfg.max_threads=1
 cfg.tol_gap_abs=1.e-10;cfg.tol_gap_rel=1.e-10
 cfg.tol_feas=1.e-10
 P=sp(np.triu(F.T@F));q=-F.T@b
 Ix=sp(np.vstack([d,A]));z=np.hstack([np.zeros(len(d)),h-A@u])
 sol=cl.DefaultSolver(P,q,Ix,z,[cl.ZeroConeT(len(d)),cl.NonnegativeConeT(A.shape[0])],cfg).solve()
 assert str(sol.status) in ('Solved','AlmostSolved'),sol.status
 return u+np.array(sol.x)
def fit(k,direction):
 lo,hi,rows,s,dist,mask=setup(k)
 v=lines()[k];ss=s-s[0];j=np.eye(len(s));d1=np.diff(j,axis=0)/np.diff(ss)[:,None]
 d2=np.diff(d1,axis=0)/np.gradient(ss)[1:-1,None]
 d3=np.diff(d2,axis=0)/np.diff(ss[1:-1])[:,None]
 y=v[direction][lo:hi+1]
 cross=direction=='xfall'
 # Optimizar la rasante y el giro de la sección transversal mientras se mantiene el plano de los raíles.
 if cross:
  scale=np.clip((dist-4.1)/16.,0,1)
  fixed=mask|(dist<5.55)
  lim=0.031*scale**1.4
  y0=min(abs(y[0]),abs(y[-1]))
  peak=.029551
  sgn=1 if y[np.argmin(dist)]>=0 else -1
  bound=np.full_like(y,peak)
  A=[j,-j, -sgn*j];h=[bound,bound,np.full(len(s),.0000001)]
  F=np.vstack((j,210*d1,1580*d2,4300*d3))
  b=np.concatenate((np.zeros(len(j)),-F[len(j):]@y))
 else:
  fixed=mask|(dist<2.10)|np.isin(np.arange(lo,hi+1),[r[side]for r in rows for side in ("a","b")])
  dp=np.maximum(0,(dist-2.1))
  lim=np.interp(dp,[0,1.25,2.4,6,12,24,47],[0,.0016,.0048,.021,.046,.054,.03])
  F=np.vstack((j,4*d1,375*d2,1380*d3))
  b=np.concatenate((np.zeros(len(j)+len(d1)),-F[len(j)+len(d1):]@y))
  cap=max(abs(d1@y).max()+.00001,[.062,.065,.067][v['cat']])
  curv=max(abs(d2@y).max()+.00003,[.0021,.0024,.0026][v['cat']])
  A=[d1,-d1,d2,-d2];h=[np.full(len(d1),cap)]*2+[np.full(len(d2),curv)]*2
 moved=(~fixed)
 A=np.vstack([*A,j[moved],-j[moved]])
 h=np.hstack([*h,y[moved]+lim[moved],-y[moved]+lim[moved]])
 new=qp(y,F,b,j[fixed],A,h)
 new[fixed]=y[fixed]
 assert abs(new[fixed]-y[fixed]).max()==0 and np.abs(new-y).max()<=max(lim)+1e-6
 return new
@lru_cache(None)
def optimize(k):
 lo,hi,rows,s,d,mask=setup(k);v=lines()[k]
 y=fit(k,'y');a=fit(k,'xfall')
 vnew={k0:v[k0].copy()for k0 in ['y','xfall']}
 vnew['y'][lo:hi+1]=y;vnew['xfall'][lo:hi+1]=a
 return vnew
def evaluate(k):
 lo,hi,rows,s,d,mask=setup(k);v=lines()[k];p=optimize(k)
 orig=np.stack([v[j][lo:hi+1]for j in ('y','xfall')])
 after=np.stack([p[j][lo:hi+1]for j in ('y','xfall')])
 w=float(v['width'][lo])+[.88,.8,.68][v['cat']]
 off=np.array([-2.36,-.8,0,.8,2.36])
 def stats(o):
  b=o[0][:,None]+o[1][:,None]*off
  dd=np.diff(np.diff(b,axis=0)/np.diff(s)[:,None],axis=0)/np.gradient(s)[1:-1,None]
  jj=d[1:-1]<24.
  rate=np.diff(o[1])/np.diff(s)
  return [round(1000*float(x),4)for x in [np.max(abs(dd[jj])),np.sqrt(np.mean(dd[jj]**2)),np.abs(rate).max()]]
 below=[]
 for r in np.linspace(-w,w,15):
  x,z=(v['p'][lo:hi+1]+v['n'][lo:hi+1]*r).T
  below.append(after[0]+after[1]*r-alturas(x,z))
 return dict(k=k,span=[lo,hi],distance=s.tolist(),before=orig.tolist(),after=after.tolist(),prior=stats(orig),next=stats(after),center=round(float(abs(after[0]-orig[0]).max()),5),edge=round(float(np.max(abs(after[0]-orig[0])+w*abs(after[1]-orig[1]))),5),clearance=round(float(np.min(below)),5))
if __name__=='__main__':
 report={}
 for k in dict.fromkeys(c['k']for c in sales):
  a=evaluate(k);report[k]=a
  print(k,a['prior'],a['next'],a['center'],a['edge'],a['clearance'])
 save(D/'rasantes2.json',report)
