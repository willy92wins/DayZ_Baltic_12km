from eje import *
import scipy.ndimage as ndi
g=np.load(P/'suelo_norte.npy')
def Y(p):return suelo(g,*p.T)
zones=[(16817669,0.0,48.,42),(16817687,48.,99.,47),(16817688,99.,138.,35),(16817718,138.,176.,35),(16817720,176.,220.,39),(16817721,220.,263.,41),(16817725,263.,284.,27)]
def section():
 st=np.concatenate([np.linspace(a,b,n,endpoint=False)for i,a,b,n in zones]+[np.array([zones[-1][2]])])
 path,normal,r=shapeat(st)
 zag=fade(st/2.6)*fade((284.-st)/2.58)
 h0=heights(vis,path)
 h=np.where(st<245.,2.650000095,h0)
 def row(x,dy):return np.c_[path[:,0]+x*normal[:,0],h+dy,path[:,1]+x*normal[:,1]]
 pol=[]
 for j,side in enumerate([-1.,1.]):
  w=r[:,j].copy()
  # Anticipate the wet contour of the lake, which widens asymmetrically.
  if j==0:
   w-=.26*np.exp(-((st-3)/2)**2)+.55*np.exp(-((st-80)/3.1)**2)
   w+=.86*np.exp(-((st-12)/3.4)**2)+1.55*fade((st-272)/7)
  else:
   w-=.39*np.exp(-((st-4.9)/2.7)**2)
   w+=.51*np.exp(-((st-10)/2.)**2)+.35*np.exp(-((st-3)/1.9)**2)+2.1*fade((st-274)/6)
  # Shoals alternate sides. Width and depth are set independently. Keep a gently sloping bottom.
  depth=(.245+.467*r[:,2])*(1.+.092*np.sin(.39*st+2*j)+.058*np.cos(.74*st+.89*j))
  toe=w*(.313+.066*np.sin(.41*st+j*2.)+.033*np.cos(.78*st+j))
  crest=.112+.042*np.cos(st*.411+2.6*j)+.024*np.cos(st*.871+1.6*j)
  rise=depth/(w-toe)
  crown=w+crest/rise
  end=w+3.46
  if j==0:
   end+=1.46*np.exp(-((st-12)/2.9)**2)+1.16*np.exp(-((st-227)/4)**2)+.54*np.exp(-((st-262)/3)**2)
   end-=1.9*np.exp(-((st-5.)/3)**2)+.93*np.exp(-((st-86.)/5)**2)+1.52*fade((st-268)/12)
  else:
   end+=1.45*np.exp(-((st-216.75)/3)**2)+1.14*np.exp(-((st-117.)/3)**2)+.96*np.exp(-((st-260)/4.)**2)
   end-=1.8*fade((st-272)/6)
  end=np.maximum(crown+.4,end)
  edge=row(side*end,crest-.043)
  bank=row(side*crown,crest)
  bottom=row(side*toe,-depth)
  pol.extend([edge,bank,bottom]if j==0 else [bottom,bank,edge])
 m=np.stack(pol,axis=1)
 # Expand into the shore of the lake, maintaining the bank under the outward turn.
 def guide(k,anchors):
  a=np.array(anchors);inds=st>=a[0,0]
  q=CubicSpline(a[:,0],a[:,1:],bc_type='natural')(st[inds])
  m[inds,k,0]=q[:,0];m[inds,k,2]=q[:,1]
  if k in [1,4]:m[inds,k,1]=np.maximum(m[inds,k,1],heights(vis,q)+.096+.024*np.sin(st[inds]))
 guide(4,[[273,1527.72,1394.6],[275,1527.35,1397.16],[277,1526.21,1399.18],[278.5,1525.38,1401.03],[280,1525.64,1402.84],[282,1529.05,1403.68],[284,1534.,1403.6]])
 guide(5,[[273,1530.8,1395.0],[275,1530.25,1397.84],[277,1529.68,1399.13],[278.5,1529.44,1399.84],[280,1529.77,1400.47],[282,1531.07,1401.46],[284,1535.,1402.08]])
 guide(2,[[278,1521.03,1397.89],[280,1519.35,1399.7],[282,1517.45,1404.52],[284,1514.45,1408.4]])
 guide(3,[[275,1525.,1396.6],[279,1523.31,1401.4],[281,1522.45,1404.55],[284,1527.12,1411.8]])
 guide(1,[[273,1520.43,1393.74],[275,1519.62,1395.48],[277.5,1517.98,1396.64],[280,1515.36,1397.06],[282,1512.,1397.37],[284,1507.,1396.27]])
 guide(0,[[273,1518.14,1393.42],[275,1517.20,1394.03],[277.5,1515.9,1394.6],[280,1514.0,1394.86],[282,1511.,1394.91],[284,1506.,1394.26]])
 # Follow the outside of the submerged tip, without straightening the island.
 ind=(st>76.5)&(st<89.6)
 a=np.array([[76.2,1460.54,1220.33],[78,1460.66,1222.50],[80,1460.62,1225.14],[82,1461.13,1228.05],[83.8,1461.72,1230.39],[84.9,1462.50,1231.55],[86,1464.04,1231.98],[87.1,1465.47,1232.19],[88.1,1466.56,1232.68],[89.2,1467.06,1233.6],[90.3,1467.20,1234.66]])
 m[ind,1,0],m[ind,1,2]=CubicSpline(a[:,0],a[:,1:])(st[ind]).T
 m[ind,1,1]=2.748+.045*fade((st[ind]-84.)/3)
 # Keep the south toe and the gravel at the previous mouth disjoint.
 m[0,5,0]=1431.32
 m[0,5,2]=1154.28
 m[1,5,0]=1431.89
 m[1,5,2]=1153.46
 # Blend into the existing land at the ends.
 for j in range(6):
  v=m[:,j];q=v[:,::2]
  alpha=zag.copy()
  v[:,1]=alpha*v[:,1]+(1-alpha)*np.minimum(v[:,1],Y(q)-.21)
  if j in (0,5):
   v[:,1]=np.minimum(v[:,1]+.078,Y(q)-.042)
 # Always hide the outside skirt, also between vertices.
 for k in (0,5):
  for j in range(2):
   a=m[:-1,k];b=m[1:,k];u=np.linspace(0,1,39)
   v=a[:,None,:]+u[None,:,None]*(b-a)[:,None,:]
   excess=np.maximum(0,(v[:,:,1]-Y(v.reshape(-1,3)[:,::2]).reshape(len(a),-1)).max(1)+.022)
   m[:,k,1]-=np.maximum(np.r_[0,excess],np.r_[excess,0])
 for k in (0,-1):
  A=m[k,:-1];B=m[k,1:];v=A[:,None,:]+np.linspace(0,1,80)[None,:,None]*(B-A)[:,None,:]
  excess=np.maximum(0,(v[:,:,1]-Y(v.reshape(-1,3)[:,::2]).reshape(len(A),-1)).max(1)+.032)
  m[k,:,1]-=np.maximum(np.r_[0,excess],np.r_[excess,0])
 # Roll each underwater slope into a broad bed. Control minimum depth by
 # triangulated clearance rather than forcing depth through locked ground.
 weight=fade((st-1.6)/4.3)*fade((276.-st)/6.7)
 clearance=np.min([h-Y(path+normal*u)for u in np.linspace(-1.04,1.04,9)],axis=0)
 cap=ndi.gaussian_filter1d(ndi.minimum_filter1d(clearance,size=3),1.01)
 d0=(.252+.415*r[:,2])*(1.+.037*np.cos(st*.53)+.022*np.sin(.22*st))
 central=np.minimum(d0,np.maximum(.414,.96*cap))
 pairs=[]
 for side,(edge,crest,foot) in enumerate([(0,1,2),(5,4,3)]):
  a=m[:,crest];b=m[:,foot]
  old=b.copy()
  fraction=.624+.049*np.sin(st*.48+1.24*side)
  bend=a+fraction[:,None]*(old-a)
  b1=path+normal*((2*side-1)*np.maximum(.87,r[:,side]*(.285+.031*np.cos(st*.46+side))))[:,None]
  goal=h-central*(1.+.014*np.cos(st*.59+2.7*side))
  b[:,::2]+=weight[:,None]*(b1-b[:,::2])
  b[:,1]+=weight*(goal-b[:,1])
  bend[:,1]+=weight*(h-central*(.736+.042*np.cos(st*.33+1.9*side))-bend[:,1])
  # Retain the selected shoreline. Reproject each knee on the bank slope
  # down to 80 percent of the original slope length.
  v=np.divide(a[:,1]-bend[:,1],np.maximum(.08,a[:,1]-old[:,1]))
  factor=np.clip(v,.49,.79)
  bend[:,::2]+=weight[:,None]*((factor-fraction)[:,None]*(old[:,::2]-a[:,::2]))
  pairs.append([m[:,edge],a,bend,b])
 m=np.stack([*pairs[0],*pairs[1][::-1]],axis=1)
 return st,m
