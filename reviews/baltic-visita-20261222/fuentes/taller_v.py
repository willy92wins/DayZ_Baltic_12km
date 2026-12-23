"""Capa de detalle y mecanismos. Plano XY de autor en metros, Z vertical."""
from base_v import *
import py3d as py, odol_reader as od
from collections import defaultdict, Counter
from math import sin,cos,pi,tau
A=np.asarray
def unit(a):
 mag=np.linalg.norm(a);assert mag>1.e-10,a
 return a/mag
def rot(yaw):
 a=math.radians(yaw);c,s=cos(a),sin(a)
 return np.array([[c,0,-s],[0,1,0],[s,0,c]])
def engine(v):return A(v)[...,[0,2,1]]
def pathwin(x):return str(x).replace('/','\\')
def vec(x):return np.array([x.x,x.y,x.z])
MAT={
 'oak':('wood/wood_brown',1.45),'timber':('wood/wood_plank_old',1.9),
 'paint':('wood/wood_planks_green',1.75),'plank':('wood/wood_planks_browndesat',2.4),
 'old':('wood/wood_planks_brown_old',2.6),'redwood':('wood/wood_planks_reddesat',2.35),
 'yellow':('wood/wood_planks_yellow1',2.4),'iron':('metal/metal_grey_rusty',1.48),
 'steel':('metal/metal05',1.42),'enamel':('metal/metal_white_lightrust',1.7),
 'rust':('metal/basecooler_rust',1.33),'green':('metal/metal_green_paint',2.1),
 'black':('metal/metal_white_heavyrust',.79),'coal':('metal/metalclean1',1.15),'oxide':('metal/plain_rust',1.38),'aged':('metal/metal_grey_rusty',.86),'red':('metal/metal_red_dirty',1.4),
 'stone':('concrete/concrete_bare_rough',1.82),'brick':('bricks/brick_wall_dirty',2.72),
 'cream':('plaster/plasterwhite_old',3.3),'glass':('windows/glass',1.6),
 'leaf':('doors/door_white_dirty',1.),'office':('doors/main_office_door',1.),
 'roll':('metal/metal_rollup',1.55)
}
WOOD={'oak','timber','paint','plank','old','redwood','yellow','leaf','office'}
GEOM,MEM,ROAD,VIEW,FIRE=1e13,1e15,3e15,6e15,7e15
def kind(l):
 for r in (GEOM,MEM,ROAD,VIEW,FIRE):
  if abs(l.resolution/r-1)<1e-5:return r
 return l.resolution
def material(src,key):
 if isinstance(key,tuple):return key
 n,scale=MAT[key]
 base='dz/structures/data/'+n
 if key=='glass':
  g='dz/structures/furniture/decoration/wallboards/wall_board/data/glass'
  assert all((DZ/(g+s)).is_file()for s in ('_ca.paa','.rvmat'))
  return pathwin(g+'_ca.paa'),pathwin(g+'.rvmat'),scale
 tex=base+'_co.paa';assert (DZ/tex).is_file(),tex
 if (DZ/(base+'.rvmat')).exists():return pathwin(tex),pathwin(base+'.rvmat'),scale
 p=src/'visita'/(key+'.rvmat')
 if not p.exists():
  metal=(n.split('/')[0]=='metal')
  spec,power=('.24',35)if metal else('.085',18)
  ref=AUT/'TO01/Fuente/blt_once_to01/data/wood.rvmat'
  b=ref.read_text('ascii').replace('0.35,0.35,0.35',','.join([spec]*3)).replace('specularPower=24','specularPower='+str(power))
  tint={'coal':'.30,.29,.28','black':'.44,.432,.414','aged':'.74,.73,.695','rust':'.91,.902,.86'}.get(key)
  if tint:
   b=b.replace('diffuse[]={1,1,1,1}',f'diffuse[]={{{tint},1}}').replace('ambient[]={1,1,1,1}',f'ambient[]={{{tint},1}}')
  normal=base+'_nohq.paa';sm=base+'_smdi.paa'
  nn=pathwin(normal)if(DZ/normal).exists()else '#(argb,8,8,3)color(0.5,0.5,1,1,NOHQ)'
  b=b.replace(pathwin('dz/structures/data/wood/wood_planks_green_nohq.paa'),nn)
  if (DZ/sm).exists():b=b.replace('#(argb,8,8,3)color(1,0.08,0.45,1,SMDI)',pathwin(sm))
  output(p,b)
 return pathwin(tex),pathwin(p.relative_to(src.parent)),scale
