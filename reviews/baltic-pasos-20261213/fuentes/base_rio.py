from conexion import *
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
U=Path(os.environ['BALTIC_U'])
DEST=Path(os.environ['BALTIC_DEST'])
parent=read(O/'Baltic-Paisaje.json')
g0=np.load(A/'definitivo.npy')
assert parent['mundo']==read(A/'relieve03/relectura.json')['wrp'] and hashlib.sha256(g0.tobytes()).hexdigest()==parent['controles']['altura_sha']
# This pass starts at certified water IDs for the five pairs. No station fitting.
ref=read(A/'perfiles.json')
pts=read(A/'pendientes.json')['localizaciones']
assert len(pts)==116
names0={x['key']:i for i,x in enumerate(ref)}
def group():
 groups=[];prev=None
 for i,p in enumerate(pts):
  k=names0[p['cauce']]; s=p['s']; loc=np.flatnonzero((aix[:,7]==k)&(aix[:,6]==s))
  assert len(loc)==1 and abs(aix[loc[0],:2]-[p['x'],p['z']]).max()<.051
  p.update(n=i+1,key=k,ix=int(loc[0]))
  if not groups or prev['key']!=k or s-prev['s']>75:groups.append([])
  groups[-1].append(p);prev=p
 return groups
zones1=[]
def bounds(points,margin=74):
 x,z=np.array([[p['x'],p['z']]for p in points]).T
 x0=int(np.round((x.min()+x.max())/2));z0=int(np.round((z.min()+z.max())/2))
 rad=int(np.ceil(max(np.ptp(x),np.ptp(z))/2))+margin
 return x0,z0,rad
def stem(points):
 return str(points[0]['n'])+('–'+str(points[-1]['n']) if len(points)>1 else '')
def surname(p):
 return p['cauce'].replace('stream_0','A').replace('river_','R')
def imgfont(px=15,bold=False):return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',px)
class Inventory:
 def __init__(self,extras=None,kinds=('laminas','lechos')):
  self.db={};self.extra={} # PBO already contains both previous extensions.
  if extras:self.extra.update(extras)
  for k in kinds:
   tri=np.load(k+'.npy',mmap_mode='r')
   ids=np.load(k+'Id.npy',mmap_mode='r')
   self.db[k]=(tri,ids,cKDTree(tri[:,0,::2]))
 def local(self,k,x,z,r,ids=False):
  t,b,tree=self.db[k]
  ind=tree.query_ball_point([x,z],r+32,p=np.inf)
  q=t[ind];v=b[ind]
  if k=='laminas':
   use=~np.isin(v,list(self.extra))
   q=np.concatenate([q[use]]+list(self.extra.values()))
   v=np.concatenate([v[use]]+[np.full(len(d),idx) for idx,d in self.extra.items()])
  inside=((q[:,:,::2].min(1)<=[x+r,z+r])&(q[:,:,::2].max(1)>=[x-r,z-r])).all(1)
  return (q[inside],v[inside]) if ids else q[inside]
def raster(t,x,z,step,n):
 # north-up floor and water heights from barycentric coordinates on the contact triangles
 y=np.full((n,n),-80.,'f8')
 if not len(t):return y
 q=(t[:,:,::2]-[x,z])/[step,-step]+(n-1)/2.
 lo=np.minimum(n,np.maximum(0,np.ceil(q.min(1)-1e-7).astype(int)))
 hi=np.maximum(-1,np.minimum(n-1,np.floor(q.max(1)+1e-7).astype(int)))
 good=np.all(hi>=lo,axis=1)
 lo=lo[good];hi=hi[good];t=t[good];q=q[good]
 for sl in [slice(i,i+1500) for i in range(0,len(q),1500)]:
  bound=lo[sl];size=hi[sl]-bound+1;counts=size[:,0]*size[:,1]
  k=np.repeat(np.arange(len(counts)),counts)
  o=np.arange(len(k))-np.repeat(np.cumsum(counts)-counts,counts)
  j=bound[k,0]+o%size[k,0];i=bound[k,1]+o//size[k,0]
  a=q[sl,0];u=q[sl,1]-a;v=q[sl,2]-a
  det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
  dx,dy=j-a[k,0],i-a[k,1];scale=np.where(abs(det[k])<1e-12,np.nan,det[k])
  al=(dx*v[k,1]-dy*v[k,0])/scale;be=(dy*u[k,0]-dx*u[k,1])/scale
  ok=(al>=-1e-7)&(be>=-1e-7)&(al+be<=1.0000001)
  data=t[sl][k[ok],:,1]
  np.maximum.at(y,(i[ok],j[ok]),data[:,0]*(1-al[ok]-be[ok])+data[:,1]*al[ok]+data[:,2]*be[ok])
 return y
