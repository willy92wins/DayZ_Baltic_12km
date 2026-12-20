from curva import *
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
paths={
'LE':[(5640,5413),(5640,5408),(5642,5404),(5650,5398),(5659,5394),(5667,5394),(5676,5389),(5685,5384),(5687,5378),(5682,5376),(5682,5372),(5681,5369)],
'VR':[(5130,5838),(5125,5833.4),(5119,5831),(5118,5826),(5115,5821),(5108,5819.5),(5095,5820.7),(5086,5820),(5082,5818),(5081,5814)],
'SA':[(6127,4412),(6132,4417),(6130,4424),(6121,4434),(6119,4446),(6107,4453),(6100,4465),(6078,4487),(6060,4499),(6048,4501),(6039,4504),(6033,4496),(6024,4495),(6012,4501),(6001,4506),(5991,4508),(5982,4512),(5966,4528),(5954,4530),(5944,4535),(5934,4530),(5928,4525)],
'Z1':[(1431,1161.8),(1426,1165),(1414,1167),(1401,1164),(1397,1154),(1393,1141),(1390,1129),(1393,1118),(1392,1110)]}
levels={'LE':[(2.294,1.95),(2.364,1.95)],'VR':[(2.291,2.406),(2.541,2.406)],'Z1':[(2.65,1.792),(2.65,2.042)],'SA':[(3.05,2.27),(3.05,2.49)]}
def centre(k):
 a=np.array(paths[k])
 u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
 return CubicSpline(u,a,bc_type='natural')(np.linspace(0,u[-1],int(u[-1]*5)+1))
def grade(k,q,v=0):
 a,b=levels[k][v];l=sh.LineString(centre(k))
 t=sh.line_locate_point(l,sh.points(q))
 if k=='LE':return a+(.0+2.172-a)*np.clip((t-8)/(l.length-12),0,1)
 return a+(b-a)*np.clip((t-8)/(l.length-16),0,1)
