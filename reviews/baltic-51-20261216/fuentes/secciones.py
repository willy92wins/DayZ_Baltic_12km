# Generadores del proyecto, reviews/baltic-road-20261213/mallas.py:3-81 y molde.py:5-37,50-67,127-133
from anclas import *
import subprocess as sp,_winapi
GRAVEL=r'dz\water\streambed\data\cp_stream_gravel_co.paa'
TIES=r'dz\structures\data\wood\wood_brown_co.paa'
RUST=r'dz\structures\data\metal\metal_darkred_rusty_co.paa'
IRON=r'dz\structures\data\metal\metal_grey_rusty_co.paa'
CAP=r'dz\structures\data\metal\metal_plate_bare_co.paa'
CON=r'dz\structures\roads\panels\data\concrete_panel_co.paa'
FE=r'dz\surfaces\data\roadway\metal_thick_ext.paa'
BED=r'dz\surfaces\data\roadway\gravel_small_ext.paa'
PLAT=r'dz\surfaces\data\roadway\concrete_ext.paa'

UP=np.array([0.,1.,0.])
VEC=np.array([1.,0.,1.])
def x3(v,y):
 return np.stack((v[...,0],y,v[...,1]),axis=-1)
def section(p,n,y,d,z):return x3(p+n*d,y+z)
def block(lod,points,faces,tex,uv=None,component=False,road=False,orient=None):
 # Each prism uses the inward winding of the native sample. Roadway stores the opposite normal.
 pts=np.asarray(points)
 if road:pts=np.rint(pts*[32768,131072,32768])/[32768,131072,32768]
 mid=pts.mean(axis=0)
 begin=len(lod.points)
 sel=py.Selection(lod.points,lod.faces) if component else None
 for xyz in pts:
  pt=py.Point();pt.coords=tuple(xyz)
  if component:pt.mass=1.;sel.points[pt]=1
  lod.points.append(pt)
 for ids in faces:
  a,b,c=pts[ids[0]],pts[ids[1]],pts[ids[2]]
  u=b-a;v=c-a
  nx=u[1]*v[2]-u[2]*v[1];ny=u[2]*v[0]-u[0]*v[2];nz=u[0]*v[1]-u[1]*v[0]
  size=math.sqrt(nx*nx+ny*ny+nz*nz)
  if size<1e-8:raise ValueError((ids,pts))
  ray=a-mid if orient is None else orient
  flip=(nx*ray[0]+ny*ray[1]+nz*ray[2])>0
  if flip:ids=ids[::-1]
  scale=(-1 if flip^road else 1)/size
  ni=len(lod.facenormals);lod.facenormals.append((nx*scale,ny*scale,nz*scale))
  f=py.Face(lod.points,lod.facenormals);f.texture=tex
  for i in ids:
   q=py.Vertex(lod.points,lod.facenormals);q.point_index=begin+i;q.normal_index=ni
   q.uv=tuple(uv[i]) if uv is not None else (float(i%2),float((i//2)%2))
   f.vertices.append(q)
  if component:sel.faces[f]=1
  lod.faces.append(f)
 if component:
  lod.selections[f'Component{len(lod.selections)+1:04d}']=sel
def surface(lod,rows,tex,tile=1.,road=False,up=UP):
 # Row across the running direction, then the next cross-section. Split non-planar quads consistently.
 a=np.asarray(rows)
 s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a.mean(1),axis=0),axis=-1))]
 widths=np.linalg.norm(a[:,1]-a[:,0],axis=1)
 uv=np.column_stack([np.column_stack([s*0,widths]).ravel(),np.repeat(s,2)])/tile
 faces=[f for i in range(0,len(a)*2-2,2)for f in ((i,i+1,i+2),(i+1,i+3,i+2))]
 block(lod,a.reshape(-1,3),faces,tex,uv,road=road,orient=up)
