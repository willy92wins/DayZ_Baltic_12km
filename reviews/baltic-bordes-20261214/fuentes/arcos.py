from bordes import *
from scipy.interpolate import CubicSpline
from scipy.spatial import Delaunay,cKDTree
ids0={'LE':16819810,'Z1':16817686}
registry.update({m['oid']:(m,mPrev/'modelos/mlod') for m in read(mPrev/'evidencia/cauces/models.json')})
seeds={'LE':[(5667.690,5371.035),(5667.693,5371.227),(5667.800,5371.525),(5668.077,5371.861),(5668.67,5372.09),(5669.44,5372.211),(5670.4,5372.26),(5671.8,5372.27),(5673.34,5372.308),(5674.45,5372.351),(5675.18,5372.325),(5675.82,5372.243),(5676.53,5372.074),(5677.49,5371.769),(5678.31,5371.44)],
 'Z1':[(1430.65,1156.81),(1429.5,1157.55),(1428.93,1158.09),(1428.658,1158.642),(1428.365,1159.156),(1427.885,1159.489),(1427.256,1159.507),(1426.54,1159.213),(1426.045,1158.68),(1425.987,1158.106),(1426.298,1157.57),(1427.,1157.09),(1427.762,1156.688),(1428.263,1156.182),(1428.584,1155.62),(1428.782,1155.22)]}
zones2={'LE':(5667.25,5370.7,5678.6,5373.15),'Z1':(1425.42,1155.14,1430.99,1160.38)}
def lemovzha():
 a=np.array(seeds['LE'])
 s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
 f=CubicSpline(s,a,bc_type='natural')
 u=np.array([.053,.235,.414,.639,.905,1.265,1.77,2.50,3.54,4.76,6.1,7.32,8.52,9.54,10.48,s[-1]])
 u=np.unique(u[u<=s[-1]])
 p=f(u);normal=unit(f(u,1))[:,[1,0]]*[-1.,1.]
 wet=p-normal*np.interp(u,[0,.6,1.3,9.,12.],[.28,.37,.605,.59,.48])[:,None]
 dry=p+normal*np.interp(u,[0,.32,.72,1.28,1.93,2.6,4.,6.,8.5,10.,12.],[.046,.135,.196,.323,.431,.384,.35,.37,.45,.44,.28])[:,None]
 n=len(p)
 back=p[1:]+normal[1:]*np.interp(u[1:],[.235,.414,.639,.905,1.265,1.77,2.50,4.,6.,8.5,10.,12.],[.31,.475,.72,.95,1.11,1.10,1.04,1.02,1.02,1.07,.91,.7])[:,None]
 q=np.vstack((wet,p,dry,back))
 soil=suelo(grid,*q.T);y=heights(crop('LE',dbs[1])[0],q)
 h=soil-.034;h[n:2*n]=y[n:2*n]+.001
 h[[n,2*n-1]]=soil[[n,2*n-1]]-.034
 h[2*n+1:3*n-1]=y[2*n+1:3*n-1]+np.interp(u[1:-1],[0.,.235,.639,1.265,2.5,5.,8.5,10.,12.],[.002,.021,.044,.069,.073,.082,.08,.066,.032])
 # Dry back edge follows the existing bank. Select the smoother diagonal on each quad.
 tris=[]
 for i in [*range(n-1),*range(n,2*n-1)]:
  options=[np.array([[0,1,n+1],[n+1,n,0]])+i,np.array([[0,1,n],[n,1,n+1]])+i]
  def cost(a):
   v=q[a];det=(v[:,1,0]-v[:,0,0])*(v[:,2,1]-v[:,0,1])-(v[:,2,0]-v[:,0,0])*(v[:,1,1]-v[:,0,1])
   if min(det)<0:return 1e5
   m=eq(np.c_[q[:,0],h,q[:,1]][a])
   return np.linalg.norm(m[0,:2]-m[1,:2])
  tris.extend(min(options,key=cost))
 tris.append((2*n,2*n+1,3*n))
 for j in range(1,n-1):
  a,b=2*n+j,3*n+j-1
  tris.extend([(a,a+1,b),(b,a+1,b+1)])
 ix=np.array(tris)
 bury(q,ix,grid,h,soil)

 return np.c_[q[:,0],h,q[:,1]][ix]
