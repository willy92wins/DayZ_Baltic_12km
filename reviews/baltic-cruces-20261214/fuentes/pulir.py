from revisar import *
from dibujo import *
from scipy.ndimage import distance_transform_edt as edt
# Each patch stays at its own shore. Its outer skirt always cuts into the slope.
spots2={'LE':[(5682,5376,12,16819810),(5652,5394,8,16819811)],
'SA':[(5937,4530,12,16819886),(6036,4500,12,16819887),(6126,4416,9,16819922)],
'Z1':[(1422,1162,8,16817686)]}
def relieve(k):
 h=west() if k=='Z1' else np.load(P/(k+'1.npy'))
 # Shift only exposed shoulders away from the adjacent roots.
 custom={'LE':[(5652,5394,2.095),(5646,5394,2.36),(5688,5382,1.951),(5682,5388,1.976),(5688,5388,2.34),(5694,5382,2.952),(5676,5388,2.04)],
 'SA':[(5934,4536,2.794),(5940,4536,2.26),(5946,4536,2.05),(6126,4416,3.21),(6126,4422,3.21),(6132,4416,2.60),(6120,4434,2.75),(6132,4428,3.215)],
 'Z1':[(1416,1158,3.14),(1416,1164,3.19),(1422,1170,3.053),(1428,1164,2.45)]}
 for x,z,y in custom[k]:
  assert not freeze[where(x,z)];h[where(x,z)]=y
 return h
def roundbank(g,d,k,spec):
 x,z,r,oid=spec
 step=.75
 # Sample the original triangles, including small slivers where different bands meet.
 m=int(np.ceil(r/step));u,v=np.meshgrid(np.arange(-m,m+1),np.arange(-m,m+1))
 X=x+step*u;Z=z-step*v;p=np.c_[X.ravel(),Z.ravel()]
 grid0=suelo(g,X,Z)
 c=heights(d[0].local('laminas',x,z,r+3),p).reshape(X.shape)
 a=heights(d[1].local('laminas',x,z,r+3),p).reshape(X.shape)
 y=np.maximum(c,a)
 visible=river(d[1],k,g,(x,z,r+9))
 impact=blocked(win[k],freeze if k!='Z1'else fixed['humedal']|fixed['nucleo'])
 # Signed distance in metres to the actual edge and a low-pass tangent field.
 dense=5
 uu=np.linspace(-m*step,m*step,2*m*dense+1)
 fill=sh.contains_xy(visible,x+uu[None,:],z-uu[:,None])
 dist=(edt(~fill)-edt(fill))*step/dense
 D=dist[::dense,::dense]
 sigma={'Z1':1.68,'LE':1.44,'SA':1.69}[k]
 smooth=nd.gaussian_filter(dist,sigma/step*dense)[::dense,::dense]
 # Remove only shallow angular spurs. Retain the shared core and existing anchor depths.
 bump=.30 if k=='LE' else .23
 s=np.maximum(-.22,smooth+bump)
 s=np.minimum(s,D+.87)
 s=np.where(D<-.90,np.minimum(s,D+.61),s)
 edge=sh.distance(impact,sh.points(p)).reshape(X.shape)
 target=y+.154*s
 # Taper before protected soil, plant bases, the original gravel and the change of water level.
 area=(abs(D)<1.86)&(y>0)&(np.maximum(abs(X-x),abs(Z-z))<r-1.15)
 roots=near(wood,x,z,r+3)[:,::2]
 if len(roots):area&=cKDTree(roots).query(p)[0].reshape(X.shape)>.96
 area&=edge>1.10
 if k=='Z1':area&=(Z>1157.2)&(X<1429)
 if k=='LE'and x==5682:area&=(Z>5371.1)
 keep=area&(target>grid0+.006)&(target<grid0+.43)
 top=np.where(keep,target,grid0-.059)
 # The support is kept beneath the current terrain all around the patch.
 pts=np.stack([X,top,Z],2).reshape(-1,3)
 j=np.arange(keep.size).reshape(keep.shape)[:-1,:-1].ravel()
 n=keep.shape[0]
 ix=(j[:,None]+[0,1,n+1,0,n,n+1]).reshape(-1,3)
 tri=pts[ix[keep.ravel()[ix].any(1)]]
 return tri
def hacer(k,im=True):
 g=relieve(k)
 before=dbs
 if k=='Z1':
  _,gr,more=zWest()
  before=[add(d,gr,-1,more) for d in dbs]
 changes={}
 after=before
 for spec in spots2[k]:
  x,z,r,oid=spec
  patch=roundbank(g,before,k,spec);changes[oid]=patch
  after=[add(d,patch,oid)for d in after]
  print(k,x,len(patch))
 if not im:return g,after,changes
 if k!='Z1':
  print('giro',mark(k,g,after[1]))
 spots3=spots[k] if k!='Z1' else [(1426,1159,14)]
 n=328
 sheet=Image.new('RGB',(n*len(spots3),2*n))
 for i,(x,z,r) in enumerate(spots3):
  sheet.paste(show(k,g,x,z,r,n,before[1]),(n*i,0));sheet.paste(show(k,g,x,z,r,n,after[1]),(n*i,n))
 sheet.save(P/(k+'pulido.png'))
 for d in after:
  w=river(d,k,g);a=initial(k,d.visible)
  e=w.symmetric_difference(a).intersection(blocked(win[k],freeze if k!='Z1'else fixed['humedal']))
  rr=near(wood,*win[k])[:,::2]
  print('limites',round(e.area,5),np.sum(sh.intersects_xy(w,*rr.T)&~sh.intersects_xy(a,*rr.T)),wetcheck(k,w,.60))
 return g,after,changes
if __name__=='__main__':
 for k in ('LE','SA','Z1'):hacer(k)
