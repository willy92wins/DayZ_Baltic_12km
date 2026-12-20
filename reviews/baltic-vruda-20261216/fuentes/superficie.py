from base import *
from scipy import ndimage as ndi
from collections import Counter
import math
sectors={
 'VR1':[19399459,19395291,16829719,19395290],
 'ORET':[16821309,16821310],
 'VR2':[19399454,19394389],
 'MSH':[16821048],
 'CHN':[16821774],
 'CHS':[16819708],
 'LAGE':[16821152],
 'OREV':[16820613],
 'LAGN':[16820538],
}
at={i:k for k,items in sectors.items()for i in items}
siteids=list(at)
known=19395290
stone=r'dz\water\streambed\data\cp_stream_gravel_co.paa'
oldmat=world+'/streams/data/grava13.rvmat'
support=world+'/streams/data/vruda16'
mat=support+'.rvmat'
mask=support+'_mask.paa'
def source(i):
 if i==known:
  f=D/'origen1604/b4d946ccff09.p3d'
  assert sha(f)=='b4d946ccff09f8a13c27bfc17b855d71df15471571abefe44cae0bee1acf0723'
  assert code(data(model(i)))=='f8d0dd2708cf6e84f1309a640cc26072ea68ef94f96a1e9334648b52ea4fddfa'
 else:
  f=B/'mlod'/model(i)
  assert sha(f)==hcat[i]['sha'] and code(data(model(i)))==hcat[i]['compiled']
 assert len(np.flatnonzero(tab['model']==item(i)['model']))==1
 return f
def pos(i):
 assert np.array_equal(pose(i)[:3],np.eye(3))
 return pose(i)[3]-xyz(odol(i).model_info.bounding_center)
def sel(l,s):
 return [l.faces[j]for j in s.get_face_indices(l.faces)]
def triangles(i,l,tag):
 tex=lambda s:l.textures[s.texture_index].lower() if s.texture_index>=0 else ''
 fs=[f for s in l.sections if tag(tex(s)) for f in sel(l,s)]
 v=np.array([xyz(q)for q in l.vertices])@pose(i)[:3]+pose(i)[3]
 return np.array([v[[f.vertex_indices[0],x,y]]for f in fs for x,y in pairwise(f.vertex_indices[1:])]).reshape(-1,3,3)
def grava(t):return t==stone
def agua(t):return t.endswith(('streams_flowmap_ca.paa','normalmap1_dxt5.paa'))
@lru_cache(40)
def getgeo(i):
 l=odol(i).lods[0]
 return triangles(i,l,grava),triangles(i,l,agua)
def raster(t,x,z,step,n):
 y=np.full((n,n),-90.,'f8')
 if not len(t):return y
 q=(t[:,:,::2]-[x,z])/[step,-step]+(n-1)/2.
 lo=np.minimum(n,np.maximum(0,np.ceil(q.min(1)-1e-7).astype(int)))
 hi=np.maximum(-1,np.minimum(n-1,np.floor(q.max(1)+1e-7).astype(int)))
 for j in np.flatnonzero(np.all(hi>=lo,axis=1)):
  l,r=lo[j];p,s=hi[j]
  a=q[j,0];b,c=q[j,1:]-a
  det=b[0]*c[1]-c[0]*b[1]
  if abs(det)<.00001:continue
  u=np.arange(l,p+1)[None,:]-a[0];v=np.arange(r,s+1)[:,None]-a[1]
  U=(c[1]*u-c[0]*v)/det;V=(b[0]*v-b[1]*u)/det
  ok=(U>=-1e-6)&(V>=-1e-6)&(U+V<=1.000001)
  a0,b0,c0=t[j,:,1]
  dst=y[r:s+1,l:p+1]
  np.maximum(dst,a0+U*(b0-a0)+V*(c0-a0),out=dst,where=ok)
 return y
def fade(z):
 z=np.clip(z,0.,1.);return z*z*(3.-2.*z)
def land(X,Z):
 x=int(np.mean(X)//384);z=int((12288-np.mean(Z))//384)
 name=world+f'/data/layers/m_{x:03}_{z:03}_lca.paa'
 m=data(name)
 a=textura(m)
 assert a.shape==(512,512,4)
 grid=np.stack([12288-Z-384*z+63.5,X-384*x+63.5])
 assert grid.min()>=0 and grid.max()<=511
 return name,code(m),np.array([ndi.map_coordinates(a[:,:,k].astype(float)/255.,grid,order=1) for k in range(3)])
def local(k):
 items=sectors[k]
 G,W=[np.vstack(t)for t in zip(*(getgeo(i)for i in items))]
 assert len(G)>10 and len(W)>0
 low,high=G.min((0,1))[::2],G.max((0,1))[::2]
 x,z=(low+high)*.5
 # Un único espacio X/Z por tramo, también en las juntas entre modelos.
 width=np.ceil(np.max(high-low)+7.5)
 assert width<90
 return G,W,x,z,width
@lru_cache(None)
def vecinos():
 p=np.array([v.startswith(('baltic_water_v30/','baltic_stream_pilot/',world+'/streams/')) for v in names])
 return tab[p[tab['model']]]
@lru_cache(12)
def colindantes(k):
 G,W,x,z,width=local(k)
 a=vecinos()
 ii=a['ids'][np.max(abs(a['matrix'][:,9::2]-[x,z]),axis=1)<width/2+68]
 others=[int(i) for i in ii if i not in sectors[k]]
 wav=[];bed=[];cc=[]
 for i in others:
  b,w=getgeo(i)
  for q,out in [(w,wav),(b,bed)]:
   t=q[:,:,::2]-[x,z]
   use=(t.min(1)<width/2+1).all(1)&(t.max(1)>-width/2-1).all(1)
   if use.any():
    out.append(q[use]);cc.append(i)
 return np.vstack([np.empty((0,3,3))]+bed),np.vstack([np.empty((0,3,3))]+wav),sorted(set(cc))
def state(k,n,save0=True):
 G,W,x,z,width=local(k);step=width/n
 u=np.arange(n)*step-step*(n-1)*.5
 xx,zz=np.meshgrid(x+u,z-u)
 name,h,m=land(xx,zz)
 g=raster(G,x,z,step,n)
 gb,wb,other=colindantes(k)
 w=raster(np.vstack((W,wb)),x,z,step,n)
 floor=np.maximum(alturas(xx,zz),raster(gb,x,z,step,n))
 # Sin extrapolar cotas de agua a terrenos secos.
 top=np.maximum(g,floor);using=g>=floor
 wet=(w>top+.008)
 signed=(ndi.distance_transform_edt(~wet)-ndi.distance_transform_edt(wet))*step
 edge=(ndi.distance_transform_edt(using)-ndi.distance_transform_edt(~using))*step
 return xx,zz,g,w,top,using,wet,signed,edge,step,name,h,m
if __name__=='__main__':
 for k,ii in sectors.items():
  for i in ii:source(i)
  G,W,x,z,width=local(k)
  a,b,g,w,top,using,wet,d,t,st,name,h,m=state(k,288)
  dry=using&~wet
  print(k,len(G),len(W),width,'seco',round(dry.sum()*st*st,1),'máx',round(d[dry].max(),2),'borde',m[:,dry&(t<.51)].mean(1).round(2).tolist(),name.split('/')[-1],flush=True)