BOX=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def prism(lod,top,d,tex='',physical=False,bottom=None):
 q=np.array(top)
 low=q-d*UP if bottom is None else np.array(bottom)
 if physical:
  for ia,ib,ic in ((0,1,2),(1,3,2)):
   tri=[ia,ib,ic];v=np.vstack([q[tri],low[tri]])
   block(lod,v,[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],'',component=True)
 else:
  width=np.linalg.norm(q[0]-q[1]);length=np.linalg.norm(q[0]-q[2])
  uv=[(0.,0.),(width/2,0.),(0.,length/2),(width/2,length/2)]
  u0=np.array(uv);v0=u0+np.array([.15,max(.07,d*.5)])
  block(lod,np.vstack([q,low]),BOX,tex,np.vstack([u0,v0]))
def beam(lod,a,b,across,width,height,tex,physical=False):
 side=across*(width/2);d=b-a
 up=np.cross(across,d);up*=height*.5/max(np.linalg.norm(up),1e-9)
 q=np.array([a-side,a+side,b-side,b+side])
 block(lod,np.vstack([q+up,q-up]),BOX,tex,[(0,0),(.17,0),(0,1),(.17,1),(.11,.12),(.28,.12),(.11,1.12),(.28,1.12)],component=physical)
def blank(res):
 l=py.LOD();l.resolution=res;l.properties['autocenter']='0'
 return l
def body(lod,edges,floor,phys):
 for i in range(len(edges)-1):
  a,b=edges[i:i+2]
  low=np.array(floor[i:i+2]).reshape(-1,3)
  prism(lod,np.vstack([a,b]),.6,'' if phys else CON,phys,low)

MAT=r'dz\structures\roads\parts\data'
ASF=MAT+r'\asf2_dashedline_ca.paa'
RURAL=MAT+r'\asf3_clear_ca.paa'
DIRT=MAT+r'\grav_dirt_ca.paa'
ASPH=r'dz\surfaces\data\roadway\asphalt_ext.paa'
RIP=r'dz\surfaces\data\roadway\dirt_ext.paa'
WHITE=r'dz\structures\data\metal\metal_white_lightrust_co.paa'
RED=r'dz\structures\data\metal\metal_red_dirty_co.paa'
for tex in [ASF,RURAL,DIRT,ASPH,RIP,RED,WHITE]:assert (V/tex).exists(),tex
def group(cat,straight=True):
 model=py.P3D()
 hi,geo,mem,walk=[blank(v)for v in [0.,1.e13,1.e15,3.e15]]
 model.lods=[hi,geo,mem,walk]
 for l in [hi,geo]:
  l.properties['map']=['main road','road','track'][cat]
  l.properties['class']='road'
 return model,hi,geo,mem,walk
def tags(lod,e,names=("lb","pb","le","pe")):
 # road anchors in the same orientation as the stock asf2_25 memory points
 for nm,pos in zip(names,e):
  pt=py.Point();pt.coords=tuple(pos);lod.points.append(pt)
  sel=py.Selection(lod.points,lod.faces);sel.points[pt]=1.;lod.selections[nm]=sel
def ribbon(lod,b,texture,s,width=1,dy=0):
 # Tessellate transversely wherever the bank changes. Preserve original UVs at each new vertex.
 cols=b.shape[1];span=cols-1;count=len(b)
 uv=np.column_stack([np.tile(np.linspace(1.,0.,cols),count),np.repeat(-s*3/25,cols)])
 faces=[f for j in range((count-1)*cols)if j%cols<span for f in ((j,j+1,j+cols),(j+1,j+1+cols,j+cols))]
 block(lod,b.reshape(-1,3)+UP*dy,faces,texture,uv,orient=UP)
def fine():
 ls=load()
 for v in ls.values():v['xfall']=np.clip(v['xfall'],-.02955,.02955)
 return ls
def pt3(v):return np.array([v[0],0.,v[1]])

