from giros import *
import trias as st31
from trias import points,add_mesh,add_prism,setbounds
concrete=r'dz\structures_bliss\data\concrete\concrete_old_co.paa'
dark=r'dz\structures_bliss\data\concrete\concrete_dark_01_co.paa'
timber=r'dz\structures\data\wood\bridge_wood_planks_co.paa'
rust=r'dz\structures\data\metal\metal_grey_rusty_co.paa'
meadow=r'dz\plants_bliss\clutter\data\c_grass_ca.paa'
rush=r'dz\plants_bliss\clutter\data\c_grassdry_ca.paa'
pooltex=r'dz\data\data\normalmap1_dxt5.paa'
poolmat=r'dz\water\ponds\data\pond_moss_1.rvmat'
def blank(pond=False):
 m=py.P3D()
 for r in [1,1e13,1e15,3e15]:
  h=py.LOD();h.resolution=r;m.lods.append(h)
 m.lods[1].properties.update({'class':'pond' if pond else 'house','damage':'no','autocenter':'0'})
 return m
def couple(m):
 t=points(m.lods[0])
 for q in (t.min(0),t.max(0)):
  a=py.Point();a.coords=tuple(q);m.lods[2].points.append(a)
def vertices(h,arr):
 start=len(h.points)
 for a in arr:
  p=py.Point();p.coords=tuple(a);p.mass=1 if h.resolution>1.e12 else None;h.points.append(p)
 return start
def face3(h,base,indices,N,tex,uv,sel=None):
 i=len(h.facenormals);h.facenormals.append(tuple(N))
 f=py.Face(h.points,h.facenormals);f.texture=tex;f.material=''
 for j in indices:
  v=py.Vertex(h.points,h.facenormals);v.point_index=base+j;v.normal_index=i
  v.uv=tuple(uv[j]);f.vertices.append(v)
  if sel:sel.points[h.points[base+j]]=1
 h.faces.append(f)
 if sel:sel.faces[f]=1
def tria(h,t,p,tex,mat='',scale=3.0):
 if not len(t):return
 pts,ix=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
 uv=(pts[:,::2]-np.floor(p[::2]/scale)*scale)/scale
 uv[:,1]*=-1
 st31.add_mesh(h,pts-p,ix.reshape(-1,3),tex,mat,upward_normal=h.resolution>1e12,uv=uv)
def matas(h,origin,xyz0,seed,amp=.42,limit=24500):
 # Tres abanicos inclinados con bases bajo el suelo, tomados de las bandas de hierba del juego.
 rng=np.random.default_rng(seed)
 for x,y,z in xyz0:
  if len(h.points)>limit-12:break
  a=rng.uniform(0,6.28);r=amp*rng.uniform(.65,1.13)
  tex=rush if rng.random()<.30 else meadow
  for j in range(3):
   angle=a+j*1.047+rng.uniform(-.17,.17)
   right=np.array([np.cos(angle),0,np.sin(angle)])
   d=right*r*rng.uniform(.54,.91);lean=np.cross([0,1,0],right)*r*rng.uniform(-.26,.26)
   p=np.array([x,y-.095-.21*r,z])-origin+lean*.52
   u=np.array([0,r*rng.uniform(.83,1.25),0])+lean
   verts=[p-d,p+d,p+u-d*1.11,p+u+d*1.11]
   offset=vertices(h,verts)
   s=rng.uniform(.021,.34)
   uv=[(s,.39),(s+.62,.39),(s,.003),(s+.62,.003)]
   for ix in [(0,1,2),(1,3,2)]:
    face3(h,offset,ix,(0.,-1.,0.),tex,uv)
    face3(h,offset,ix[::-1],(0.,-1.,0.),tex,uv)
