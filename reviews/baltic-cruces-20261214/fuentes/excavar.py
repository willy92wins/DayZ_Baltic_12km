from suyda import *
from scipy.optimize import linprog
def obs(pts,rad=.11):
 x,z,r=win['SU'];db=dbs[0]
 t,b=crop('SU',db)
 return lamina(t,pts),lamina(b,pts)
def openwater():
 g=grid.copy()
 for x in range(8406,8461,6):
  for z in range(7542,7585,6):g[where(x,z)]=2.27
 parts=[river(db,'SU',g) for db in dbs]
 a=components(parts[0].intersection(parts[1]))[0]
 return a,parts
def hilo(w):
 arr=[]
 for x in np.arange(8410,8455.5,.16):
  l=w.intersection(sh.LineString([(x,7542),(x,7584)]))
  z=max(sh.get_parts(l),key=lambda p:p.length)
  arr.append([x,z.centroid.y,z.length])
 return np.array(arr)
def obra():
 w,parts=openwater()
 strip=hilo(w)
 # Stay in the common bed and expose both ends, including the narrow rapid.
 core=np.vstack([strip[:,:2]+np.c_[strip[:,2]*0,k*np.minimum(strip[:,2]*.26,.66)]for k in (0,-1,1)])
 x,z,r=win['SU']
 targets=np.array([(x,z)for z in range(7584,7541,-6)for x in range(8406,8461,6)])
 line=sh.LineString(strip[:,:2]);targets=targets[sh.distance(line,sh.points(targets))<12.5]
 ids=np.array(where(*targets.T));start=grid[tuple(ids)].astype(float);flatid=ids[0]*2048+ids[1]
 assert np.all(np.diff(flatid)>0)
 def mat(p):
  ss,u=nodes(*p.T);q=np.searchsorted(flatid,ss);ok=(ss==flatid[np.minimum(q,len(start)-1)])&(u>1e-10)
  a,h=np.nonzero(ok);H=np.zeros((len(p),len(start)));H[a,q[ok]]=u[ok]
  return H
 c,b=crop('SU',dbs[0]);v,bv=crop('SU',dbs[1])
 water=np.minimum(lamina(c,core),lamina(v,core));soil=lambda p:suelo(grid,*p.T)
 depth=np.clip(water-lamina(b,core),.073,.245)
 HH=mat(core);Y=soil(core)-water+depth
 # Enforce the crown's existing rock footholds by retaining a shallow shelf outside the thread.
 mask=sh.box(8408,7544,8458,7586)
 C=[];T=[];Q=[];E=[]
 for t,gr in [(c,b),(v,bv)]:
  for a,top in [(gr,False),(t,True)]:
   edge=exterior(a,mask,.092)
   h=lamina(a,edge)
   if top:h=np.where(lamina(gr,edge)>h+.003,-80,h+.045)
   keep=(h>0)&(h<4.2);p=edge[keep];floor=h[keep]
   C.append(mat(p));T.append(np.maximum(soil(p)-floor,0));Q.append(p);E+=['W'if top else 'G']*len(p)
 # Keep the transition over the rim of the original stream. Redundant constraints are soft where they cross the same cell.
 C=np.vstack(C);T=np.concatenate(T);Q=np.vstack(Q);E=np.array(E)
 rr=near(wood,8430,7563,33)[:,::2]
 rg=mat(rr);rootlim=np.maximum(soil(rr)-np.maximum(lamina(c,rr),lamina(v,rr))-.08,0)
 # Bound the gradients of both triangle diagonals at every cell affected.
 t=terrain(grid,x,z,45)
 Hs=[mat(t[:,i,::2])for i in range(3)]
 d1=Hs[1]-Hs[0];d2=Hs[2]-Hs[1];m=(np.abs(d1)+np.abs(d2)).sum(1)>0
 A=np.r_[d1[m],d2[m]];B=np.r_[t[m,1,1]-t[m,0,1],t[m,2,1]-t[m,1,1]]
 def goal(y):
  losses=C@y-T
  dd=np.maximum(0,losses)*np.where(E=='W',.98,.33)
  # Local vertical curves instead of a collection of sawteeth.
  grad=A@y-B
  return .34*(grad@grad)+1.2*(y@y)+3.6*(dd@dd),.68*A.T@grad+2.4*y+7.2*C.T@(dd*np.where(E=='W',.98,.33))
 ub=np.maximum(0,start-2.23)
 tests=[(HH,Y),(-rg,-rootlim)]
 for a in np.linspace(0,2*np.pi,12,endpoint=False):
  tt=np.cos(a)*d1[m]+np.sin(a)*d2[m];bb=np.cos(a)*B[:m.sum()]+np.sin(a)*B[m.sum():]
  tests.append((tt,bb-3.98))
 G=np.vstack([u for u,v in tests]);K=np.concatenate([v for u,v in tests]);assert K[~G.any(1)].max()<.0001
 active=set();y=np.zeros(len(start))
 for _ in range(25):
  err=K-G@y
  bad=np.argsort(err)[::-1][:70];active.update(bad[err[bad]>1.e-6])
  j=sorted(active);S=G[j];Rr=K[j]
  result=minimize(goal,y,jac=True,method='SLSQP',bounds=list(zip(ub*0,ub)),constraints=[dict(type='ineq',fun=lambda y:S@y-Rr,jac=lambda y:S)],options={'maxiter':160,'ftol':1.e-8})
  y=result.x
  if (K-G@y).max()<2.e-6:break
 print('solver',result.success,'err',max(K-G@y))
 g=grid.copy();g[tuple(ids)]=start-y
 patch=g[tuple(ids)]
 np.save(P/'su0.npy',g)
 maskgridSU(g)
 for tag in ('W','G'):
  hit=(E==tag)&(C@y-T>.003)
  print(tag,hit.sum(),np.max((C@y-T)[E==tag]),np.round(Q[hit][::max(1,hit.sum()//7)],2).tolist())
 for i in [16832978,16832979]:
  u=np.unique(tri(obj(i).lods[5],pose(i)).reshape(-1,3),axis=0)
  gap=u[:,1]-suelo(g,*u[:,::2].T);print(i,'puntos',len(u),'apoyo',sum(gap<=0),'prof',round(min(gap),3))
 for l,d in enumerate(dbs):
  w=river(d,'SU',g)
  print('unida',l,[wetcheck('SU',w,r)for r in (0,.1,.2,.3,.4,.5)],len(components(w)))
 print('listo')
def maskgridSU(g):
 for z in range(7578,7547,-6):
  print(z,' '.join(('%03d'%round(g[where(x,z)]*100))+('*' if g[where(x,z)]!=grid[where(x,z)]else ' ')for x in range(8406,8461,6)))
if __name__=='__main__':obra()