def scene(db,grid,x,z,r,n):
 step=r*2/(n-1)
 xx,zz=np.meshgrid(x+np.linspace(-r,r,n),z-np.linspace(-r,r,n))
 m=suelo(grid,xx,zz)
 w=raster(db.local('laminas',x,z,r),x,z,step,n)
 gravel=raster(db.local('lechos',x,z,r),x,z,step,n)
 return m,w,gravel
def draw(m,w,b,step,simple=False):
 floor=np.maximum(m,b)
 depth=np.maximum(w,.75)-floor
 d,u=np.gradient(floor,step)
 light=1.+(-u*.46-d*.54+.62)*.64/np.sqrt(1+u*u+d*d)-.34
 color=np.where((w>0)[:,:,None],[178,140,82],[167,177,128])
 color=np.where((b>m)[:,:,None],[203,189,172],color)*light[:,:,None]
 color=np.where(((.75>floor)&(w<=.75))[:,:,None],[66,111,161],color)
 color=np.where(((w>.75)&(depth>0))[:,:,None],np.array([113,210,212])[None,None,:]-np.clip(depth[:,:,None]/.65,0,1.05)*np.array([97,93,76]),color)
 return Image.fromarray(np.clip(color,0,255).astype('u1'))
def tile(db,p,grid=g0,n=321,marks=True):
 x,z,r=bounds(p)
 m,w,b=scene(db,grid,x,z,r,n)
 img=draw(m,w,b,r*2/(n-1))
 d=ImageDraw.Draw(img)
 def pix(a):return tuple(np.rint(((np.array(a)-[x,z])/[r,-r]+1)*(n-1)*.5).astype(int))
 if marks:
  axis=aix[(aix[:,7]==p[0]['key'])&(aix[:,6]>=p[0]['s']-r*1.6)&(aix[:,6]<=p[-1]['s']+r*1.6)]
  for q in axis[::4]:
   i,j=pix(q[:2]);d.ellipse((i-1,j-1,i+1,j+1),fill='#f8edd3')
  for a in p:
   y=aix[a['ix']];k=pix(y[:2])
   d.line([pix(y[:2]-15*y[4:6]),pix(y[:2]+15*y[4:6])],fill='#f86838',width=1)
   d.ellipse((k[0]-3,k[1]-3,k[0]+3,k[1]+3),outline='#a02a17',width=2)
 d.rectangle((0,0,n-1,18),fill='#13443d')
 d.text((4,-1),stem(p)+'   '+surname(p[0])+' '+str(p[0]['nombre'])+'    '+str(x)+','+str(z),fill='white',font=imgfont(13,True))
 return img
def sheets():
 db=Inventory()
 print('zonas',len(zones1),'puntos',sum(map(len,zones1)))
 n=316
 for j in range(0,len(zones1),16):
  out=Image.new('RGB',(4*n,4*n),'#efefed')
  for a,p in enumerate(zones1[j:j+16]):out.paste(tile(db,p,n=n),(a%4*n,a//4*n))
  out.save(U/f's{j//16}.png');print(j)
if __name__=='__main__':sheets()
