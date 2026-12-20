from recodos import restrictions
from pulir import *
from scipy.spatial import Delaunay
zones={
 'le':('LE',5681,5380,15,16819810,3.38,.26),
 'li':('LE',5652,5397,10,16819811,3.56,.19),
 'so':('SA',5935,4530,15,16819886,2.85,.13),
 'sc':('SA',6039,4500,15,16819887,3.48,.41),
 'se':('SA',6126,4420,11,16819922,3.33,.23)}
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=1)[:,None],1e-12)
def fade(d):
 d=np.clip(d,0.,1.);return d*d*(3-2*d)
def field(name):
 k,x,z,r,oid,sigma,extra=zones[name]
 poly=components(initial(k,1))[0]
 rim=poly.exterior;nn=int(np.ceil(rim.length/.147))
 h=rim.length/nn
 p=sh.get_coordinates(sh.line_interpolate_point(rim,np.arange(nn)*h))
 # Retain exact banks where the shore is protected.
 lock=blocked(win[k])
 # Only the local span needs the distance to the reserve and to roots.
 rr=near(wood,x,z,r+9)[:,::2]
 fade0=fade((r-np.abs(p-[x,z]).max(1))/4.3)
 local=fade0>0
 ld=np.full(len(p),1.e3);ld[local]=sh.distance(lock,sh.points(p[local]))
 fade0*=fade((ld-.14)/2.55)
 def smooth(a,rad=sigma):return gaussian_filter1d(a,rad/h,axis=0,mode='wrap')
 def normals(a):
  t=unit(np.roll(a,-1,0)-np.roll(a,1,0))
  return t[:,[1,0]]*([1,-1]if rim.is_ccw else[-1,1])
 goal=smooth(p)
 normal=normals(goal)
 offset=np.ones(len(p))*extra
 if name=='sc':offset+=.38*np.exp(-((p[:,0]-6039)/6.7)**2)*fade((p[:,1]-4501)/4)
 v=goal+normal*offset[:,None]
 if len(rr):
  # Smoothly steer the target away from the dry plant bases.
  tree=cKDTree(rr)
  for _ in range(3):
   dist,j=tree.query(v)
   correction=np.where(np.sum((v-rr[j])*normal,axis=1)<0,1.05,0.)*np.maximum(0,.60-dist)
   v-=smooth(correction,1.0)[:,None]*normal
 q=p+fade0[:,None]*(v-p)
 goal=sh.make_valid(sh.Polygon(q))
 goal=components(goal)[0]
 return goal,q,normals(q),fade0
def mat(ids,p):
 ss,u=nodes(*p.T);q=np.searchsorted(ids,ss);ok=(ss==ids[np.minimum(q,len(ids)-1)])&(u>1e-10);a,h=np.nonzero(ok)
 return sparse.csr_matrix((u[ok],(a,q[ok])),shape=(len(ss),len(ids)))