def patch(k,t,v):
 l=sh.LineString(centre(k));old=boundary(t)
 box=l.buffer(11.,quad_segs=3,cap_style='round')
 # Stay within the free area, including at the existing channel edge.
 f=box.difference(blocked(win[k])).difference(old)
 if k=='VR':
  # Terminate on the dry crown of the gravel up to the original stream.
  crop=sh.Polygon([(5100,5839.12),(5124.5,5839.12),(5126.8,5839.7),(5133,5839.7),(5133,5860),(5100,5860)])
  f=f.difference(crop)
 x,z,a,b=f.bounds
 i,j=np.mgrid[int(x//3):int(a//3)+1,int(z//3):int(b//3)+1].reshape(2,-1)*3.
 parts=sh.intersection(sh.box(i,j,i+3,j+3),f,grid_size=.00001)
 tri=sh.get_parts(sh.constrained_delaunay_triangles(parts[sh.area(parts)>.00001]))
 tri=tri[sh.area(tri)>.000002]
 pts=sh.get_coordinates(tri).reshape(-1,4,2)[:,:3].reshape(-1,2)
 y=grade(k,pts,v);mask=heights(t,pts)
 if k=='VR' and v==1:
  u,z0=pts.T
  # The existing visual apron is above contact. Taper only outside it.
  alpha=np.clip((z0-5835.55)/3.41,0,1)*np.clip((5127.41-u)/2.30,0.,1.)
  y=(1-alpha)*y+alpha*2.293
 y[mask>0]=mask[mask>0]
 if k=='LE':
  x,z=pts.T
  y=np.where((abs(x-5682)<.01)&(abs(z-5370)<.01),2.154,y)
  # A tapered apron inside the free opening. Existing level at all joins.
  # Replace local corner in the donor, not the existing water under an overlapping sheet.
  q=np.array([[5682,2.154,5370],[5685,1.95,5370],[5685,1.95,5367],[5682,1.95,5367],[5679,1.95,5367],[5679,1.95,5370],[5679,1.95,5373],[5682,2.18,5373]])
  apr=q[[[0,1,2],[0,2,3],[0,3,4],[0,4,5],[0,5,6],[0,6,7]]]
  y=np.where((abs(x-5682)<.01)&(abs(z-5373)<.01),2.18,y)
  y=np.where((abs(x-5682)<.01)&(abs(z-5376)<.01),2.19,y)
  apr=np.vstack([apr,np.array([[[5679,1.95,5373],[5682,2.18,5373],[5682,2.19,5376]],[[5679,1.95,5373],[5682,2.19,5376],[5679,1.95,5376]]])])
  orig=orient(np.column_stack([pts[:,0],y,pts[:,1]]).reshape(-1,3,3))
  return np.vstack([orig,orient(apr)])
 return orient(np.column_stack([pts[:,0],y,pts[:,1]]).reshape(-1,3,3))
def bedprofile(k,p):
 # Only the dry ribbon leading out through the two end caps. Retain the old floor in the existing stream.
 if k=='LE':
  x,z=p.T;d=np.abs(x-5640.-.10*np.maximum(0,5408-z));w=np.clip((5411.2-z)/1.9,0,1)
  return 1.80+.041*d*d, w*np.clip((5.6-d)/2.,0,1)
 if k=='VR':
  x,z=p.T;u=sh.LineString(centre(k));s=sh.line_locate_point(u,sh.points(p))
  d=sh.distance(u,sh.points(p))
  return 2.068+.013*d*d,np.clip((11.5-d)/5.5,0,1)*np.clip((s-.4)/1.9,0,1)*np.clip((27.-s)/6.,0,1)
def gravel(k,b):
 if k not in ('LE','VR'):return b
 a=b.copy()
 q=a.reshape(-1,3);v,f=bedprofile(k,q[:,::2]);q[:,1]-=np.maximum(q[:,1]-v,0)*f
 if k=='VR':
  x,z=q[:,::2].T
  w=np.clip((5122-x)/5.45,0,1)*np.clip((z-5823)/4.3,0,1)*np.clip((5842-z)/5.0,0,1)*np.clip((x-5108)/3.0,0,1)
  q[:,1]-=np.minimum(.49*w,np.maximum(0,q[:,1]-2.07))
  # No adjustment of any vertex belonging to a triangle over a protection.
  src=data(k)[2]; mask=blocked(win[k])
  locked=src[sh.intersects(sh.polygons(src[:,:,::2]),mask)].reshape(-1,3)
  if len(locked):
   at=cKDTree(locked).query(b.reshape(-1,3))[0]<.0001
   q[at]=b.reshape(-1,3)[at]
  # Retain buried shoulders outside the cut and ease into the unchanged bank.
  original=b.reshape(-1,3)[:,1]
  base=np.load(P/'ante-VR.npy')
  upper=suelo(base,x,z)-.23
  q[:,1]=np.maximum(q[:,1],np.minimum(upper,original))
 return a
def edit(k):
 c,v,b=data(k);pc=patch(k,c,0);pv=patch(k,v,1)
 return np.vstack([c,pc]),np.vstack([v,pv]),gravel(k,b),pc,pv
def step(k,c,v,b):
 x,z,r=win[k];i,j=where(x,z);s=int(np.ceil(r/6))+1
 i,j=np.mgrid[i-s:i+s+1,j-s:j+s+1].reshape(2,-1)
 pts=np.column_stack([j*6,12282-i*6])
 l=sh.LineString(centre(k));d=sh.distance(l,sh.points(pts))
 ok=(d<13)&~freeze[i,j]&(grid[i,j]>1.035)
 ids=i[ok]*2048+j[ok];pts=pts[ok];d=d[ok]
 a=sh.line_locate_point(l,sh.points(pts))
 width=4.5+.7*np.sin(a/9.)-.32*np.cos(a/6.2) if k!='SA' else 4.59+.65*np.cos(a/9.)
 level=grade(k,pts)
 cross=(d/width)**1.65
 floor=level-.45-.07*np.sin(a/5.)+.46*cross
 start=grid.ravel()[ids].astype(float)
 lowering=np.maximum(start-floor,0)*np.clip((13-d)/5.7,0,1)
 out=grid.copy()
 # Keep the protected polygons dry where they are dry now, and the buried edges under soil.
 box=sh.box(x-r+4,z-r+4,x+r-4,z+r-4)
 constraints=[]
 def guard(p,lip,label,margin=0):
  if not len(p):return
  h=suelo(grid,*p.T);cap=np.maximum(0,h-lip-margin)
  st,u=stencil(p)
  take=(lip>0)&(cap<3.0)&np.any(np.isin(st,ids)&(u>1e-8),axis=1)
  if take.any():constraints.append((st[take],u[take],cap[take],label,p[take]))
 rr=near(wood,x,z,r)[:,::2]
 guard(rr,np.maximum(lamina(c,rr),lamina(v,rr)),'raiz',.078)
 lock=blocked(win[k])
 for t in (c,v):
  q=samples(boundary(t).buffer(.00015).buffer(-.00015).boundary.intersection(box),.17)
  y=heights(t,q);bb=heights(b,q)
  guard(q,np.where(bb<y-.002,y,-80),'canto',.063)
  w=wet(t,grid,b,win[k])
  q=samples(w.boundary.intersection(lock.buffer(.001)).intersection(box),.20)
  guard(q,heights(t,q),'lock',.008)
  q=samples(lock.boundary.intersection(box),.14)
  y=heights(t,q); guard(q,np.where(suelo(grid,*q.T)>y-.001,y,-80),'reserva',.018)
 if len(b):
  q=samples(boundary(b).boundary.intersection(box),.10)
  y=heights(b,q);s0=suelo(grid,*q.T)
  guard(q,np.where((s0>=y-.001),y,-80),'pie',.042)
 a=np.zeros(grid.size,dtype=np.float64);a[ids]=lowering
 floor_a=np.zeros_like(a)
 if k=='SA':
  nodes=np.array(read(P/'desvio2.json')['SA'][0]['ruta'])
  nodes=np.vstack([nodes[nodes[:,0]>=6036],np.array([[6036,4494],[6030,4494],[6024,4494],[6018,4494],[6012,4500]]),nodes[nodes[:,0]<=6006]])
  assert not freeze[where(*nodes.T)].any()
  q=grade(k,nodes,0);d=heights(c,nodes);a1=heights(v,nodes)
  y=np.minimum(q,np.minimum(d,a1))-.173
  assert y.min()>1.0, nodes[y<1]
  pos=where(*nodes.T)
  floor_a.reshape(grid.shape)[pos]=np.maximum(0,grid[pos]-y)
  a=np.maximum(a,floor_a)
  for st,u,cap,lab,pp in constraints:
   bad=(floor_a[st]*u).sum(1)-cap
   if bad.max()>.00001:print(lab,'imposible',bad.max(),pp[bad>.00001][::max(1,int(sum(bad>.00001)/6))].round(1))
 
 if k=='LE':
  for x0,z0,y0 in [(5682,5370,1.71),(5682,5376,1.82),(5676,5376,2.60)]:
   ij=where(x0,z0);a.reshape(grid.shape)[ij]=grid[ij]-y0
 # All constraints have nonnegative barycentric weights. Project corrections onto lowering space.
 reasons={}
 for roundno in range(2):
  for st,u,cap,lab,pp in constraints:
   def violation():return np.sum(a[st]*u,axis=1)-cap
   bad=violation()
   for n in np.argsort(-bad):
    if bad[n]<=0:break
    j=st[n];active=(a[j]>floor_a[j]+1.e-7)&(u[n]>0)
    excess=np.dot(a[j],u[n])-cap[n]
    if excess>1e-6:
     for m1 in j[active]:reasons[m1]=(lab,pp[n].round(1).tolist())
    while excess>1.e-7 and active.any():
     dk=active*u[n]
     a[j]=np.maximum(floor_a[j],a[j]-dk*((excess+1e-5)/np.dot(dk,dk)))
     excess=np.dot(a[j],u[n])-cap[n];active&=a[j]>floor_a[j]+1.e-7
 out.ravel()[ids]=start-a[ids]
 for j,q,di in zip(ids,pts,d):
  if di<3.7:print(q,round(di,1),round(float(grid.flat[j]),2),'->',round(float(out.flat[j]),2),reasons.get(j,'-'))
 if k=='VR':
  for x0,z0,y0 in [(5118,5832,2.122),(5118,5826,2.13),(5118,5820,2.227),(5112,5826,2.521),(5124,5832,2.155),(5124,5826,3.10),(5106,5826,2.746),(5106,5814,2.805),(5112,5820,2.04),(5106,5820,2.02),(5100,5820,2.05),(5094,5820,2.15)]:
   out[where(x0,z0)]=y0
 if k=='LE':
  for x0,z0,y0 in [(5652,5394,2.157),(5658,5394,1.965),(5664,5394,1.875),(5670,5394,1.938),(5676,5388,1.84),(5682,5388,1.967),(5688,5382,2.007),(5688,5376,2.03),(5682,5376,2.012),(5682,5382,3.086),(5682,5370,2.03),(5676,5394,3.32),(5676,5388,1.968),(5682,5388,2.04),(5688,5376,1.993),(5682,5376,2.012),(5694,5376,2.925),(5694,5382,2.68),(5670,5388,2.55),(5652,5400,2.628),(5658,5388,2.82)]:
   out[where(x0,z0)]=y0
 if k=='LE':
  for x0,z0 in [(5676,5376),(5682,5370)]:out[where(x0,z0)]=grid[where(x0,z0)]
 return out
def metrics(k,g,items):
 c,v,b=items[:3];old=data(k);lock=blocked(win[k]);stats=[]
 for t,p in zip([c,v],old[:2]):
  w=wet(t,g,b,win[k]);w0=wet(p,grid,old[2],win[k]);aa,bb=sides(w0,k)
  both=[max(components(w),key=lambda q:q.intersection(r).area)for r in (aa,bb)]
  gap=both[0].distance(both[1]);joined=(both[0]==both[1])
  extra=w.difference(w0).intersection(lock)
  q=centre(k);dep=lamina(t,q)-np.maximum(lamina(b,q),suelo(g,*q.T))
  parts=components(w)
  holes=q[dep<.001]
  print(k,('fis'if t is c else 'vis'), 'union',joined,'gap',round(gap,2),'reserva',round(extra.area,4),'sec',round(len(holes)/5,1),'tramos',holes[::18].round(1).tolist()[:11],'area',round(w.area-w0.area,1),'islas',[round(a.area,2)for a in parts[:5]])
  if extra.area>.001:print('invade',np.round(extra.bounds,1))
  stats.append((w,w0))
 return stats
def testsafe(k,g,items):
 c,v,b=items[:3]; x,z,r=win[k]
 print('locked',np.sum((g!=grid)&freeze))
 rr=near(wood,x,z,r)[:,::2]
 h=suelo(g,*rr.T);cut=np.minimum(suelo(grid,*rr.T),np.maximum(heights(c,rr),heights(v,rr))+.07)-h
 m=cut>.00001
 if m.any():print('  wood',np.c_[rr,cut][m].round(3))
 def edge(t,role):
  q=samples(boundary(t).buffer(.00013).buffer(-.00013).boundary.intersection(sh.box(x-r+4,z-r+4,x+r-4,z+r-4)),.06)
  if not len(q):return
  h0=suelo(grid,*q.T);h=suelo(g,*q.T);y=heights(t,q)
  if role=='pie':m=(h0>y-.001)&(h<y-.00005)&(h0-h>.00001)
  else:m=(h0>h+.00001)&(h<y+.001)&(heights(b,q)<y)
  if m.any():print(role,m.sum(),round(max(y[m]-h[m]),4),q[m].min(0).round(2),q[m].max(0).round(2))
 edge(b,'pie');edge(c,'fis');edge(v,'vis')
def test(k,file=''):
 import colores
 c,v,b,pc,pv=edit(k);g=step(k,c,v,b)
 print(k,'caras',len(pc),len(pv),'nodos',np.sum(g!=grid),'max',np.max(grid-g))
 metrics(k,g,(c,v,b));testsafe(k,g,(c,v,b))
 class Db:
  def local(self,key,*_):return v if key=='laminas'else b
 img=colores.vista_web(Db(),g,win[k],501);img.save(P/(k+'sf'+file+'.png'))
 np.save(P/(k+'g.npy'),g)
if __name__=='__main__':
 for k in sys.argv[1:] or ['LE','VR','SA','Z1']:test(k)
