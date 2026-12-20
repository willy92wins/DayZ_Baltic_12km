from serpenteo import *
import clarabel as cl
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

def fitbank(c,L,n=153):
 s=np.linspace(0,L,n);q=c(s);T=un(c(s,1));N=cv(T);y=level(s,L)
 rr=np.linspace(0,4,401)
 r,_=widths(c,L,s)
 ss=s[1]-s[0]
 B=np.eye(n);u=np.diff(B,axis=0)/ss;v=np.diff(u,axis=0)/ss;w=np.diff(v,axis=0)/ss
 e=np.zeros((n,2));e[:,0]=-1;e[:,1]=1
 results=[];ms=[];vs=[];caps=[];dsall=[];eqs=[];rhs=[];aa=[]
 for j,m in enumerate((-1,1)):
  # Keep both banks smooth in world space even on the inside of a bend.
  lim=np.minimum(r[j]-.04,np.where(radius(c,s)*m>0,.78/np.maximum(radius(c,s)*m,.001),5.))
  pref=np.minimum(2.42,1.64+.18*np.sin(.53*s+m*1.17)+.20*np.cos(.26*s-1.10)+.54*np.sin(.162*s)**2)
  # retain first and last stream ports
  lim[0]=min(1.284,lim[0]);lim[-1]=min(1.298,lim[-1])
  pref[-1]=lim[-1];pref[0]=lim[0]
  pref=np.minimum(pref,lim+.3)
  ds=np.zeros_like(s);ds[0]=lim[0];ds[-1]=lim[-1]
  mat=[];vec=[]
  for k,o in [(1,B),(.55,u)]:
   mat.append(k*o);vec.append((pref if o is B else np.zeros(len(o)))*k)
  for a,h in [(3.1,v),(5.5,w)]:
   for b in range(2):
    mat.append(a*h*(N[:,b]*m));vec.append(-h@q[:,b]*a)
  F=np.vstack(mat);A=np.vstack([B,-B,u,-u]);b=np.r_[lim,np.full(n,.45),np.full(2*(n-1),.6)]
  ms.append(F);vs.append(np.hstack(vec)-F@ds);caps.append(lim);dsall.append(ds);eqs.append(B[[0,-1]]);aa.append(A);rhs.append(b)
 from scipy.linalg import block_diag
 cap=np.asarray(caps)
 limit=np.minimum(2.42,cap.sum(0)-.02)
 assert limit.min()>=2.41
 res=qp(np.hstack(dsall),block_diag(*ms),np.hstack(vs),block_diag(*eqs),np.vstack([block_diag(*aa),np.hstack([-B,-B])]),np.hstack(rhs+[-limit]))
 return s,res.reshape(2,-1)
def series():
 from suelo51 import aplicar
 aplicar()
 c,L=draw(approx());s,r=fitbank(c,L)
 def ribs(s0):
  return np.stack([np.interp(s0,s,a)for a in r],axis=-1)
 return c,L,ribs
def disp():
 c,L,ribs=series()
 s=np.linspace(0,L,360)
 r=ribs(s)
 q=c(s);N=cv(un(c(s,1)))
 p=q+N*((r[:,1]-r[:,0])*.5)[:,None]
 print('ranges',r.min(0),r.max(0),'width',np.min(r.sum(1)),'depth',(level(s,L)-alturas(*p.T)).min())
 for xo in [p,q+N*r[:,1:],q-N*r[:,:1]]:
  ds=np.r_[0,np.cumsum(lens(np.diff(xo,axis=0)))]
  f=CubicSpline(ds,xo)
  z=np.arange(0,ds[-1],.085)
  phi=np.unwrap(np.arctan2(*np.diff(f(z),axis=0).T))
  print('angles per 2.7m',abs(np.rad2deg(phi[32:]-phi[:-32])).max().round(1))
 for i in range(0,len(s),16):print(*np.r_[s[i],p[i]-orig,r[i],level(s[i],L)-alturas(*p[i])].round(2))
if __name__=='__main__':disp()
