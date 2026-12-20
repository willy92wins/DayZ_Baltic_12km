from dibujo import *
import scipy.sparse.csgraph as csgr
from scipy.interpolate import interp1d
def rings(a):
 # Subdivide using the NW-SE diagonal of the native grid. A label per crossed edge joins incident cells.
 wet=a>0
 diag=wet[:-1,:-1]!=wet[1:,1:]
 ea=wet[:-1,:-1]!=wet[:-1,1:]; eb=wet[:-1,:-1]!=wet[1:,:-1]
 i,j=np.nonzero(diag|ea|eb)
 v=np.c_[a[i,j],a[i,j+1],a[i+1,j+1],a[i+1,j]]
 n=a.shape[1];t=i*n+j
 ids=np.c_[t,t+1,t+n+1,t+n]
 vi=v[:,[0,1,2,0,2,3]].reshape(-1,3)
 ix=ids[:,[0,1,2,0,2,3]].reshape(-1,3)
 pos=vi>0;mask=pos.any(1)&~pos.all(1)
 b=ix[mask];b1=b[:,[1,2,0]]
 yes=pos[mask]!=pos[mask][:,[1,2,0]]
 r,u=np.minimum(b[yes],b1[yes]),np.maximum(b[yes],b1[yes])
 edges,rev=np.unique(r.astype('i8')*a.size+u,return_inverse=True)
 x=edges//a.size;y=edges%a.size;rev=rev.reshape(-1,2)
 pts=np.c_[x%n,x//n]+(np.c_[y%n,y//n]-np.c_[x%n,x//n])*(a.ravel()[x]/(a.ravel()[x]-a.ravel()[y]))[:,None]
 graph=sparse.csr_matrix((np.ones(len(rev)),(rev[:,0],rev[:,1])),shape=(len(x),len(x)))
 g=graph+graph.T
 seen=np.zeros(len(x),bool)
 for ix in [np.flatnonzero(g.getnnz(axis=1)==1),np.arange(len(x))]:
  for key in ix:
   if seen[key]:continue
   order=csgr.depth_first_order(g,key,return_predecessors=False)
   seen[order]=True
   if len(order)>5:yield pts[order]
def energy(a,scale):
 score=0.
 for q in rings(a):
  t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]*scale
  if t[-1]<12:
   score+=.17;continue
  s=np.linspace(6,t[-1]-6,int((t[-1]-12)*3)+2)
  p=np.stack([np.interp(s+x,t,q[:,j])for x in [-6,-2.45,0,2.45,6]for j in (0,1)]).reshape(5,2,-1)
  for l,w in [(2,1.),(1,.51)]:
   u=p[2]-p[2-l];v=p[2+l]-p[2]
   c=1-(u*v).sum(0)/np.maximum(1.e-6,np.sqrt((u*u).sum(0)*(v*v).sum(0)))
   score+=w*((c**2+.09*c).sum()+2.1*(c**3).max(initial=0))
 return score
def contour(k,box,h):
 x,z,r=box;radius=round(r+4)
 n=radius*8+1;step=.25
 # Coarse and fine observations share native faces; the search itself uses a 25 cm stencil.
 xx,zz=np.meshgrid(x+np.linspace(-radius,radius,n),z-np.linspace(-radius,radius,n))
 samples=[]
 for d in dbs:
  a,b=crop(k,d)
  level=raster(a[sel(a,x,z,radius)],x,z,step,n)
  bed=raster(b[sel(b,x,z,radius)],x,z,step,n)
  samples.append(np.where(bed<level-.001,level-.001,-10.))
 orig=suelo(h,xx,zz)
 a0=samples[1]-orig
 a1=np.minimum(*samples)-orig
 # Preserve a conservative path through the existing corridor by protecting its medial line and neighbouring wet cells.
 dist=nd.distance_transform_edt(a1>0)*step
 ridge=(dist>=.75)&(dist>=nd.maximum_filter(dist,3))
 tube=nd.distance_transform_edt(~ridge)*step<=.70
 return xx,zz,a0,a1,tube
