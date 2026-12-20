from fuentes import *
from shapely.geometry import Polygon, Point,shape
from shapely.ops import nearest_points
from PIL import Image,ImageDraw,ImageFont
from scipy.spatial import cKDTree
import shapely.ops as ops
import shapely as sh
import warnings
def eq(t):
 x=t[:,:,0];z=t[:,:,2]
 return np.linalg.solve(np.stack([x,z,np.ones_like(x)],axis=2),t[:,:,1,None])[:,:,0]


def terrain(g,x,z,r):
 i,j=np.mgrid[max(0,int(np.floor((12282-z-r)/6))):min(2047,int(np.ceil((12282-z+r)/6))),max(0,int(np.floor((x-r)/6))):min(2047,int(np.ceil((x+r)/6)))]
 i=i.ravel()[:,None]+[0,0,1,1];j=j.ravel()[:,None]+[0,1,0,1]
 q=np.stack([6*j,g[i,j],12282-6*i],axis=2)
 return q[:,[0,1,3,0,2,3],:].reshape(-1,3,3)
def clip_plane(water,floor,eps,above=True):
 # Pairs of planar triangles. The depth is affine on every convex overlap.
 # Select only the part where water is above soil (or below gravel).
 wp=sh.polygons(water[:,:,::2]);fp=sh.polygons(floor[:,:,::2])
 a,b=sh.STRtree(fp).query(wp)
 polys=sh.intersection(wp[a],fp[b])
 ok=sh.area(polys)>1e-10
 a,b,polys=a[ok],b[ok],polys[ok]
 if not len(polys):return a,polys
 eq1,eq2=eq(water),eq(floor)
 coef=eq1[a]-eq2[b];coef[:,2]-=eps
 if not above:coef=-coef
 coords,reverse=sh.get_coordinates(polys,return_index=True)
 val=np.einsum('ij,ij->i',coords,coef[reverse,:2])+coef[reverse,2]
 assert (np.diff(reverse)>=0).all()
 loc=np.r_[0,np.flatnonzero(np.diff(reverse))+1,len(coords)]
 assert len(loc)==len(polys)+1
 low=np.minimum.reduceat(val,loc[:-1]);high=np.maximum.reduceat(val,loc[:-1])
 cuts=np.flatnonzero((low<0)&(high>0))
 for j in cuts:
  f=val[loc[j]:loc[j+1]];u=coords[loc[j]:loc[j+1]]
  points=[]
  for ix in range(1,len(f)):
   if (f[ix-1]>0)!=(f[ix]>0):
    points.append(u[ix-1]+(u[ix]-u[ix-1])*f[ix-1]/(f[ix-1]-f[ix]))
   if f[ix]>0:points.append(u[ix])
  polys[j]=Polygon(points) if len(points)>=3 else Polygon()
 valid=(high>0)&(sh.area(polys)>1e-10)
 return a[valid],polys[valid]
def flat(t):
 x=t[:,:,0];z=t[:,:,2]
 return t[np.abs((x[:,0]-x[:,2])*(z[:,1]-z[:,2])-(x[:,1]-x[:,2])*(z[:,0]-z[:,2]))>1e-9]
def join(parts):
 p=sh.union_all(parts,grid_size=.00001)
 if p.geom_type=='GeometryCollection':p=sh.union_all([g for g in sh.get_parts(p)if g.area>0],grid_size=.00001)
 return p
