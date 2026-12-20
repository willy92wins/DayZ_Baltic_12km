from punto import *
from scipy.interpolate import CubicSpline
from scipy import sparse
from scipy.ndimage import gaussian_filter1d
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

def line(k):return sh.LineString(centre(k))
def heights(t,p):
 if not len(t) or not len(p):return np.full(len(p),-80.)
 q=lamina(t,p)
 ok=q<0
 if ok.any():
  for a in [[.00002,0],[-.00002,0],[0,.00002],[0,-.00002]]:
   q[ok]=np.maximum(q[ok],lamina(t,p[ok]+a))
 return q
def wetcheck(k,w,erosion=.6):
 a,b=sides(initial(k,0),k)
 if k in ['LE','SA']:
  # Use the same two intact water bodies as the previous delivery. A dry tip of a blind arm
  # falls outside the erosion even when both whole bodies are joined by the northern arm.
  before=sh.from_wkb(bytes.fromhex(read(P/f'cauce-{k}.json')['w']))
  a,b=sides(before,k)
  assert abs(a.distance(b)-casos[k]['metros'])<.01,(k,a.distance(b))
  return any(p.intersection(a).area>.65 and p.intersection(b).area>.65 for p in components(w.buffer(-erosion)))
 return any(p.intersection(a).area>1 and p.intersection(b).area>1 for p in components(w.buffer(-erosion)))
def mark(k,g,db=dbs[1],step=.12):
 w=river(db,k,g);l=line(k);rim=components(w)[0].exterior
 q=np.arange(0.,rim.length,step)
 a,p,b=[sh.get_coordinates(sh.line_interpolate_point(rim,(q+h)%rim.length))for h in [-6,0,6]]
 keep=sh.distance(l,sh.points(p))<8.5
 a,p,b=(x[keep]for x in (a,p,b))
 def unit(x):return x/np.maximum(np.linalg.norm(x,axis=1)[:,None],1e-10)
 theta=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',unit(p-a),unit(b-p)),-1.,1.)))
 peak=np.flatnonzero(theta>60);clusters=[]
 for group in np.split(peak,np.flatnonzero(np.diff(peak)>1)+1):
  if not len(group):continue
  i=group[theta[group].argmax()]
  clusters.append([int(round(theta[i])),*np.round(p[i],1).tolist()])
 return dict(n=len(p),peores=sorted(clusters,reverse=True)[:11],media=round(theta.mean(),3),p90=round(np.percentile(theta,90),3),sobre60=round(np.mean(theta>60)*100,3),max=round(max(theta),2))
def exterior(t,box,step=.1):return samples(shapearea(t).buffer(.00013).buffer(-.00013).boundary.intersection(box),step) if len(t) else np.empty((0,2))
def taller(k,strength=1.,sigma=3.6):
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
  rim=components(w)[0].exterior;step=.26
  q=np.arange(0.,rim.length,step)
  p=sh.get_coordinates(sh.line_interpolate_point(rim,q))
  smooth=gaussian_filter1d(p,sigma/step,axis=0,mode='wrap')
  cap=np.minimum(1,1.48/np.maximum(1e-6,np.linalg.norm(smooth-p,axis=1)))
  goal=p+(smooth-p)*cap[:,None]*strength
  keep=(sh.distance(l,sh.points(p))<7.7)&(sh.distance(lock,sh.points(p))>.035)
  p=p[keep];goal=goal[keep];y=heights(t,goal)
  s0=suelo(grid,*p.T);sg=suelo(grid,*goal.T);s1=heights(t,p)
  ok=(y>0)&(abs(s0-s1)<.021)&(heights(b,goal)<y-.004)
  # Normal distance of the new bank to the local mean curve.
  scale=.12+np.abs(sg-s0)/np.maximum(.05,np.linalg.norm(goal-p,axis=1))
  wgt=(.38/scale[ok]).clip(.56,2.4)
  objectives.append((matrix(goal[ok]).multiply(wgt[:,None]).tocsr(),(y[ok]-.001-sg[ok])*wgt))
 H=sparse.vstack([a for a,_ in objectives]).tocsr();Y=np.concatenate([q for _,q in objectives])
 G=sparse.vstack([a for a,*_ in cons]).tocsr();C=np.concatenate([q for _,q,*_ in cons])
 # Preserve the continuous thread where both layers already cover grid vertices.
 lo=np.full(len(base),-.62);hi=-lo
 for db in dbs:
  t,b=crop(k,db);h=heights(t,pts);d=h-base
  hi=np.minimum(hi,np.where(d>0,np.maximum(d-.116,0),.55))
 lo[list(protect)]=0;hi[list(protect)]=0
 def fn(y):
  d=H@y-Y;cost=d@d+.91*(y@y)
  dg=H.T@d+.91*y
  return cost,2*dg
 # Projection onto the active inequalities. Dependent rows are removed by rounds of cutting planes.
 start=np.zeros(len(ids));active=set()
 for it in range(24):
  bounds=[]
  if active:
   a=sorted(active);Q=G[a].toarray();cc=C[a]
   bounds=[dict(type='ineq',fun=lambda y:Q@y-cc,jac=lambda y:Q)]
  result=minimize(fn,start,jac=True,method='SLSQP',bounds=list(zip(lo,hi)),constraints=bounds,options={'maxiter':130,'ftol':1.e-9})
  gap=C-G@result.x
  if gap.max()<=.000001:break
  ii=np.argsort(gap)[::-1][:24];active.update(ii[gap[ii]>.0000005]);start=result.x
 assert gap.max()<.000002
 out=grid.copy()
 out.flat[ids]=base+result.x
 print('talla',k,len(base),it,result.success,len(active),'cambio',result.x.min(),result.x.max())
 return out
def prueba(k,g):
 print(k,'madre',mark(k,grid))
 print(k,'nueva',mark(k,g))
 a,b=[river(d,k,g) for d in dbs]
 print('corredor',[(v,wetcheck(k,a.intersection(b),v)) for v in (.3,.6,.7)],'protegida',[round(w.symmetric_difference(initial(k,i)).intersection(blocked(win[k])).area,7)for i,w in enumerate((a,b))])
 if 'vistas' in sys.argv:
  import dibujo
  dibujo.enfocar(k,g)
if __name__=='__main__':
 for k in ('LE','SA'):
  g=taller(k)
  np.save(P/(k+'1.npy'),g)
  prueba(k,g)