def restrictions(k):
 x,z,r=win[k];l=line(k)
 i,j=where(x,z);s=int(np.ceil(r/6))+1
 i,j=np.mgrid[i-s:i+s+1,j-s:j+s+1].reshape(2,-1)
 pts=np.column_stack([j*6,12282-i*6]);ok=(sh.distance(l,sh.points(pts))<11.3)&~freeze[i,j]
 ids=i[ok]*2048+j[ok];pts=pts[ok]
 base=grid.ravel()[ids].astype(float)
 def matrix(p):
  ss,u=nodes(*p.T);q=np.searchsorted(ids,ss);ok=(ss==ids[np.minimum(q,len(ids)-1)])&(u>1e-10);a,h=np.nonzero(ok)
  return sparse.csr_matrix((u[ok],(a,q[ok])),shape=(len(ss),len(ids)))
 objectives=[];cons=[]
 def guard(p,bound,lab):
  if not len(p):return
  A=matrix(p);ok=(A.getnnz(axis=1)>0)&(bound>-.86)
  if ok.any():cons.append((A[ok],np.minimum(0,bound[ok]),lab,p[ok]))
 box=sh.box(x-r+4,z-r+4,x+r-4,z+r-4)
 lock=blocked(win[k]);rr=near(wood,x,z,r)[:,::2]
 protect=set()
 for db in dbs:
  t,b=crop(k,db);w=initial(k,db.visible)
  if len(rr):guard(rr,heights(t,rr)+.074-suelo(grid,*rr.T),'roots')
  q=exterior(t,box,.045)
  y=heights(t,q);foot=heights(b,q)
  guard(q,np.where(foot<y+.001,y+.043,-80)-suelo(grid,*q.T),'edge')
  if len(b):
   q=exterior(b,box,.055)
   y=heights(b,q);h=suelo(grid,*q.T)
   guard(q,np.where(h>=y-.001,y+.038,-80)-h,'toe')
  q=samples(w.boundary.intersection(lock.buffer(.005)).intersection(box),.12)
  if len(q):
   mat=matrix(q);protect.update(mat.indices)
  q=samples(lock.boundary.intersection(box),.10)
  y=heights(t,q);h=suelo(grid,*q.T)
  guard(q,np.where(h>=y-.001,y+.012,-80)-h,'lock')

 G=sparse.vstack([a for a,*_ in cons]).tocsr();C=np.concatenate([q for _,q,*_ in cons])
 return ids,protect,G,C
def optimize(k):
 h=np.load(P/(k+'1.npy'));ids,protect,G,C=restrictions(k)
 updates=h.ravel()[ids].astype(float)-grid.ravel()[ids]
 print(k,'constraints',np.max(C-G@updates))
 G=G.tocsc()
 for x,z,r in spots[k]:
  xx,zz,vis,common,keep=contour(k,(x,z,r),h)
  orig=vis.copy();depth=common.copy()
  coord=np.c_[ids%2048*6,12282-ids//2048*6]
  near=np.flatnonzero((np.abs(coord-[x,z]).max(1)<r-2)&(sh.distance(line(k),sh.points(coord))<8.5))
  winner=energy(vis,.25)
  print('inicio',x,len(near),round(winner,2))
  for step in [.155,.054,.022]:
   for i in near:
    if i in protect:continue
    ix=ids[i];X,Z=coord[i];base=float(h.flat[ix])
    u=(xx-X)/6;v=(zz-Z)/(-6)
    weight=np.maximum(0,1-np.maximum(np.maximum(abs(u),abs(v)),abs(u-v)))
    if not ((weight>0)&(abs(vis)<.20)).any():continue
    sel0=weight>1.e-8
    gm=G[:,i].toarray().ravel();rows=gm>1.e-6
    minimum=max(-.62-updates[i],np.max((C-G@updates)[rows]/gm[rows],initial=-2))
    peak=min(.51-updates[i],np.min(((common-np.minimum(depth*.68,.059))/np.maximum(weight,.00001))[keep&sel0],initial=2.))
    best=0.;cost=winner
    for inc in np.unique(np.clip(np.array([-2,-1,1,2])*step,minimum,peak)):
     if abs(inc)<.005 or inc<minimum-.000001:continue
     value=vis-weight*inc
     if np.sum((value>0)!=(orig>0))>520:continue
     # Avoid changing the sign of a cell's wet core just to reduce curvature.
     if inc>0 and (weight[vis>0].max(initial=0)>.99) and np.max(value[weight>.99],initial=-4)<.07:continue
     change=energy(value,.25)
     before=np.sum((vis>0)!=(orig>0))
     after=np.sum((value>0)!=(orig>0))
     candidate=change+.023*(after-before)+2.3*((updates[i]+inc)**2-updates[i]**2)
     if candidate<cost-.015:cost=candidate;best=inc
    if best:
     h.flat[ix]+=best;updates[i]+=best
     vis-=weight*best;common-=weight*best;winner=energy(vis,.25)
  print('fin',x,round(winner,2))
 np.save(P/(k+'3.npy'),h)
 enfocar(k,h,'tres',n=326)
 print('giro',mark(k,h))
 a,b=[river(d,k,h)for d in dbs]
 print('paso',[(erosion,wetcheck(k,a.intersection(b),erosion)) for erosion in [.0,.6,.75]])
 print('lock',[w.symmetric_difference(initial(k,i)).intersection(blocked(win[k])).area for i,w in enumerate((a,b))])
if __name__=='__main__':
 for k in ('LE','SA'):optimize(k)
