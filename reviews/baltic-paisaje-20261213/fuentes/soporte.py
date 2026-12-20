from fuente import *
from scipy.spatial import cKDTree
R=W.parents[2]/'tests'
DES=Path('E:/DayZ-Baltic-Build/v30-v11/design')
def extent(t,pad=0):
 q=t[:,:,::2]/[6,-6]+[0,2047]
 lo=np.clip(np.floor(q.min(axis=1)-pad/6).astype(int),0,2046)
 hi=np.clip(np.floor(q.max(axis=1)+pad/6).astype(int),0,2046)
 return lo,hi
def lock(t,pad):
 mask=np.zeros((2049,2049),dtype=np.int32)
 for first in range(0,len(t),150000):
  lo,hi=extent(t[first:first+150000],pad);hi+=2
  for x,y,s in [(lo,lo,1),(hi,hi,1),(lo,hi,-1),(hi,lo,-1)]:
   np.add.at(mask,(y[:,1],x[:,0]),s)
 return mask.cumsum(0).cumsum(1)[:-1,:-1]>0
def expand(lo,hi):
 size=hi-lo+1;counts=size[:,0]*size[:,1]
 assert counts.max()<=4096
 k=np.repeat(np.arange(len(lo)),counts)
 o=np.arange(len(k))-np.repeat(np.cumsum(counts)-counts,counts)
 return k,lo[k,0]+o%size[k,0],lo[k,1]+o//size[k,0]
def build():
 road=lock(np.load('firme.npy'),.60)|lock(np.load(F/'firmes.npy'),.60)
 rail=lock(np.load('rail.npy'),1.05)
 gravel=lock(np.load('lechos.npy',mmap_mode='r'),.18)
 fixes=np.load('fijos.npy');names=read('nombres.json')
 geom=[]
 for item in fixes:
  name=names[item['model']]
  if not (name.startswith('dz/structures') or '/misc/stones' in name):continue
  x,y,z=item['matrix'][9:]
  r=7 if 'stones' in name else 10 if 'concrete' in name else 34 if '50' in name else 29 if '40' in name else 20
  geom.append(sh.Point(x,z).buffer(r))
 geom += [sh.box(2020,5340,2094,5435),sh.box(12130,8070,12288,8250),sh.box(11014,1268,11095,1350)]
 j=np.arange(2048,dtype=float)*6;i=j[::-1,None]
 def poly(g):
  q=sh.union_all(g);sh.prepare(q)
  return sh.intersects_xy(q,j,i)
 fixed=poly(geom)
 legacy=np.load(R/'regional_outline_smoothing_v33'/'reference.npz')
 areas=np.load(R/'regional_outline_v1'/'reference.npz')
 wetlands=areas['wetlands']
 park=poly([sh.make_valid(sh.Polygon(t)).buffer(9) for t in atlas['reserve']])
 protected=wetlands|park|legacy['island_support_conservative']|legacy['fairway_support']
 protected[[0,1,-1,-2],:]=True;protected[:,[0,1,-1,-2]]=True
 frozen=protected|road|rail|fixed|gravel
 print('mask',[(k,int(x.sum()))for k,x in locals().copy().items() if isinstance(x,np.ndarray)and x.shape==h.shape])
 np.savez('restricciones.npz',firme=road,tren=rail,grava=gravel,apoyos=fixed,reserva=park,humedal=wetlands,ambiental=protected,intacto=frozen,bancos=legacy['bank_support'],navegable=legacy['fairway_support'],mar=legacy['ocean'])
 tri=np.load('laminas.npy',mmap_mode='r')
 ceil=np.full((2047,2047),-80,dtype='f4')
 high=np.full((8192,8192),-80,dtype='f4')
 for start in range(0,len(tri),30000):
  t=tri[start:start+30000];lo,hi=extent(t,.005)
  k,x,y=expand(lo,hi);np.maximum.at(ceil,(y,x),t[:,:,1].max(1)[k])
  q=t[:,:,::2]/[1.5,-1.5]+[0,8188]
  lo=np.ceil(q.min(1)-1e-6).astype(int);hi=np.floor(q.max(1)+1e-6).astype(int)
  k,x,y=expand(lo,hi)
  a=q[:,0];u=q[:,1]-a;v=q[:,2]-a
  det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
  dx,dy=x-a[k,0],y-a[k,1]
  scale=np.where(abs(det[k])<1e-12,np.nan,det[k])
  alpha=(dx*v[k,1]-dy*v[k,0])/scale;beta=(dy*u[k,0]-dx*u[k,1])/scale
  ok=(alpha>=-1e-7)&(beta>=-1e-7)&(alpha+beta<=1.0000001)&(x>=0)&(y>=0)&(x<8192)&(y<8192)
  l=t[k[ok],:,1];lev=l[:,0]*(1-alpha[ok]-beta[ok])+l[:,1]*alpha[ok]+l[:,2]*beta[ok]
  np.maximum.at(high,(y[ok],x[ok]),lev)
 np.save('lamina15.npy',high)
 np.save('techo.npy',ceil)
 print('water',int(np.sum(high>0)),int(np.sum(ceil>0)))
if __name__=='__main__':build()