def carve(k,design):
 ids,protect,G,C=restrictions(k)
 pt=np.c_[ids%2048*6,12282-ids//2048*6]
 base=grid.ravel()[ids].astype(float)
 lo=np.zeros(len(ids));hi=np.zeros(len(ids))
 objs=[]
 for name,(goal,p,n,f) in design.items():
  if zones[name][0]!=k:continue
  _,x,z,r,_,_,_=zones[name]
  lim=np.abs(pt-[x,z]).max(1)
  lo=np.minimum(lo,-.70*fade((r+2.6-lim)/4.))
  hi=np.maximum(hi,.24*fade((r+2.6-lim)/4.))
  rr=p[f>.02];nn=n[f>.02]
  tv,bv=crop(k,dbs[1]);tc,bc=crop(k,dbs[0])
  for d,w in [(0,1.3),(-.69,.75),(.8,.42),(1.6,.27)]:
   q=rr+d*nn
   y=heights(tv,q);c=heights(tc,q);orig=suelo(grid,*q.T)
   valid=(y>0)&(heights(bv,q)<y)&(c>0)
   q=q[valid];target=y[valid]-.034+.19*d
   if d<0:target=np.minimum(target,c[valid]-.062)
   if d==0:target=np.minimum(target,c[valid]+.035)
   objs.append((mat(ids,q),target-orig[valid],w*f[f>.02][valid]**.5))
 H=sparse.vstack([o[0]for o in objs]).tocsr()
 Y=np.concatenate([o[1]for o in objs])
 Wgt=np.concatenate([o[2]for o in objs])**2
 lo[list(protect)]=0;hi[list(protect)]=0
 # Changes to wet grid nodes may only increase the available depth.
 for db in dbs:
  t,b=crop(k,db);h=heights(t,pt)
  hi=np.minimum(hi,np.where(h>base,0.,.24))
 def obj(y):
  d=H@y-Y;cost=d*Wgt*np.where(d>0,1.,.092)
  return d@cost+.56*y@y, 2*(H.T@cost+.56*y)
 start=np.zeros(len(ids));active=set()
 for it in range(36):
  bounds=[]
  if active:
   a=sorted(active);Q=G[a].toarray();cc=C[a]
   bounds=[dict(type='ineq',fun=lambda y:Q@y-cc,jac=lambda y:Q)]
  ans=minimize(obj,start,jac=True,method='SLSQP',bounds=list(zip(lo,hi)),constraints=bounds,options={'maxiter':120,'ftol':2.e-8})
  gap=C-G@ans.x
  if gap.max()<=.000001:break
  ii=np.argsort(gap)[::-1][:24];active.update(ii[gap[ii]>.0000005]);start=ans.x
 assert gap.max()<.000002
 h=grid.copy()
 y=ans.x.copy();y[np.abs(y)<1e-5]=0
 h.flat[ids]=base+y
 print(k,'ajustes',np.count_nonzero(h!=grid),ans.success,round(y.min(),3),round(y.max(),3))
 return h
def contour_sample(geom,step):
 lines=[a for a in sh.get_parts(geom) if a.length>.001]
 q=[sh.get_coordinates(sh.line_interpolate_point(a,np.linspace(0,a.length,int(a.length/step)+2)))for a in lines]
 return np.vstack(q)if q else np.empty((0,2))
def steer(name,g,curve):
 k,x,z,r,oid,sigma,extra=zones[name]
 goal,p,n,f=curve
 t,b=crop(k,dbs[1]);valid=f>.0
 # Locate the actual wet bank along the smooth normal and taper towards it well before each apex.
 q=p[valid];nn=n[valid]
 u=np.linspace(0,2.1,43)
 sample=q[:,None,:]-nn[:,None,:]*u[None,:,None]
 v=sample.reshape(-1,2)
 y=heights(t,v);floor=np.maximum(suelo(g,*v.T),heights(b,v))
 mask=(y>floor+.012).reshape(len(q),-1)
 idx=np.argmax(mask,axis=1)
 offset=np.zeros_like(f);offset[valid]=u[idx]
 for rad,scale in [(3.,2.8),(6.,5.6),(10.,9.2)]:
  wave=gaussian_filter1d(nd.maximum_filter1d(offset,int(2*rad+1),mode='wrap'),scale,mode='wrap')
  offset=np.maximum(offset,wave*.955)
 bias=1.
 offset=gaussian_filter1d(offset,2.4,mode='wrap')*bias
 corr=p-n*offset[:,None]*fade(f/.51)[:,None]
 X,Z=corr.T
 if name=='le':
  # Reverse curve into the south reach. Relax the outside turn into the stem, staying clear of the planted right bank.
  corr[:,1]-=.59*np.exp(-((X-5680.35)/1.5)**2-((Z-5370.96)/1.12)**2)
  corr[:,0]+=.058*np.exp(-((X-5681.5)/1.1)**2-((Z-5372.2)/1.1)**2)
 if name=='sc':
  # Keep the old 6 m eastward exit open.
  w=fade((X-6040.3)/3.3)*fade((4504.9-Z+.60*(6042.-X))/1.0)
  # Bend gently around the inner spur before returning to the arched outer side.
  corr[:,1]+=.52*np.exp(-((X-6039.45)/1.62)**2-((Z-4504.12)/.98)**2)
  corr[:,0]-=.47*np.exp(-((X-6037.7)/1.13)**2-((Z-4503.5)/1.8)**2)
  curve=CubicSpline([6039.,6041,6042,6043,6045,6047,6048.4,6050.1,6053,6056],[4507.43,4507.16,4506.98,4506.29,4504.47,4502.36,4501.68,4501.99,4503.48,4504.83])
  h=np.clip(X,6039.,6056.)
  upper=fade((X-6041.6)/1.42)*fade((6054.-X)/1.83)*fade((Z-4504.5+.736*(X-6042.))/.76)
  corr[:,1]+=upper*(curve(h)-Z)
 if name=='so':
  corr[:,0]-=.46*np.exp(-((X-5930.65)/1.25)**2-((Z-4526.07)/1.65)**2)
 new=components(sh.make_valid(sh.Polygon(corr)))[0]
 return new,corr,n,f
def bury(q,ix,g,elev,soil):
 # A boundary can run high above a terrain valley even with both endpoints buried.
 e=np.sort(np.vstack([ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]]),axis=1)
 edges,cnt=np.unique(e,axis=0,return_counts=True)
 boundary=edges[cnt==1]
 if not len(boundary):return
 ai,bi=boundary.T
 elev[np.unique(boundary)]=np.minimum(elev[np.unique(boundary)],soil[np.unique(boundary)]-.045)
 a=q[ai];b=q[bi];d=b-a
 for u,w in [(1.,0.),(0.,1.),(1.,1.)]:
  v=np.array([u,w]);base=a@v;step=d@v
  mult=np.floor(np.minimum(base,base+step)/6)+1
  t=(6*mult-base)/np.where(abs(step)>1e-8,step,1e-9)
  ok=(t>0)&(t<1);t=t[ok]
  p=a[ok]+t[:,None]*d[ok]
  dh=(1-t)*elev[ai[ok]]+t*elev[bi[ok]]-suelo(g,*p.T)+.03
  adjust=np.zeros_like(elev);np.maximum.at(adjust,ai[ok],dh);np.maximum.at(adjust,bi[ok],dh);elev-=adjust