CUBE=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
def point(l,p):
 v=py.Point();v.coords=tuple(map(float,p));l.points.append(v);return len(l.points)-1
def face(l,ids,normal,tex,mat,uv):
 f=py.Face(l.points,l.facenormals);f.flags=0;f.texture=tex;f.material=mat
 normal=np.broadcast_to(normal,(len(ids),3))
 for i,nn,st in zip(ids,normal,uv,strict=True):
  v=py.Vertex(l.points,l.facenormals);v.point_index=int(i);v.normal_index=len(l.facenormals);v.uv=tuple(map(float,st));l.facenormals.append(tuple(map(float,nn)));f.vertices.append(v)
 l.faces.append(f)
def add_sel(l,name,f0,p0):
 s=l.selections.get(name)
 if s is None:l.set_selection(name,range(f0,len(l.faces)),range(p0,len(l.points)))
 else:
  s.points.update({q:1 for q in l.points[p0:]});s.faces.update({q:1 for q in l.faces[f0:]})
def bounds(v):
 return np.stack((v.min(0),v.max(0)))
def select_lod(model,r):return next(l for l in model.lods if kind(l)==r)
def named_model(name):
 global lib
 if name in lib:return lib[name]
 raise KeyError(name)
lib=read(RES/'mobiliario.json')
@functools.lru_cache(None)
def phys_info(path):
 data=(DZ/path).read_bytes()
 m=od.ODOL.from_bytes(data,strict=True)
 c=vec(m.model_info.bounding_center)
 v=np.array([vec(x) for x in m.lods[0].vertices])+c
 dims=bounds(v)
 return dict(path=path,sha=code(data),centro=c,cajas={'V':dims,**{a:bounds(np.array([vec(x)for x in l.vertices])+c) for a,r in [('G',GEOM),('F',FIRE)]for l in m.lods if kind(l)==r and l.faces}})
@functools.lru_cache(None)
def niveles_hijo(path):
 m=od.ODOL.from_bytes((DZ/path).read_bytes(),strict=True)
 return {kind(s)for s in m.lods if s.faces}
def wallmat(k):
 return 'wood' if k in WOOD else {'brick':'bricks','stone':'concrete','cream':'concrete','glass':'glass_house'}.get(k,'metalplate')
def normalizar(t):
 # Los paños antiguos tenían el atlas de ventanas completo, incluida la franja opaca del tabique.
 # Sustituir solo el vidrio y las chapas que se usaban como hierro liso. Cada material mantiene su escala UV.
 reglas={
  'dz/structures/data/windows/glass_ca.paa':'glass',
  'dz/structures_bliss/data/windows/glass_ca.paa':'glass',
  'dz/structures/data/metal/metal_servicehangar_black_co.paa':'black',
  'dz/structures/data/metal/metal_darkred_rusty_co.paa':'rust',
 }
 cnt=Counter()
 for l in t.vis:
  for f in l.faces:
   n=f.texture.lower().lstrip(chr(92)).replace(chr(92),'/')
   key=reglas.get(n)
   if n.startswith(pref(t.k)+'/') and n.endswith('/vidrio_ca.paa'):key='glass'
   if not key:continue
   if key not in t.mats:t.mats[key]=material(t.src,key)
   f.texture,f.material,_=t.mats[key]
   cnt[key]+=1
 t.datos.append(dict(materiales_corregidos=cnt))
