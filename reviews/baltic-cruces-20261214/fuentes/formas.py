# Funciones de forja.py, líneas 14 a 84. Materiales del proyecto de ferrocarril.
from insumos import py,P,np
import math
GRAVEL=r'dz\water\streambed\data\cp_stream_gravel_co.paa'
TIES=r'dz\structures\data\wood\wood_brown_co.paa'
RUST=r'dz\structures\data\metal\metal_darkred_rusty_co.paa'
IRON=r'dz\structures\data\metal\metal_grey_rusty_co.paa'
CAP=r'dz\structures\data\metal\metal_plate_bare_co.paa'
CON=r'dz\structures\roads\panels\data\concrete_panel_co.paa'
FE=r'dz\surfaces\data\roadway\metal_thick_ext.paa'
BED=r'dz\surfaces\data\roadway\gravel_small_ext.paa'
PLAT=r'dz\surfaces\data\roadway\concrete_ext.paa'
for a in (GRAVEL,TIES,RUST,IRON,CAP,CON,FE,BED,PLAT):assert (P/a).exists(),a
UP=np.array([0.,1.,0.])
VEC=np.array([1.,0.,1.])
def x3(v,y):
 return np.stack((v[...,0],y,v[...,1]),axis=-1)
def section(p,n,y,d,z):return x3(p+n*d,y+z)
def block(lod,points,faces,tex,uv=None,component=False,road=False,orient=None):
 # Each prism uses the inward winding of the native sample. Roadway stores the opposite normal.
 pts=np.asarray(points)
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