def bankshape(name,g,curve):
 k,x,z,r,oid,sigma,extra=zones[name]
 goal,p,n,f=steer(name,g,curve)
 lim=sh.box(x-r-3,z-r-3,x+r+3,z+r+3)
 rings=[]
 for d,spacing in [(0,.67),(-.56,.82),(-1.38,1.),(.54,.79),(1.28,1.),(2.17,1.15),(3.36,1.3),(4.66,1.5)]:
  geom=goal.buffer(d,quad_segs=12).boundary.intersection(lim)
  q=contour_sample(geom,spacing)
  rings.append(np.c_[q,np.full(len(q),d)])
 # Close small cusps at the crossing of a terrain diagonal and a shallow bank.
 details={'li':[(5652.,5392.32)],'sc':[(6048.,4497.84),(6054.,4504.)]}
 for cx,cz in details.get(name,[]):
  xx,zz=np.meshgrid(np.arange(-1.6,1.61,.4),np.arange(-1.25,1.26,.42))
  coords=np.c_[xx.ravel()+cx,zz.ravel()+cz]
  depth=sh.distance(goal.boundary,sh.points(coords))*np.where(sh.intersects_xy(goal,*coords.T),-1,1)
  rings.insert(0,np.c_[coords,depth])
 a=np.vstack(rings)
 # Avoid terminal near-coincident Delaunay vertices.
 bad={j for i,j in cKDTree(a[:,:2]).query_pairs(.18)}
 a=a[[i not in bad for i in range(len(a))]]
 q=a[:,:2];dist=a[:,2]
 uv=Delaunay(q)
 t,b=crop(k,dbs[1]);tc,bc=crop(k,dbs[0])
 y=heights(t,q);c=heights(tc,q);bed=heights(b,q)
 soil=suelo(g,*q.T)
 xz=np.abs(q-[x,z]).max(1)
 lock=blocked(win[k]);limit=sh.distance(lock,sh.points(q))
 rr=near(wood,x,z,r+6)[:,::2]
 roots=cKDTree(rr).query(q)[0] if len(rr)else np.full(len(q),99.)
 gain=fade((r+1.00-xz)/2.40)*fade((limit-.08)/.54)*fade((roots+.01)/.36)
 X,Z=q.T
 if name=='sc':
  gain*=1-fade((X-6043.)/3.5)*fade((4501.27-Z)/1.52)
  gain*=1-fade((X-6040.5)/2.9)*fade((Z-4495.)/3.5)*(1-fade((X-6042.88)/1.68)*fade((Z-4502.18+.64*(X-6046.))/.65))
 if name=='lo':gain*=fade((Z-5405.0)/2.0)*fade((X-5639.9)/1.64)
 if name=='sf':gain*=fade((X-6054.6)/1.65)
 if name=='sm':gain*=fade((6022.-X)/1.73)
 if name=='z':gain*=fade((Z-1158.6)/3.3)*fade((1428.8-X)/2.5)
 if name=='u':gain*=fade((8418.7-X)/2.4)*fade((X-8407.5)/1.5)
 if name=='le':
  gain=np.maximum(gain,fade((limit-.05)/.60)*fade((4.8-np.abs(q-[5680.4,5371.4]).max(1))/2.55))
 # Keep the outer shore just above the waterline, transition to river sand on the inside.
 offset=np.where(dist>=0,.126*np.tanh(dist*1.73),np.minimum(.34*dist,c-y-.12))
 proposed=y+np.clip(offset,-.49,.18)
 blend=fade((3.89-dist)/1.50)*fade((dist+1.38)/.70)*gain
 elev=(soil-.047)*(1-blend)+blend*proposed
 elev=np.clip(elev,soil-.07,soil+.555)
 # Prevent small pools behind the crown, including the ends of the bank near trees.
 dry=(dist>.16)&(dist<2.8)&(xz<r+.25)&(limit>.23)&(roots>.085)&(soil<y+.032)&(gain>.09)
 elev[dry]=np.maximum(elev[dry],y[dry]+.046)
 for cx,cz in details.get(name,[]):
  u=X-cx
  if name=='li':d=.089*(5392.31+.19*u+.126*u*u-Z)
  elif cx==6048.:d=.097*(4497.84-.5*u+.311*u*u-Z)
  else:d=.146*(Z-4503.91-.17*u+.241*u*u)
  strength=fade((1.89-abs(u))/.92)*fade((1.51-abs(Z-cz))/.72)*fade((limit-.06)/.32)
  elev+=strength*(np.clip(y+d,soil-.07,soil+.31)-elev)
 if name=='sc':
  # This is below the rendered surface but crossed by the contact plane, about 10 cm lower.
  t0=fade((2.30-abs(X-6052.45))/.99)*fade((1.96-abs(Z-4501.50))/.87)
  elev-=t0*np.maximum(elev-c+.088,0.)
 if name in ('u','z'):
  elev=np.minimum(elev,soil+.45)
  if name=='u':elev=np.where((Z<7577.12)|(X>8416.9)|(X<8407.),soil-.09,elev)
  if name=='u':elev=np.where((dist<=-.4)&(soil<y-.15),np.minimum(elev,y-.52),elev)
  if name=='z':elev=soil-.07+fade((Z-1158.30)/3.75)*fade((1428.67-X)/2.26)*(elev-soil+.07)
 ix=uv.simplices
 edge=np.linalg.norm(q[ix]-q[ix[:,[1,2,0]]],axis=2).max(1)
 keep=((elev>np.maximum(soil,bed)+.002)[ix].any(1))&(edge<2.32)
 ix=ix[keep]
 bury(q,ix,g,elev,soil)
 src=np.c_[q[:,0],elev,q[:,1]]
 return src[ix]