def wet(w,g,b,rng,eps=.001,sea=False):
 x,z,r=rng;t=terrain(g,x,z,r);w=flat(w);b=flat(b)
 clip=sh.box(max(0,x-r),max(0,z-r),min(12282,x+r),min(12282,z+r))
 if sea:
  # Two sea-plane triangles avoid merging an inland pond and a neighbouring low by construction.
  q=np.array([[x-r,.75,z+r],[x+r,.75,z+r],[x-r,.75,z-r],[x+r,.75,z-r]])
  w=q[[[0,1,3],[0,2,3]]]
  t=t[np.min(t[:,:,1],axis=1)<.75]
  b=b[np.max(b[:,:,1],axis=1)>.75-eps]
 if not len(w) or not len(t):return Polygon()
 idx,parts=clip_plane(w,t,eps)
 if not len(idx):return Polygon()
 if len(b):
  bi,bparts=clip_plane(w,b,eps,False)
  if len(bi):
   u=np.intersect1d(idx,bi)
   for i in u:
    mask=idx==i
    parts[mask]=sh.difference(parts[mask],join(bparts[bi==i]),grid_size=.00001)
 return join(parts).intersection(clip)
def components(p):
 return sorted([q for q in sh.get_parts(p) if q.area>.00005],key=lambda q:-q.area)


def lamina(t,points):
 tree=sh.STRtree(sh.points(points))
 w=np.full(len(points),-80.)
 for first in range(0,len(t),50000):
  b=t[first:first+50000];idx,pk=tree.query(sh.polygons(b[:,:,::2]),predicate='intersects')
  A=b[idx,0];u=b[idx,1]-A;v=b[idx,2]-A
  det=u[:,0]*v[:,2]-v[:,0]*u[:,2]
  det=np.where(abs(det)<1.e-10,np.nan,det)
  dx,dz=(points[pk]-A[:,::2]).T
  val=A[:,1]+(dx*v[:,2]-dz*v[:,0])/det*u[:,1]+(dz*u[:,0]-dx*u[:,2])/det*v[:,1]
  good=np.isfinite(val)
  np.maximum.at(w,pk[good],val[good])
 return w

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

win={'LE':(5664,5394,63),'SU':(8430,7566,66),'Z1':(1428,1158,48),'SA':(6012,4482,146)}
def boundary(t):return join(sh.polygons(flat(t)[:,:,::2]))
def near(a,x,z,r):return a[(abs(a[:,0]-x)<=r)&(abs(a[:,2]-z)<=r)]
wood=local[np.array([n.startswith('dz/plants') and 'phragmites'not in n and 'typha'not in n for n in names])[local['model']]]['matrix'][:,9:].astype(float)
def imgfont(px=15,bold=False):return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',px)
def face(lod,mat,key):
 v=np.array([xyz(q) for q in lod.vertices])
 ids=[]
 for part in lod.sections:
  if part.texture_index<0:continue
  name=lod.textures[part.texture_index].lower().split(chr(92))[-1]
  ok={'agua':'water' in name,'grava':'water' not in name,'vista':'normalmap1' in name or 'flowmap' in name,'gravaV':'gravel' in name,'rail':True}[key]
  if not ok:continue
  for i in part.get_face_indices(lod.faces):
   a=lod.faces[i].vertex_indices
   ids.extend([(a[0],x,y) for x,y in pairwise(a[1:])])
 if not ids:return np.empty((0,3,3))
 return v[np.array(ids)]@mat[:3]+mat[3]
def materialize(o,m,n):
 l=o.lods[0]
 if n.endswith('/rail/blt_06_0106.p3d'):
  t=face(o.lods[-1],m,'rail')
  vg=face(l,m,'gravaV')
  return dict(rail=t[t[:,:,1].max(1)>=4.],grava=t[t[:,:,1].max(1)<4.],gravaV=vg[vg[:,:,1].max(1)<4.])
 if '/rail/' in n or '/via/'in n or '/pavement/'in n:
  return {'rail' if '/rail/'in n else 'firme':face(o.lods[-1],m,'rail')}
 rw=next((lod for lod in o.lods if abs(lod.resolution-3e15)<1e9),None)
 if not rw:return {}
 contact=face(rw,m,'agua');vis=face(l,m,'vista')
 ground=face(rw,m,'grava')
 vg=face(l,m,'gravaV')
 if l.proxies and len(contact):
  proxy,=l.proxies
  k=proxy.model.replace(chr(92),'/').lower().strip('/')+'.p3d'
  if k not in children:children[k]=od.ODOL.from_bytes(data(k),strict=True)
  child=children[k];roof=child.lods[0];tr=proxy.transformation;a=tr.orientation
  assert not roof.proxies and roof.materials and all(m.material_name.lower().endswith('water_streambed.rvmat') for m in roof.materials)
  rot=np.stack([xyz(a.aside),xyz(a.up),xyz(a.dir)])
  vs=(np.array([xyz(q)for q in roof.vertices])+xyz(child.model_info.bounding_center))@rot+xyz(tr.position)
  fs=[(f.vertex_indices[0],y,z) for f in roof.faces for y,z in pairwise(f.vertex_indices[1:])]
  vis=vs[np.array(fs)]@m[:3]+m[3]
 if len(ground) and not len(vg):vg=ground
 return {'agua':contact,'vista':vis,'grava':ground,'gravaV':vg}
