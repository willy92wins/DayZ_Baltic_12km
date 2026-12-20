from base_rio import *
import time
def terrain(g,x,z,r):
 i,j=np.mgrid[max(0,int(np.floor((12282-z-r)/6))):min(2047,int(np.ceil((12282-z+r)/6))),max(0,int(np.floor((x-r)/6))):min(2047,int(np.ceil((x+r)/6)))]
 i=i.ravel()[:,None]+[0,0,1,1];j=j.ravel()[:,None]+[0,1,0,1]
 q=np.stack([6*j,g[i,j],12282-6*i],axis=2)
 return q[:,[0,1,3,0,2,3],:].reshape(-1,3,3)
def clip_plane(water,floor,eps,above=True):
 # Pairs of planar triangles. The depth is affine on every convex overlap.
 # Select only the part where water is above soil (or below gravel).
 wp=sh.polygons(water[:,:,::2]);fp=sh.polygons(floor[:,:,::2])
 a,b=sh.STRtree(fp).query(wp)
 polys=sh.intersection(wp[a],fp[b])
 ok=sh.area(polys)>1e-10
 a,b,polys=a[ok],b[ok],polys[ok]
 if not len(polys):return a,polys
 eq1,eq2=eq(water),eq(floor)
 coef=eq1[a]-eq2[b];coef[:,2]-=eps
 if not above:coef=-coef
 coords,reverse=sh.get_coordinates(polys,return_index=True)
 val=np.einsum('ij,ij->i',coords,coef[reverse,:2])+coef[reverse,2]
 assert (np.diff(reverse)>=0).all()
 loc=np.r_[0,np.flatnonzero(np.diff(reverse))+1,len(coords)]
 assert len(loc)==len(polys)+1
 low=np.minimum.reduceat(val,loc[:-1]);high=np.maximum.reduceat(val,loc[:-1])
 cuts=np.flatnonzero((low<0)&(high>0))
 for j in cuts:
  f=val[loc[j]:loc[j+1]];u=coords[loc[j]:loc[j+1]]
  points=[]
  for ix in range(1,len(f)):
   if (f[ix-1]>0)!=(f[ix]>0):
    points.append(u[ix-1]+(u[ix]-u[ix-1])*f[ix-1]/(f[ix-1]-f[ix]))
   if f[ix]>0:points.append(u[ix])
  polys[j]=Polygon(points) if len(points)>=3 else Polygon()
 valid=(high>0)&(sh.area(polys)>1e-10)
 return a[valid],polys[valid]
def flat(t):
 x=t[:,:,0];z=t[:,:,2]
 return t[np.abs((x[:,0]-x[:,2])*(z[:,1]-z[:,2])-(x[:,1]-x[:,2])*(z[:,0]-z[:,2]))>1e-9]
def join(parts):
 p=sh.union_all(parts,grid_size=.00001)
 if p.geom_type=='GeometryCollection':p=sh.union_all([g for g in sh.get_parts(p)if g.area>0],grid_size=.00001)
 return p
def wet(w,g,b,rng,eps=.001,sea=False):
 x,z,r=rng;t=terrain(g,x,z,r);w=flat(w);b=flat(b)
 clip=sh.box(max(0,x-r),max(0,z-r),min(12282,x+r),min(12282,z+r))
 if sea:
  # Two sea-plane triangles avoid merging an inland pond and a neighbouring low by construction.
  q=np.array([[x-r,.75,z+r],[x+r,.75,z+r],[x-r,.75,z-r],[x+r,.75,z-r]])
  w=q[[[0,1,3],[0,2,3]]]
  t=t[np.min(t[:,:,1],axis=1)<.75]
  b=b[np.max(b[:,:,1],axis=1)>.75-eps]
 if not len(w) or not len(t):return Polygon()
 idx,parts=clip_plane(w,t,eps)
 if not len(idx):return Polygon()
 if len(b):
  bi,bparts=clip_plane(w,b,eps,False)
  if len(bi):
   u=np.intersect1d(idx,bi)
   for i in u:
    mask=idx==i
    parts[mask]=sh.difference(parts[mask],join(bparts[bi==i]),grid_size=.00001)
 return join(parts).intersection(clip)
def components(p):
 return sorted([q for q in sh.get_parts(p) if q.area>.00005],key=lambda q:-q.area)
def get(db,g,rng):
 x,z,r=rng
 t,ids=db.local('laminas',x,z,r,True)
 b=db.local('lechos',x,z,r)
 w=wet(t,g,b,rng)
 sea=wet(t,g,b,rng,sea=True)
 return w,sea
def serial(zone,wx,sea):
 return dict(n=[q['n']for q in zone],limite=bounds(zone,96),agua=wx.wkb_hex,bajo=sea.wkb_hex)
def readw(k,folder='antes'):
 q=read(U/folder/(str(k)+'.json'))
 return sh.from_wkb(q['agua']),sh.from_wkb(q['bajo'])
def study(folder='antes',g=g0,db=None):
 if db is None:db=Inventory()
 start=time.monotonic()
 (U/folder).mkdir(exist_ok=True)
 for j,p in enumerate(zones1):
  out=U/folder/(str(p[0]['n'])+'.json')
  if out.exists():continue
  rng=bounds(p,96)
  w,s=get(db,g,rng)
  assert w.is_valid and s.is_valid
  save(out,serial(p,w,s))
  if j%8==0:print(j,stem(p),len(components(w)),len(components(s)),round(time.monotonic()-start,1))
 print('fin',round(time.monotonic()-start,1))
if __name__=='__main__':study()