class Taller:
 def __init__(self,k,src):
  self.k=k;self.src=src;self.path=src/(pref(k)+'.p3d')
  with self.path.open('rb') as f:self.m=py.P3D(f)
  self.proxies=[];self.doors=[];self.datos=[];self.extras=[];self.grupos=Counter();self.mats={}
  self.used={};self.seqs=Counter()
  self.counters={kind(l):max([int(v[9:])for v in l.selections if re.fullmatch('component[0-9]+',v,re.I)]+[0]) for l in self.m.lods}
  self.vis=[l for l in self.m.lods if kind(l)<10]
 def mesh(self,tag,key,pts,pol,solid=False,tier=4,visible=True,bone=None,smooth=None,walk=False,uv=None,shift=(0.,0.),twosided=False):
  # Geometría individual convexa para cada elemento físico. La cara superior puede ser Roadway.
  pts=A(pts,dtype=float);p=engine(pts)
  pol=[list(x)for x in pol]
  assert np.isfinite(pts).all() and len(pts)>2,(self.k,tag)
  if key not in self.mats:self.mats[key]=material(self.src,key)
  tex,rv,scale=self.mats[key]
  self.grupos[tag]+=1
  if solid or walk:self.extras.append(dict(n=tag,key=str(key),p=pts,f=pol,bone=bone,walk=walk,solid=solid))
  for l in self.m.lods:
   r=kind(l);vi=r<10
   if vi:
    if not visible or r>tier:continue
   elif r==ROAD:
    if not walk:continue
   elif r in (GEOM,VIEW,FIRE,10000.):
    if not solid or (r==10000. and not visible):continue
   else:continue
   p0=len(l.points);f0=len(l.faces)
   ids={};nkey=wallmat(key)
   mt=rv if vi else (pathwin('dz/data/data/penetration/'+nkey+'.rvmat') if r==FIRE else '')
   tx=tex if vi else (pathwin('dz/surfaces/data/roadway/concrete_int.paa')if r==ROAD else '')
   for j,ff in enumerate(pol):
    if r==ROAD and j!=1:continue
    for z in range(1,len(ff)-1):
     use=[0,z,z+1];sub=[ff[i]for i in use];q=p[sub]
     d=np.cross(q[1]-q[0],q[2]-q[0])
     if np.linalg.norm(d)<1e-10:raise ValueError((self.k,tag,sub,'degenerada'))
     n=unit(d);axis=int(np.argmax(abs(n)))
     if r==ROAD:assert n[1]<-.6,(n,tag)
     if vi and smooth is not None and j in smooth:n=-engine(A(smooth[j])[use])
     if vi and uv is not None and j in uv:st=A(uv[j])[use]
     else:
      axes=[(2,1),(0,2),(0,1)][axis];st=q[:,axes]/scale+[shift[0],shift[1]]
     for ii in sub:
      if ii not in ids:ids[ii]=point(l,p[ii])
     face(l,[ids[ii] for ii in sub],n,tx,mt,st)
     if twosided and vi:face(l,[ids[ii]for ii in sub[::-1]],-np.broadcast_to(n,(3,3))[::-1],tx,mt,st[::-1])
   if bone:add_sel(l,bone,f0,p0)
   if r in (GEOM,VIEW,FIRE):
    self.counters[r]+=1
    add_sel(l,'Component%04d'%self.counters[r],f0,p0)
 def box(self,n,key,center,size,yaw=0,**kw):
  w,d,h=A(size)*.5;assert min(w,d,h)>0
  p=np.array([(u,v,z)for z in (-h,h)for u,v in ((-w,-d),(w,-d),(w,d),(-w,d))])
  p=engine(engine(p)@rot(yaw))+A(center)
  self.mesh(n,key,p,CUBE,**kw)
 def span(self,n,key,a,b,w,h=None,**kw):
  x,y=A(a,float),A(b,float);v=unit(y-x);u=unit(np.cross(v,[0,0,1]if abs(v[2])<.9 else [0,1,0]))
  t=np.cross(v,u)*(h or w)/2;u=u*w/2
  p=np.array([q+s*u+k*t for q in (x,y)for s,k in ((-1,-1),(1,-1),(1,1),(-1,1))])
  self.mesh(n,key,p,CUBE,**kw)
 def rod(self,n,key,start,end,r,sides=12,r2=None,**kw):
  a,b=A(start,dtype=float),A(end,dtype=float);z=unit(b-a)
  x=unit(np.cross(z,[0,0,1]if abs(z[2])<.9 else [0,1,0]));y=np.cross(z,x)
  dirs=np.array([x*cos(i*tau/sides)+y*sin(i*tau/sides)for i in range(sides)])
  p=np.vstack([a+r*dirs,b+(r2 or r)*dirs]);f=[list(reversed(range(sides))),list(range(sides,2*sides))]
  sm={};uv={};h=np.linalg.norm(b-a);tilt=(r-(r2 or r))/h
  for i in range(sides):
   j=(i+1)%sides
   sm[len(f)]=[unit(dirs[u]+tilt*z)for u in (i,j,j,i)]
   u=i*r*tau/sides;v=(i+1)*r*tau/sides
   uv[len(f)]=[(u,0),(v,0),(v,h),(u,h)]
   f.append([i,j,j+sides,i+sides])
  self.mesh(n,key,p,f,smooth=sm,uv=uv,**kw)
 def prop(self,name,x,y,z,yaw=0,tier=2,physical=True,pitch=0):
  # Centro horizontal de la envolvente visible. z equivale al apoyo inferior, no al pivote.
  d=named_model(name)if '/'not in name else phys_info(name)
  assert d['path'].startswith('dz/') and not '..'in d['path']
  box=A(d['cajas']['V']);R=rot(yaw)
  if pitch:
   theta=math.radians(pitch);c=cos(theta);s=sin(theta)
   R=np.array([[1.,0,0],[0,c,s],[0,-s,c]])@R
  import itertools
  dims=bounds(A(list(itertools.product(*box.T)))@R)
  mid=dims.mean(0);mid[1]=dims[0,1]
  pos=np.array([x,z,y])-mid
  n=pathwin(d['path'][:-4]);self.seqs[n]+=1;idx=self.seqs[n]
  # Consultar el nivel real de cada objeto. El volumen de movimiento no implica que exista el de vista.
  disp=niveles_hijo(d['path']) if physical else set()
  seen=[]
  for l in self.m.lods:
   r=kind(l)
   if r<=tier or (r in (GEOM,VIEW,FIRE) and r in disp):
    l.add_proxy(n,idx,origin=pos,rotation=R.tolist(),scale=.1,space='engine')
    seen.append(float(r))
  self.proxies.append(dict(name=name,path=d['path'],pin=d['sha'],pos=pos,yaw=yaw,pitch=pitch,R=R,pie=[x,y,z],seq=idx,niveles=seen,cajas=d['cajas']))
  return z+dims[1,1]-dims[0,1]
 def memory(self,name,points):
  m=next((l for l in self.m.lods if kind(l)==MEM),None)
  if not m:
   m=py.LOD();m.resolution=MEM;self.m.lods.append(m)
  assert name not in m.selections
  m.set_selection(name,point_idx=[point(m,engine(x)) for x in points])
 def guardar(self):
  normalizar(self)
  l=select_lod(self.m,GEOM);l.properties.update({'class':'house','autocenter':'0'})
  l.properties.setdefault('map','house')
  if self.doors:l.properties.pop('damage',None)
  l.set_total_mass(len(l.points)*20)
  self.m.lods.sort(key=kind)
  with self.path.open('wb')as f:self.m.write(f)
  with self.path.open('rb')as f:self.m._verify_against(py.P3D(f))
  save(self.src.parents[2]/'edicion.json',dict(k=self.k,original=REG[self.k]['sha'],mlod=sha(self.path),proxies=self.proxies,puertas=self.doors,elementos=self.grupos,pruebas=self.datos,extra=self.extras))
