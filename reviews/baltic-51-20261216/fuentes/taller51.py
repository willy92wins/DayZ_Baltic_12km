from mezcla51 import *
from trias import *
from artesano import blank,couple,vertices,tria,pooltex,poolmat
from plantar51 import brotes
from curso25 import rm,rw,flow,fluid
from secciones import native
from via import calc
import gc
def emit(m):
 b=io.BytesIO();m.write(b);return b.getvalue()
def unit(z):
 n=np.linalg.norm(z);assert n>1.e-8
 return z/n
def bajar(m,p):
 counts=[]
 for j,l in enumerate(m.lods):
  if j==2:continue
  selected=[f for f in l.faces if j==1 or 'gravel'in f.texture.lower()]
  ix=np.unique([v.point_index for f in selected for v in f.vertices]);orig=points(l);v=orig.copy();q=v[ix]+p
  v[ix,1]-=bajar_tigoda(q[:,0],q[:,2])
  v=v.astype('f4').astype(float)
  changed=(v[:,1]!=orig[:,1])
  assert not any(changed[v.point_index]for f in l.faces if j!=1 and 'gravel' not in f.texture.lower()for v in f.vertices)
  if j==1:
   assert len(v)==6*len(l.selections)
   top=v.reshape(-1,6,3)
   assert np.max(abs((top[:,:3,1]-top[:,3:,1])-.48))<1e-5
  else:assert j in (0,3)
  for a in np.flatnonzero(changed):l.points[a].coords=tuple(v[a])
  normals={t.normal_index for f in selected if any(changed[z.point_index] for z in f.vertices) for t in f.vertices}
  collect=collections.defaultdict(list)
  for f in selected:
   k=[b.point_index for b in f.vertices];u,w,t=v[k]
   side=unit(np.cross(w-u,t-u));use={b.normal_index for b in f.vertices}&normals
   for a in use:collect[a].append(side*np.sign(side@l.facenormals[a]))
  for a,n in collect.items():
   norm=unit(np.sum(n,axis=0));assert norm@l.facenormals[a]>.79
   l.facenormals[a]=tuple(norm)
  counts.append(int(sum(changed)))
 assert counts[0]==counts[-1]>0 and counts[1]>0
 return counts
def recortar(m):
 l=m.lods[0]
 f=[f for f in l.faces if f.texture.lower()==flow]
 assert len(f)==3528 and not len(l.selections)
 ix={v.point_index for face in f for v in face.vertices}
 l.faces[:]=[f for f in l.faces if f.texture.lower()!=flow]
 assert not any(v.point_index in ix for f in l.faces for v in f.vertices)
 return len(f)
def aluvion(i,h,ts,p):
 if not len(ts):return 0
 rng=np.random.default_rng(i+1612)
 q=np.einsum('ij,ijk->ik',rng.dirichlet(np.ones(3),len(ts)),ts)
 # No se añade vegetación al hormigón, al vano de tren, la isla ni al rápido.
 if i in (19400239,16823665,16830688,16820633,16819810,16819910):return 0
 x,y,z=q.T
 xs,zs,width=meseta(familias[i])
 n=round(width/.144)
 d=scene(xs,zs,width,n,nueva,list(extra(xs,zs,width)))
 X,Y=medio.eval2(d,d['h'],x,z),medio.eval2(d,d['w'],x,z)
 wet=d['w']>d['h']+.008
 dry=medio.eval2(d,edt(~wet)*d['step'],x,z)
 chance=.44+.26*np.sin(1.63*x+.57*z)+.27*np.cos(.93*z-.52*x)
 keep=(y>alturas(x,z)-.003)&(abs(y-X)<.05)&(dry>.21)&(y>Y+.029)&(chance>.47)
 ix=np.flatnonzero(keep)
 rng.shuffle(ix)
 chosen=[]
 for j in ix:
  if len(chosen)>min(68,round(len(ts)*.024)):break
  if len(chosen) and np.min(lens(np.asarray(chosen)[:,::2]-q[j,::2]))<.24:continue
  chosen.append(q[j])
 return int(brotes(h,p,chosen,i))