def signs(hi,geo,c,v,org):
 # Crossbucks and a short stop bar on the two approaches.
 for sig in (-1,1):
  a=int(np.searchsorted(v['s'],c['s']-sig*9.5))
  di=v['width'][a];T=pt3(v['t'][a]);N0=pt3(v['n'][a])
  centre=x3(v['p'][a],v['y'][a])-org
  base=centre-sig*(di+1.68)*(N0+v['xfall'][a]*UP)
  beam(hi,base-UP*1.45,base+UP*2.7,T,.12,.12,IRON)
  beam(geo,base-UP*.65,base+UP*2.7,T,.12,.12,'',True)
  top=base+UP*2.21
  for side in (-1.,1.):
   ray=N0*.68+UP*.43*side;b=top+.03*side*T
   for left,right,paint in [(-1.,-.66,RED),(-.66,.66,WHITE),(.66,1.,RED)]:
    beam(hi,b+ray*left,b+ray*right,T,.072,.16,paint)
  idx=a if sig>0 else a-1
  cent=x3(v['p'][idx:idx+2],v['y'][idx:idx+2])-org
  pair=x3(v['n'][idx:idx+2],v['xfall'][idx:idx+2])
  e=np.stack([cent-pair*sig*.2,cent-pair*sig*(di-.26)],axis=1)
  surface(hi,np.stack([e[0],e[0]*.85+e[1]*.15])+.012*UP,WHITE,1.3)

def poles(hi,v,start,end,vec,centre,bd):
 cat=v['cat']
 # Small delineator posts on the outside of tighter bends and the approaches to bridge decks.
 for j in range(start,end):
  if j%19 or cat==2 or v['steel'][j] or j<10 or j>len(v['s'])-12:continue
  if any(abs(q['s']-v['s'][j])<25 for q in v['crossings']):continue
  turn=(v['t'][j+8]-v['t'][j-8])@v['n'][j]
  if abs(turn)<.145 and not any(min(abs(j-b[0]),abs(j-b[1]))<24 for b in v['bridges']):continue
  ix=j-start;d0=1 if turn<0 else -1
  pole=centre[ix]+d0*vec[ix]*(bd[ix]+.25)
  beam(hi,pole-UP*.95,pole+UP*.78,vec[ix],.12,.105,WHITE)
  beam(hi,pole+UP*.51,pole+UP*.69,vec[ix],.127,.11,IRON)

def native(root):
 project=root/'project';types=project/'tramos';out=root/'native'
 assert project.resolve()==project and root.parent==D and project.is_dir()
 (out/'output').mkdir(parents=True,exist_ok=True)
 resources=out/'resources/tramos';resources.mkdir(parents=True,exist_ok=True)
 cmd=cc.directory_command(project,out,next(types.glob('*.p3d')));cmd[6]='-textures='+str(resources);cmd[-1]='*.p3d'
 assert sha(cc.BINARIZE)=='0888330b9884c1875515b0f8c753735e3e97e2d61721d972de24f6da2d9dc2f7'
 links=[]
 try:
  for k in ('bin','Core','DZ'):
   t=(V/k).resolve(strict=True);j=project/k
   assert not j.exists() and not j.is_junction()
   _winapi.CreateJunction(str(t),str(j));links.append((j,t));assert j.samefile(t)
  with (root/'native.log').open('xb')as f:
   proc=sp.run(cc.raw_command(cmd),cwd=project,executable=cmd[0],stdin=sp.DEVNULL,stdout=f,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW,timeout=600)
   assert proc.returncode==0
 finally:
  for j,t in links:
   assert j.parent==project==project.resolve() and j.is_junction() and j.samefile(t) and j.name in ('bin','Core','DZ')
   os.rmdir(j)
 assert sorted(p.name for p in (out/'output').glob('*.p3d'))==sorted(p.name for p in types.glob('*.p3d'))
 print('Binarize',sha(cc.BINARIZE),flush=True)