def build(design,g):
 ad=dbs;result={}
 for name,v in design.items():
  k,x,z,r,oid,_,_=zones[name]
  new=bankshape(name,g,v)
  result[name]=new
  print('grava',name,len(new))
  ad=[add(d,new,oid)for d in ad]
 return ad,result
def pics(g,ad,names,title,n=310):
 out=Image.new('RGB',(n*len(names),n*3))
 for j,name in enumerate(names):
  k,x,z,r,oid,_,_=zones[name]
  for i,(db,h) in enumerate([(dbs[1],grid),(ad[1],g),(ad[0],g)]):
   out.paste(show(k,h,x,z,r+1,n,db),(j*n,i*n))
 out.save(P/(title+'.png'))
def adjust():
 g=np.load(P/'g1.npy')
 for x,z,p in [(5670,5394,.3),(5670,5388,0),(5688,5370,.38),(5946,4524,.06),(5946,4530,.63),(5940,4530,.56),(5928,4530,.70),(5934,4530,.58),(6030,4494,.13),(6024,4494,.43),(6030,4500,.6),(6036,4506,.78),(6042,4500,.72),(6048,4494,.14),(6048,4506,.18)]:
  i=where(x,z);g[i]=grid[i]+(g[i]-grid[i])*p
 for x,z,y in [(6048,4500,2.479),(6048,4506,3.405),(6042,4500,3.485),(5652,5394,2.177)]:
  assert not freeze[where(x,z)];g[where(x,z)]=y
 return g
