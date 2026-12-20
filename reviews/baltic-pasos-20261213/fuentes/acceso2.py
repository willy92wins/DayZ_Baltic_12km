from sellar import *
from scipy.sparse.csgraph import dijkstra
def choose(k):
 c,v,b=data(k);x,z,r=win[k];lock=blocked(win[k])
 i,j=where(x,z);s=int(np.floor((r-5)/6))
 i,j=np.mgrid[i-s:i+s+1,j-s:j+s+1].reshape(2,-1)
 pts=np.column_stack([j*6,12282-i*6]);ids=i*2048+j
 w=wet(c,grid,b,win[k]);wv=wet(v,grid,b,win[k])
 a,d=sides(w,k);in1,in2=sides(wv,k)
 a,d=a.intersection(in1).difference(lock),d.intersection(in2).difference(lock)
 h=grid[i,j];u=sh.points(pts)
 da,db=sh.distance(u,a),sh.distance(u,d)
 l1=grade(k,pts,0);l2=grade(k,pts,1)
 base=np.minimum(l1,l2)
 rr=near(wood,x,z,r)[:,::2];roots=cKDTree(rr).query(pts)[0]
 mask=~freeze[i,j]&(h>1.035)
 def budget(q,lvl):
  st,wt=stencil(q);cap=np.maximum(0,suelo(grid,*q.T)-lvl)
  bound=np.full(grid.size,10.)
  np.minimum.at(bound,st.ravel(),(cap[:,None]/np.maximum(wt,1e-11)).ravel())
  return h-bound[ids]
 shore=np.maximum.reduce([budget(samples(p.boundary.intersection(lock.buffer(.001)),.15),heights(t,samples(p.boundary.intersection(lock.buffer(.001)),.15))+.0015)for t,p in [(c,w),(v,wv)]])
 trees=budget(rr,grade(k,rr,1)+.07)
 limit=np.maximum(trees,shore)
 # Feasibility at a shared rooted edge, not just at a single lowered vertex.
 st,wt=stencil(rr);h0=suelo(grid,*rr.T)
 invalid=np.zeros(grid.size,dtype=bool);invalid[ids]=True
 def table(nodes,extra):
  bound=np.zeros(grid.size)
  bound[ids]=np.maximum(0,h-(base-extra))
  fail={}
  for n,m,cap in zip(st,wt,np.maximum(0,h0-grade(k,rr,1)-.078)):
   ii=np.flatnonzero(invalid[n]&(m>1e-8))
   for j0 in ii:
    for j1 in ii:
     if j1<=j0:continue
     first,last=n[j0],n[j1]
     if m[j0]*bound[first]+m[j1]*bound[last]>cap+1e-6:
      fail[(int(first),int(last))]=True
  return set(fail)
 print(k,'libre',a.distance(d),'altura',h.max(),'salidas')
 log=[]
 for lip in [.08,.12,.17]:
  bad=table(ids,lip)
  viable=mask&(limit<=base-lip)
  # Also include the inner nodes of the original inlets without lowering them.
  viable|=mask&(h<base-.02)&(np.minimum(da,db)<1.85)
  aa=np.flatnonzero(viable&(da<5.7));bb=np.flatnonzero(viable&(db<5.7))
  u0=np.arange(len(h));starts=[];ends=[];vals=[]
  for gap in [1,2*s+1,2*s+2]:
   a0,b0=u0[gap:],u0[:-gap];ll=np.linalg.norm(pts[a0]-pts[b0],axis=1)
   ok=viable[a0]&viable[b0]&(ll<9)&np.array([(int(i0),int(j0)) not in bad for i0,j0 in zip(ids[b0],ids[a0])])
   a0,b0,ll=a0[ok],b0[ok],ll[ok]
   ra=np.maximum(0,4.0-roots)**2
   aim=sh.LineString([(6130,4418),(6124,4440),(6114,4453),(6095,4470),(6082,4486),(6060,4499),(6049,4496),(6024,4497),(6006,4501),(5980,4515),(5964,4531),(5948,4531),(5929,4531)])
   pen=ra*.63+np.maximum(0,h-base)**1.35+np.maximum(0,6.45-sh.distance(u,lock))**1.5*4+(sh.distance(u,aim)/5)**2
   effort=ll*(1.+.5*(pen[a0]+pen[b0]))
   starts.extend([a0,b0]);ends.extend([b0,a0]);vals.extend([effort,effort])
  mat=sparse.csr_matrix((np.hstack(vals),(np.hstack(starts),np.hstack(ends))),shape=(len(h),len(h)))
  ds,pred=dijkstra(mat,indices=aa,return_predecessors=True)
  dmin=ds[:,bb]+da[aa,None]+db[None,bb]
  if not dmin.size or not np.isfinite(dmin).any():
   print('sin paso',lip,len(aa),len(bb));log.append(dict(margen=lip,ruta=None));continue
  si,ei=np.unravel_index(np.argmin(dmin),dmin.shape)
  rec=[bb[ei]]
  while rec[-1]!=aa[si]:rec.append(pred[si,rec[-1]])
  way=pts[rec[::-1]];length=sh.LineString(way).length
  print('cadena',lip,len(aa),len(bb),len(rec),round(length,1),way[:3].tolist(),way[-3:].tolist(),'bajada',round(max(h[rec]-base[rec]),2))
  log.append(dict(margen=lip,longitud=length,ruta=way))
 return log
if __name__=='__main__':save(P/'desvio2.json',{k:choose(k)for k in ['SA']})
