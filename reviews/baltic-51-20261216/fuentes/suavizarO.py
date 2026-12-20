from anclas import *
import firme
key='O-H'
def variant(k,ym=.0021,mm=.00030,w=1.,stable=2.,tr=0.):
 lo,hi,rows,s,dist,mask=setup(k)
 v=lines()[k];ss=s-s[0];j=np.eye(len(s));d1=np.diff(j,axis=0)/np.diff(ss)[:,None]
 d2=np.diff(d1,axis=0)/np.gradient(ss)[1:-1,None]
 d3=np.diff(d2,axis=0)/np.diff(ss[1:-1])[:,None]
 d4=np.diff(d3,axis=0)/np.gradient(ss)[2:-2,None]
 base=optimize(k)
 orig=v['y'][lo:hi+1];y=base['y'][lo:hi+1];roll=base['xfall'][lo:hi+1]
 fixed=mask|(dist<stable)|np.isin(np.arange(lo,hi+1),[r[side]for r in rows for side in ('a','b')])
 delta=np.interp(dist,[0,1.3,1.95,2.4,4,8,15,28,40,47],[0,.0007,.00155,.0029,.008,.022,.042,.049,.036,.012])
 m=~fixed
 weight=np.interp(dist,[0.,4.,14.,21.,37.,46.],[.82,.91,1.20,1.15,.88,.84])
 F=np.vstack((j,2.2*d1,w*1050*d2*weight[1:-1,None],w*6400*d3,w*8100*d4))
 b=np.concatenate((np.zeros(len(j)+len(d1)),-F[len(j)+len(d1):]@y))
 val=np.interp(ss[1:-1]+s[0],[s[0],220.,229.,242.,258.,268.,272.,280.,300.,311.,s[-1]],[.00245,.00108,.00066,.00105,.00103,.00112,.00138,ym,ym,.00192,.00245])
 a=np.arange(1,len(s)-1)
 use=(~mask[a])
 A=np.vstack([d1,-d1,d2[use],-d2[use],j[m],-j[m]])
 h=np.hstack([np.full(len(d1),.059)]*2+[val[use],val[use],orig[m]+delta[m],-orig[m]+delta[m]])
 if mm:
  use=~mask[1:-2]&~fixed[1:-2]
  A=np.vstack([A,d3[use],-d3[use]])
  h=np.hstack([h,np.full(2*sum(use),mm)])
 value=qp(y,F,b,j[fixed],A,h)
 value[fixed]=y[fixed]
 X=base['y'].copy();X[lo:hi+1]=value
 R=base['xfall'].copy()
 if tr:
  b0=R[lo:hi+1];fixed=mask|(dist<5.4)
  m=~fixed
  F=np.vstack([j,d1*193,d2*1910,d3*9540])
  b=np.concatenate([np.zeros(len(j)),-F[len(j):]@b0])
  A=np.vstack([j[m],-j[m],d1,-d1])
  h=np.hstack([np.minimum(0,b0[m]+tr),np.minimum(.029551,-b0[m]+tr),np.full(2*len(d1),.00087)])
  rn=qp(b0,F,b,j[fixed],A,h)
  rn[fixed]=b0[fixed];R[lo:hi+1]=rn
 return dict(y=X,xfall=R)
def eval0(k,spec,new):
 v=lines()[k];s=v['s'];org=optimize(k)
 y=new['y'];a=new['xfall']
 D=lambda b:np.diff(b,axis=0)/np.diff(s)[:,None]
 near=np.logical_or(abs(s-231.513)<32,abs(s-273.544)<32)
 h=y[:,None]+a[:,None]*[-2.36,-1.48,0,1.48,2.36]
 dd=np.diff(D(h),axis=0)/np.gradient(s)[1:-1,None]
 changes=np.diff(dd,axis=0)/np.diff(s[1:-1])[:,None]
 score=np.r_[np.max(abs(y-org['y'])),np.max(abs(a-org['xfall']))*2.36,np.max(abs(dd[near[1:-1]])),np.max(abs(dd[near[1:-1],2])),np.max(abs(changes[near[1:-2]]))]
 c=s[1:-1]
 vals=[float(np.ptp(dd[(abs(c-273.54)<15),i]))for i in [1,3]]
 print(spec,np.round(1000*score,4),np.round(1000*np.asarray(vals),4))
if __name__=='__main__':
 eval0(key,'K',optimize(key))
 for st in [2.1,1.6]:
  for mm in [.00031,.00024]:
   for ym in [.00216,.00205,.00195,.00186,.00177,.00165]:
    for tr in [.004,0.]:
     try:ans=variant(key,ym,mm,1.,st,tr)
     except AssertionError:continue
     eval0(key,(st,mm,ym,tr),ans)