def extend():
 zones.update({'lo':('LE',5641,5409,6,16819810,2.4,.02),'sf':('SA',6060,4499,8,16819910,2.56,-.11),'sm':('SA',6012,4503,10,16819886,2.75,.00),'z':('Z1',1423,1162,7,16817686,2.20,-.27),'u':('SU',8412,7577,7,19400239,2.42,-.07)})
def sur(g):
 # Concave side of the Suyda. Orient every cross-section normal to the tangent.
 path=np.array([[-3.4,.02],[-2.85,.024],[-2.,.09],[-1.42,.15],[-.83,.20],[-.31,.18],[.11,.067],[.54,-.174],[.93,-.556],[1.37,-1.15],[1.84,-1.867],[2.43,-2.73],[3.1,-3.69]])+[8412.,7575.974]
 n=unit(np.gradient(path,axis=0))[:,[1,0]]*[-1.,1.]
 dist=np.array([-1.10,-.45,-.145,0,.46,.91])
 q=(path[:,None,:]+dist[None,:,None]*n[:,None,:]).reshape(-1,2)
 soil=suelo(g,*q.T)
 a,b=crop('SU',dbs[1]);water=heights(a,q)
 elev=np.tile([0,.13,.048,.009,-.156,-.43],len(n))+water
 elev=np.clip(elev,soil-.07,soil+.42)
 uv=np.arange(len(q)).reshape(len(path),-1)
 i=uv[:-1,:-1].ravel()
 ix=np.vstack([i[:,None]+[0,len(dist),1],i[:,None]+[len(dist),len(dist)+1,1]])
 bury(q,ix,g,elev,soil)
 return np.c_[q[:,0],elev,q[:,1]][ix]
def seed():
 # Wider target on the west fork in the relief solve, finer bends in the shore overlay.
 so=zones['so']
 zones['so']=so[:5]+(3.35,.17)
 ds={n:field(n) for n in ('le','li','so','sc','se')}
 g=grid.copy()
 for k in ('LE','SA'):
  h=carve(k,ds);g[h!=grid]=h[h!=grid]
 np.save(P/'g1.npy',g)
 zones['so']=so
def main():
 if not (P/'g1.npy').is_file():seed()
 extend()
 ds={n:field(n) for n in zones}
 g=adjust()
 assert not np.any((g!=grid)&freeze)
 assert (pisos(g)[pisos(grid)<=6*np.tan(np.deg2rad(35))]<=6*np.tan(np.deg2rad(35))).all()
 np.save(P/'alturas_finales.npy',g)
 mask=g!=grid
 np.savez_compressed(P/'cambios.npz',nodo=np.flatnonzero(mask),antes=grid[mask],ahora=g[mask])
 print('nodos',mask.sum())
 ad,result=build(ds,g)
 for a,b in [('le','lo'),('so','sm')]:result[a]=np.vstack([result[a],result.pop(b)])
 result['u']=np.vstack([result['u'],sur(g)])
 from fondos import finish
 result=finish(g,result)
 np.savez(P/'banco.npz',**result)
 ad=dbs
 for n,t in result.items():ad=[add(d,t,zones[n][4]) for d in ad]
 pics(g,ad,list(zones),'conjunto',182)
if __name__=='__main__':main()