def remap(i,l,p):
 k=familias[i]
 faces=[f for f in l.faces if visual(f.texture.lower())]
 if i==19400239:faces=[f for f in faces if all(l.points[v.point_index].coords[1]+p[1]<3.57 for v in f.vertices)]
 if i==16817669:faces=[f for f in faces if 'streambed_leaf_short_straight'not in f.material.lower()]
 if not faces:return 0
 use=np.unique([v.point_index for f in faces for v in f.vertices])
 pts=points(l)[use][:,::2]+p[::2]
 x,z,width=meseta(k)
 ua=pts/[4.8,-4.8]-np.round(np.asarray([x,z])/[4.8,-4.8]);ub=uv1(k,pts)
 assert np.max(np.abs(ua))<24
 m=dict(zip(use,zip(ua.tolist(),ub.tolist())))
 for f in faces:
  f.material=capa.replace('/','\\')
  for v in f.vertices:
   u0,u1=m[v.point_index];v.uv=tuple(u0);v.uv_sets[1]=tuple(u1)
 return len(faces)
def build(i,root):
 p=pos(i);file=model(i);assert code(data(file))==catalog[i]['sha']
 spec=dict(id=i,modelo=file,antes=catalog[i]['sha'],sector=familias[i])
 fresh=i in adopta or i in c25
 if fresh:
  if i in adopta:assert not len(prim(i)[0])and not len(prim(i)[2])
  m=blank(i in adopta)
  h,g,me,rd=m.lods
  h.properties.update(odol(i).lods[0].named_properties)
  bedt,w,_,u=nueva(i)
  if i in c25:
   tria(h,w,p,flow,fluid,8.)
  else:
   tria(h,w,p,pooltex,poolmat,16.)
  tria(rd,u,p,rw)
 else:
  base=src51(i).read_bytes();spec['fuenteJ']=code(base)
  m=py.P3D(io.BytesIO(base))
  assert len(m.lods) in (4,6)
  h=m.lods[0];g,me,rd=m.lods[-3:]
  assert len(g.faces)==catalog[i]['faces'][-3] and len(rd.faces)==catalog[i]['faces'][-1],i
  if i==16831530:spec['rebajados']=bajar(m,p)
  if i==16824012:spec['lamina_redundante']=recortar(m)
  bedt=overlay(i)
 if len(bedt):
  tria(h,bedt,p,stone,'',4.8);tria(rd,bedt,p,rm)
  soil=alturas(bedt[:,:,0],bedt[:,:,2])
  dep=np.maximum(.36,np.max(bedt[:,:,1]-soil,axis=1)+.114)
  assert dep.max()<2.4,(i,dep.max())
  indices=[int(k[9:])for k in g.selections if k.lower().startswith('component')]
  offset=max(indices,default=0)+1
  assert offset+len(bedt)<4094,(i,len(bedt),offset)
  for j,top in enumerate(bedt):add_prism(g,top-p,j+offset,depth=dep[j])
  spec['nuevos']=len(bedt);spec['hierba']=aluvion(i,h,bedt,p)
  vertices(h,[points(g).min(0),points(g).max(0)])
  delta=setbounds(h,xyz(odol(i).model_info.bounding_center))
  if fresh:couple(m)
  spec['centro']=delta.tolist()
 spec['asignados']=remap(i,h,p)
 assert spec['asignados']>0,(i,spec)
 assert all(len(l.points)<32550 and len(l.facenormals)<32550 and len(l.faces)<65000 for l in m.lods),i
 target=root/'project/tramos'/Path(file).name
 put(target,emit(m));spec['mlod']=sha(target)
 return spec
def make(root,ls):
 aplicar()
 c=read(root/'mezcla.json')
 assert c['rvmat']==sha(root/'project'/capa) and c['mascara']==sha(root/'project'/pesos)
 for a in [oldmat,oldmat.replace('.rvmat','_mask.paa')]:put(root/'project'/a,data(a))
 parts=root/'reglas';parts.mkdir(exist_ok=True)
 for i in ls:
  rc=parts/(str(i)+'.json')
  if rc.is_file():continue
  print('hacer',i,familias[i],flush=True)
  res=build(i,root);save(rc,res)
  gc.collect()
 if len(sys.argv)==2 and all((parts/(str(i)+'.json')).exists()for i in familias):
  save(root/'fuentes.json',{str(i):read(parts/(str(i)+'.json')) for i in familias})
  if not (root/'native.log').exists():native(root)
if __name__=='__main__':make(D/sys.argv[1],list(map(int,sys.argv[2:]))or list(familias))