def arc(k):
 if k=='LE':return lemovzha()
 a=np.array(seeds[k])
 chord=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
 f=CubicSpline(chord,a,bc_type='natural')
 curves=[]
 for d,spacing in [(0,.25),(-.49,.46),(.37,.445),(.84,.55),(1.44,.68)]:
  h=np.linspace(0,chord[-1],int(np.ceil(chord[-1]/spacing))+1)

  p=f(h);norm=unit(f(h,1))[:,[1,0]]*[-1.,1.]
  curves.append(np.c_[p+norm*d,np.full(len(p),d)])
 curves.append(np.array([[1428.55,1157.9,.55],[1427.95,1157.9,.73],[1429.05,1157.16,.65],[1428.4,1157.18,.73],[1428.96,1156.52,.62],[1427.25,1158.45,.65]]))

 a=np.vstack(curves)
 q=a[:,:2]
 safe=(sh.distance(sh.points(q),fair)>12.025)&(sh.distance(sh.points(q),guard(k))>.055)
 a=a[safe];q=a[:,:2]
 bad={j for i,j in cKDTree(q).query_pairs(.23)}
 a=a[[i not in bad for i in range(len(a))]]
 q=a[:,:2];dist=a[:,2]
 ix=Delaunay(q).simplices
 ix=ix[(np.max(np.linalg.norm(q[ix]-q[np.roll(ix,1,1)],axis=2),axis=1)<1.13)]
 ix=ix[dist[ix].max(axis=1)>-.33]
 t,b=crop(k,dbs[1]);water=heights(t,q)
 soil=suelo(grid,*q.T)
 elev=np.clip(water+np.clip(dist*.084,-.15,.048)+.001,soil-.052,soil+.31)
 x,z=q.T
 blend=fade((dist-.15)/.63)*np.exp(-((x-1428.)/.81)**2-((z-1157.95)/.89)**2)
 elev+=blend*.039
 elev-=.018*fade((x-1428.67)/.66)*fade((dist-.06)/.32)
 assert np.isfinite(elev).all()
 bury(q,ix,grid,elev,soil)
 ix=ix[((elev-soil)[ix].max(axis=1)>-.014)]
 return np.c_[q[:,0],elev,q[:,1]][ix]
def angular(k,w,scale):
 rim=components(w.buffer(.001).buffer(-.001))[0].exterior
 pts=sh.get_coordinates(rim)
 s0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
 q=np.arange(0.,s0[-1],.0125)
 a,p,b=[np.column_stack([np.interp((q+h)%s0[-1],s0,x) for x in pts.T])for h in (-scale,0,scale)]
 keep=sh.intersects_xy(sh.box(*zones2[k]),*p.T)
 a,p,b=(x[keep]for x in (a,p,b))
 theta=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',unit(p-a),unit(b-p)),-1.,1.)))
 peak=np.flatnonzero(theta>18);clusters=[]
 for group in np.split(peak,np.flatnonzero(np.diff(peak)>1)+1):
  if not len(group):continue
  i=group[theta[group].argmax()]
  clusters.append([round(float(theta[i]),2),*np.round(p[i],3).tolist()])
 return dict(n=len(p),peores=sorted(clusters,reverse=True)[:6],max=round(float(theta.max()),2),p90=round(float(np.percentile(theta,90)),2))
def printarc(k,t):
 cover=sh.union_all(sh.polygons(t[:,:,::2]))
 print(k,len(t),len(parts(t,1e-8)),cover.geom_type,cover.area,round(cover.distance(fair),4),round(cover.distance(p9),4),round(cover.distance(land),4),round(cover.distance(guard(k)),4))
 i=ids0[k];m=getmodel(i);pos=pose(i)[3]
 for l in m.lods:
  print(len(l.selections),round(l.resolution,3),np.max(abs(points(l)),0).round(3),np.abs(t-pos).max((0,1)).round(3))
 x,z,r=(5672.5,5372.,6.9)if k=='LE'else (1428,1158,4.2)
 a=[]
 for j,d in enumerate(dbs):
  w0=initial(k,j)
  db=add(d,t,i)
  w=river(db,k,grid)
  print(j,round(w0.area-w.area,4),len(components(w0)),len(components(w)),len(components(w)[0].interiors))
  for scale in (.12,.5,1.):
   print(scale,angular(k,w0,scale)['max'],angular(k,w,scale))
  print('bolsas',[(round(p.area,7),np.round(p.bounds,4).tolist()) for p in components(w)[1:] if sh.intersects(p,sh.box(*zones2[k]))])
  print('holes',[(round(sh.Polygon(p).area,7),np.round(p.bounds,4).tolist()) for p in components(w)[0].interiors if sh.intersects(p,cover.buffer(.025))])
  if j:print(components(w)[0].exterior.intersection(sh.box(*zones2[k])).simplify(.018).wkt[:790])
  show(k,grid,x,z,r,430,db,False).save(P/(k+'b'+str(j)+'.png'))
  a.append(w)
 start,end=endsets(k,0)
 print('paso',any(p.intersection(start).area>.65 and p.intersection(end).area>.65 for p in components(a[0].intersection(a[1]).buffer(-(.8 if k=='LE'else 1.25)))))
if __name__=='__main__':
 for k in sys.argv[1:] or ids0:printarc(k,arc(k))