children={}
def extract():
 a={};searched=[]
 # include every placement previously intersecting the six audit windows, even outside the local radius
 records=read(PR/'evidencia/objetos.json')['capas'];ids={i for i,*_ in records}
 for item in fijos:
  i=int(item['ids'])
  if i not in pool and i not in ids:continue
  n=names[item['model']]
  if n.startswith('dz/') and not n.startswith('dz/water/'):continue
  if i not in pool:pool[i]=item
  out=materialize(obj(i),pose(i),n)
  for k,t in out.items():
   if len(t):a.setdefault(k,[]).append((t,i))
  searched.append(i)
 assert ids<=set(searched)
 db={}
 for k,pairs in a.items():
  db[k]=np.concatenate([t for t,i in pairs]);db[k+'id']=np.concatenate([np.full(len(t),i)for t,i in pairs])
  print(k,len(db[k]),len(pairs))
 np.savez(P/'scenes.npz',**db)
def masks():
 ref=np.load(R/'regional_outline_smoothing_v33'/'reference.npz')
 ar=np.load(R/'regional_outline_v1'/'reference.npz')
 x=np.arange(2048,dtype=float)*6;z=x[::-1,None]
 def poly(g):
  q=sh.union_all(g);sh.prepare(q)
  return sh.intersects_xy(q,x,z)
 gis=poly([sh.make_valid(sh.Polygon(t)).buffer(9) for t in atlas['reserve']])
 areas={'humedal':ar['wetlands'],'reserva':gis,'navegable':ref['fairway_support'],'isla':ref['island_support_conservative'],'nucleo':ref['islands']}
 pts=[]
 for i in pool:
  n=model(i)
  if not(n.startswith('dz/structures') or '/misc/stones' in n):continue
  r=7 if 'stones' in n else 10 if 'concrete' in n else 34 if '50' in n else 29 if '40' in n else 20
  pts.append(Point(pose(i)[3,::2]).buffer(r))
 areas['apoyos']=poly(pts)
 db=np.load(P/'scenes.npz')
 for src,name,pad in [('rail','tren',1.05),('firme','firme',.60)]:
  b=np.zeros_like(grid,dtype=bool)
  if src in db:
   for q in db[src][:,:,::2]/[6,-6]+[0,2047]:
    x0,z0=np.floor(q.min(0)-pad/6).astype(int);x1,z1=np.floor(q.max(0)+pad/6).astype(int)+2
    b[z0:z1,x0:x1]=True
  areas[name]=b
 np.savez_compressed(P/'limites.npz',**areas)
 ev=R.parent/'evidence/regional-foundation-v1'
 isles=read(ev/'protected-islands-game.json')['features'];reports=read(ev/'island-support-v7.json')['islands']
 keep=[]
 for idx,f in enumerate(isles):
  land=shape(f['geometry'])
  if land.distance(Point(1428,1158))<36:
   print('isla',idx,land.distance(Point(1428,1158)),land.bounds, reports[idx]['target_m'])
   keep.append([idx,f['geometry'],reports[idx]])
 save(P/'islas.json',keep)
if __name__=='__main__':extract();masks()
