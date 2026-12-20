from perfilT import *
g=np.load(P/'terrenoT.npy')
def Y(p):return at(g,p)
def lip(x):
 # The existing stream ends on a winding seam at X 11405.248 to 11405.565.
 return w0+.25*fade0((x-11401.28)/3.83)
def visibleT():
 old=raw['vista'][raw['vistaid']==idxP[-1]]
 low=shapearea(old)
 slices=np.r_[11380.,np.linspace(11401.28,11405.11,21),11409.]
 cells=[]
 for x,y in zip(slices,slices[1:]):
  p=low.intersection(sh.box(x,6740.,y,6779.))
  for poly in sh.get_parts(sh.constrained_delaunay_triangles(p)):
   q=np.array(poly.exterior.coords)[:3]
   cells.append(np.c_[q[:,0],lip(q[:,0]),q[:,1]])
 t=orient(np.array(cells))
 assert shapearea(t).symmetric_difference(low).area<.001
 return t
def ribbon():
 # Four existing, unique map objects. Keep every tile fixed and share all normals across boundaries.
 groups=[(0.,32.,41),(32.,63.,42),(63.,94.,39),(94.,st[-1],39)]
 u=np.concatenate([np.linspace(x,y,q,endpoint=False)for x,y,q in groups]+[np.array([st[-1]])])
 a,b,rg=detail(u)
 edges=[];alpha=fade0(u/3.2)*fade0((st[-1]-u)/2.8)
 half=np.minimum(.62,.27*np.min(rg,axis=1))
 D=np.min([w0-Y(a+b*(half*i)[:,None])for i in [-1,0,1]],axis=0)
 deep=np.clip(ndi.gaussian_filter1d(ndi.minimum_filter1d(D,size=3),1.1),.18,.365)*(.96+.035*np.cos(.64*u))
 for j,side in enumerate([-1.,1.]):
  w=rg[:,j]
  # Retain gentle shoulders where a root or a bridge leg narrows the available width.
  x=np.arange(0.,8.5,.04)
  sample=a[:,None,:]+b[:,None,:]*side*x[None,:,None]
  beds=Y(sample.reshape(-1,2)).reshape(len(a),-1)
  dist=np.max(np.cumsum(np.cumprod(beds<w0-.008,axis=1),axis=1),axis=1)*.04
  t=ndi.gaussian_filter1d(ndi.minimum_filter1d(dist,size=3),1.07)
  w=np.maximum(.55,np.minimum(w,.90*t+.09*w))
  crest=.112+.035*np.sin(.53*u+3*j)+.019*np.cos(1.13*u+2*j)
  crest*=.48+.52*fade0((w-.5)/1.3)
  knee=.55*w
  h1=.735*deep*(1+.038*np.cos(.66*u+j*2))
  bank=w+crest*(w-knee)/h1
  end=np.maximum(bank+.76,ndi.gaussian_filter1d(ndi.maximum_filter1d(np.minimum(dist,6.35),size=4),1.14)+1.2)
  end=np.maximum(end,w+2.01)
  def point(q,hd):
   v=a+side*b*q[:,None]
   return np.c_[v[:,0],w0+hd,v[:,1]]
  e=point(end,crest+.165)
  f=point(bank,crest)
  h=point(knee,-h1);k=point(.285*w,-deep)
  # Spread the longitudinal spacing in the outer skirts at tight curves.
  for coord in [0,2]:
   e[:,coord]=ndi.gaussian_filter1d(e[:,coord],2.42,mode='nearest')
  for l in [e,f,h,k]:
   hill=Y(l[:,::2])
   touch=fade0((sh.distance(sh.points(l[:,::2]),foundation)-.04)/.59)
   target=l[:,1]
   if l is f:target+=lip(l[:,0])-w0
   if l is e:target=np.minimum(target,hill-.13)
   l[:,1]=alpha*touch*target+(1-alpha*touch)*np.minimum(hill-.24,target)
  edges.append([e,f,h,k])
 m=np.stack([*edges[0],*edges[1][::-1]],axis=1)
 for path in [m[:,0],m[:,-1],m[0],m[-1]]:
  v=path[:-1,None,:]+np.linspace(0,1,71)[None,:,None]*np.diff(path,axis=0)[:,None,:]
  excess=np.maximum(0,(v[:,:,1]-Y(v.reshape(-1,3)[:,::2]).reshape(len(v),-1)).max(1)+.056)
  path[:,1]-=np.maximum(np.r_[0,excess],np.r_[excess,0])
 tri=[];stamp=[]
 for i in range(len(u)-1):
  for j in range(7):
   v=np.array([m[i,j],m[i+1,j],m[i+1,j+1],m[i,j+1]])
   ac=np.linalg.norm(v[0]-v[2]);bd=np.linalg.norm(v[1]-v[3])
   qs=[v[[[0,1,2],[0,2,3]]],v[[[0,1,3],[1,2,3]]]]
   keep=None
   for choice in ([0,1] if ac<bd else [1,0]):
    q=qs[choice]
    if np.min(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])[:,1])>.001:
     keep=q;break
   if keep is None:print('cruce',i,j,round(u[i],1),v[:,::2].round(1).ravel());keep=q
   tri.extend(keep);stamp.extend([u[i]]*2)
 t=np.array(tri);stamp=np.array(stamp);pc=sh.polygons(t[:,:,::2])
 print('solape',sh.area(pc).sum()-sh.union_all(pc).area)
 bins={i:t[(stamp>=x)&(stamp<y)] for i,(x,y,_) in zip(idxP,groups)}
 return t,bins,m,u
def plus(ds,t):
 a=ds.db.copy();v=visibleT()
 for key in ('grava','gravaV'):
  a[key]=np.vstack([a[key],t]);a[key+'id']=np.r_[a[key+'id'],np.full(len(t),idxP[-1])]
 keep=a['vistaid']!=idxP[-1]
 a['vista']=np.vstack([a['vista'][keep],v]);a['vistaid']=np.r_[a['vistaid'][keep],np.full(len(v),idxP[-1])]
 return DB(a,ds.visible)
def audit(df,g,name='t'):
 for n,box in zip(['full','end','pier'],[area,(11403.,6768.,12.),(11356.,6720.,22.)]):
  plan(df,g,*box,685).save(P/(name+n+'.png'))
 for tag,a in [('grava',df.local('lechos',*area)),('water',df.local('laminas',*area))]:pass
 w=river(df,'Z1',g,area)
 p=components(w.buffer(.00015).buffer(-.00015))
 print('componentes',[(round(a.area,3),extent(a))for a in p if a.area>.005][:12])
 print('cuerpo',[(round(sh.Polygon(q).area,3),extent(sh.Polygon(q)))for q in p[0].interiors if sh.Polygon(q).area>.002][:6])
 for d in [.25,.5]:
  print(d,[(round(t.area,3),extent(t))for t in components(p[0].buffer(-d)) if t.area>2][:5])
 pts=c[(s>2.)&(s<st[-1]-1)]
 dep=heights(df.local('laminas',*area),pts)-np.maximum(Y(pts),heights(df.local('lechos',*area),pts))
 print('fondo',np.percentile(dep,[0,10,50,100]),pts[dep.argmin()])
if __name__=='__main__':
 t,b,m,u=ribbon()
 audit(plus(dbs[1],t),g)