def make():
 st,m=section();tri=[];tags=[]
 for ix in range(len(st)-1):
  for j in range(m.shape[1]-1):
   # The shorter diagonal reduces visible seams on the cross-slope.
   v=np.array([m[ix,j],m[ix+1,j],m[ix+1,j+1],m[ix,j+1]])
   ac=np.linalg.norm(v[0]-v[2]);bd=np.linalg.norm(v[1]-v[3])
   q= v[[[0,1,2],[0,2,3]]] if ac<bd else v[[[0,1,3],[1,2,3]]]
   tri.extend(q);tags.extend([ix]*2)
 t=np.array(tri);idx=np.array(tags)
 pc=sh.polygons(t[:,:,::2])
 ar=sh.area(pc)
 z=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 bad=z[:,1]<0
 print('mínimo',ar.min(),'invertidos',bad.sum(),st[idx[bad]][:8])
 print('solape',ar.sum()-sh.union_all(pc).area)
 print('pendiente',np.percentile(np.linalg.norm(z[:,::2],axis=1)/abs(z[:,1]),[90,96,99,100]))
 out={i:t[(st[idx]>=a)&(st[idx]<b)]for i,a,b,n in zones}
 return t,out
def plus(db,t):
 a=db.db.copy()
 for key,y,i in [('vista',pad,16817721),('agua',pad,16817721),('grava',t,16817669),('gravaV',t,16817669)]:
  a[key]=np.vstack([a[key],y]);a[key+'id']=np.r_[a[key+'id'],np.full(len(y),i)]
 return DB(a,db.visible)
def audit(t,j=1):
 db=plus(dbs[j],t)
 before=river(dbs[j],'Z1',grid,domain)
 w=river(db,'Z1',g,domain)
 main=components(w)[0]
 print('wet',round(w.area-before.area,2),'cambios',round(w.difference(before).area,2),round(before.difference(w).area,2))
 print('isla',w.symmetric_difference(before).intersection(islands).area)
 print('cuerpos',[(round(a.area,3),[round(x,2)for x in a.bounds])for a in components(w)[6:]][:8])
 print('islas',[(round(sh.Polygon(a).area,3),np.round(a.bounds,1).tolist())for a in main.interiors][:7])
 for rad in (1.25,1.6):
  print('paso',rad,[(round(p.area),round(p.bounds[1]),round(p.bounds[3]))for p in components(main.buffer(-rad)) if p.area>3][:6])
 d=low(c)-np.maximum(Y(c),heights(t,c));print('lecho',np.percentile(d,[0,10,50,100]),c[d.argmin()],s[d.argmin()])
 return w
if __name__=='__main__':
 t,out=make()
 overview(g,plus(dbs[1],t),'m');audit(t)

