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
def visual(i):
 if i==idxP[-1]:return visibleT()
 t=raw['vista'][raw['vistaid']==i]
 if i==idxP[0]:
  # The recessed western join already has water contact, but the flow sheet dips below its bed.
  p=shapearea(t)
  gap=sh.box(11321.605,6696.43,11322.59,6699.83).difference(p)
  assert shapearea(raw['agua'][raw['aguaid']==19397773]).buffer(.002).covers(gap)
  q=np.stack([np.array(f.exterior.coords)[:3]for f in sh.get_parts(sh.constrained_delaunay_triangles(gap))])
  return np.vstack([t,orient(np.insert(q,1,w0,axis=2))])
 return t
def ribbon():
 # Four existing, unique map objects. Keep every tile fixed and share all normals across boundaries.
 groups=[(0.,32.,35),(32.,63.,35),(63.,94.,35),(94.,st[-1],35)]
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
  t=ndi.gaussian_filter1d(ndi.minimum_filter1d(dist,size=5),1.22)
  w=np.maximum(.55,np.minimum(w,.91*t+.13*w))
  crest=.112+.035*np.sin(.53*u+3*j)+.019*np.cos(1.13*u+2*j)
  if j==0:
   w-=.37*np.exp(-((u-63.)/2.5)**2)+.325*np.exp(-((u-32.)/2.4)**2)
   w-=.29*np.exp(-((u-119.)/2.1)**2)
  else:
   w-=.35*np.exp(-((u-30.5)/2.3)**2)
  w=np.maximum(.47,w)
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
 # Carry the inside of the first elbow past the little dry tongue.
 def guide(k,steps):
  a0=np.array(steps);ind=(u>=a0[0,0])&(u<=a0[-1,0])
  q=CubicSpline(a0[:,0],a0[:,1:],bc_type='natural')(u[ind])
  m[ind,k]=q
 guide(0,[[0,11317.3,1.71,6699.3],[1.55,11317.7,1.71,6701.6],[3.1,11318.9,1.71,6703.86],[5,11321.84,1.71,6705.],[7.2,11324.5,1.71,6706.8]])
 guide(1,[[0,11318.9,1.08,6697.58],[.72,11319.48,1.67,6698.07],[1.65,11320.1,1.87,6698.43],[3.1,11321.87,1.74,6699.49],[4.5,11323.0,1.63,6700.78],[6.3,11324.46,1.59,6701.99],[7.4,11325.49,1.56,6702.53],[8.47,11326.58,1.53,6703.07]])
 guide(2,[[0,11319.32,1.01,6696.98],[1.65,11321.45,1.26,6697.66],[3.1,11322.87,1.26,6698.6],[5.3,11324.61,1.23,6700.74]])
 guide(6,[[116.8,11404.18,1.78,6765.96],[118.5,11405.21,1.92,6766.54],[120,11406.23,1.91,6767.32],[121.4,11407.11,1.79,6767.85],[123,11408.22,1.95,6768.66]])
 guide(7,[[113.8,11404.18,1.77,6762.03],[115.7,11405.98,1.81,6762.92],[116.8,11406.8,1.85,6763.6],[118.5,11407.59,1.96,6764.5],[120.,11408.23,1.98,6765.45],[121.4,11408.84,1.99,6766.27],[123.,11409.34,2.,6767.84]])
 guide(1,[[117.8,11401.32,1.63,6769.9],[119.3,11402.95,1.72,6770.82],[120.7,11404.62,1.95,6771.4],[121.42,11405.37,1.97,6772.36],[123,11406.34,1.92,6773.56]])
 guide(6,[[36.3,11351.2,1.58,6716.43],[38.,11351.59,1.56,6717.96],[39.35,11352.33,1.58,6719.02],[40.46,11353.32,1.51,6719.24],[42.2,11355.11,1.49,6719.27]])
 guide(1,[[48.,11360.92,1.50,6720.71],[49.1,11362.,1.54,6720.66],[50.55,11363.35,1.57,6720.96],[51.57,11363.97,1.56,6721.66],[52.55,11364.3,1.55,6722.72]])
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
   assert keep is not None,(i,j,u[i],v)
   tri.extend(keep);stamp.extend([u[i]]*2)
 t=np.array(tri);stamp=np.array(stamp);pc=sh.polygons(t[:,:,::2])
 assert abs(sh.area(pc).sum()-sh.union_all(pc).area)<1.e-6
 assert sh.area(sh.intersection(pc,blocked15)).sum()<1.e-7
 bins={i:t[(stamp>=x)&(stamp<y)] for i,(x,y,_) in zip(idxP,groups)}
 return t,bins,m,u
def plus(ds,t):
 a=ds.db.copy();v=visibleT()
 for key in ('grava','gravaV'):
  a[key]=np.vstack([a[key],t]);a[key+'id']=np.r_[a[key+'id'],np.full(len(t),idxP[-1])]
 v=np.vstack([visual(idxP[0]),v]);keep=~np.isin(a['vistaid'],[idxP[0],idxP[-1]])
 a['vista']=np.vstack([a['vista'][keep],v]);a['vistaid']=np.r_[a['vistaid'][keep],np.full(len(v),idxP[-1])]
 return DB(a,ds.visible)
def audit(df,g,name='t'):
 for n,box in zip(['full','end','pier'],[area,(11403.,6768.,12.),(11356.,6720.,22.)]):
  plan(df,g,*box,685).save(P/(name+n+'.png'))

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
 from medir import metric
 a=plus(dbs[1],t)
 metric(a,g)
 for x,z,r in [(11322,6698,9),(11345,6714,7),(11405,6769,6)]:plan(a,g,x,z,r,484).save(P/('h'+str(x)+'.png'))
 audit(a,g,'h')

