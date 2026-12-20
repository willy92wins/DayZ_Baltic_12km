from vertido import *
from piloto import BASE
from scipy.spatial import cKDTree
R=Path(os.environ['PULIDO'])
E=Path('E:/codex-tmp/baltic-pulido-1512')
material=world+'/streams/data/grava13.rvmat'
ref=R/'edicion/modelos.zip'
srcset=read(P/'enlaces02/Baltic-Ribera.json')
rvname=material.replace('/',chr(92))
def inputbytes(z,i,s):
 n=model(i)
 if i==19400239:
  f=Path(os.environ['PREV_M'])/('modelos/'+s)/Path(n).name
  if s=='odol':assert sha(f)==code(data(n))
  return f.read_bytes()
 return z.read(s+'/'+n)
def surface_distance():
 # Muestrear todas las intersecciones cercanas del agua. Las piezas compartidas
 # reciben la misma UV de humedad aunque se hayan binarizado por separado.
 v=db['vista']
 q=np.vstack([v[:,n]for n in range(3)])
 clouds=[q]
 for start in range(0,len(v),900):
  t=v[start:start+900]
  dist=np.linalg.norm(t[:,0,::2]-t[:,1,::2],axis=1)
  t=t[np.max(np.abs(t[:,:,::2]-[0,0]),axis=(1,2))>0]
  pairs=np.array([(a/5,b/5,1-a/5-b/5)for a in range(6)for b in range(6-a)])
  clouds.append((pairs@t).reshape(-1,3))
 x=np.vstack(clouds)
 return cKDTree(x[:,::2]),x[:,1]
def piedras(h,i,p,bounds,ground):
 rng=np.random.default_rng(i)
 # No obstruir vados. Cantos bajos, dispuestos en grupos de depósito cerca de la cota del agua.
 x,z=p[::2];r=55
 w=localT('vista',x,z,r);b=localT('grava',x,z,r)
 v=ground.reshape(-1,3);q=v[::3].copy()
 q=q[(np.min(bounds[0,::2]-q[:,::2],axis=1)>.34)&(np.min(q[:,::2]-bounds[1,::2],axis=1)>.34)]
 if not len(q):return 0
 level=lamina(w,q[:,::2]);dh=q[:,1]-floor(q[:,::2]);hit=np.where((level<q[:,1]+.028)&(dh>.022)&(dh<1.28))[0]
 centres=[]
 for u in rng.permutation(hit):
  a=q[u,::2]
  if all(np.linalg.norm(a-j[0])>2.65 for j in centres):centres.append((a,int(rng.integers(6,13)),rng.uniform(.114,.27)))
  if len(centres)>=(24 if i==19400239 else 4):break
 candidates=[]
 for xy,n,s in centres:
  for j in range(n):
   d=rng.normal(size=2)*[.43,.44] if j else np.zeros(2)
   a,c=xy+d
   size=s if j==0 else s*np.exp(rng.uniform(-1.32,-.13))
   if any(np.linalg.norm(np.array([a,c])-other[:2])<.77*(size+other[2]) for other in candidates):continue
   candidates.append(np.array([a,c,size]))
 if not candidates:return 0
 pts=np.array(candidates)
 q=pts[:,:2]
 sample=np.stack([q,q+[.08,0],q-[.08,0],q+[0,.08],q-[0,.08]],axis=1).reshape(-1,2)
 y=np.maximum.reduce([floor(sample),lamina(b,sample),lamina(ground,sample)])
 if i==zt:
  extra=np.vstack([bank(),shoal(),tri(obj(oid).lods[0],pose(oid))])
  y=np.maximum(y,lamina(extra,sample))
 y=y.reshape(-1,5);level=lamina(w,q)
 assets=obj(oid).lods[0]
 group=[[],[]];n=0
 for (a,c,s),heights,water in zip(pts,y,level):
  orig,ex,wx,nz,sz=heights
  if orig<water-.06 or np.ptp(heights)>.147 or orig>3.44 and i==19400239:continue
  # Una cúpula achatada de perfiles distintos. Su faldón se hunde en el terreno incluso en pendiente.
  hmax=min(rng.uniform(.31,.60)*s,.099)
  sides=9 if s>.142 else (7 if s>.08 else 6)
  angle=rng.random()*np.pi;cp,sp=np.cos(angle),np.sin(angle)
  hh=rng.uniform(.51,.91);shape=rng.uniform(.84,1.08,sides)
  points=[[.08*s,.0,hmax]]
  for rr,jj in [( .48,.82),(.85,.34),(1.,-.73)]:
   for j in range(sides):
    k=(j+rng.uniform(-.135,.135))*2*np.pi/sides
    radius=rr*s*shape[j]
    dx,dz=np.cos(k)*radius,np.sin(k)*radius*hh
    points.append([cp*dx-sp*dz,sp*dx+cp*dz,hmax*(jj+rng.uniform(-.097,.097))])
  points=np.array(points);dx,dz,dy=points.T
  y0=orig+dx*(ex-wx)/.16+dz*(nz-sz)/.16+dy
  mesh=np.stack([a+dx,y0,c+dz],axis=1)
  if (mesh>=bounds[0]-.002).any() or (mesh<=bounds[1]+.002).any():continue
  ids=[]
  for j in range(sides):
   g1,g2=1+j,1+((j+1)%sides)
   ids.append([0,g1,g2])
   for k in [0,sides]:
    u1,u2=k+g1,k+g2;ids.extend([[u1,u1+sides,u2],[u2,u1+sides,u2+sides]])
  group[int(rng.integers(2))].append(mesh[ids]);n+=1
 for m,g in enumerate(group):
  if not g:continue
  t=np.vstack(g)
  v,ix=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
  mat=assets.materials[6+m].material_name;tex=assets.textures[[4,1][m]]
  assert 'stone_tex' in tex and 'stone_tex' in mat
  uv=(v[:,::2]-p[::2])/.92
  st31.add_mesh(h,v-p,ix.reshape(-1,3),tex,mat,uv=uv)
 return n

def remap(z,i,types,distinfo):
 raw=inputbytes(z,i,'mlod')
 m=py.P3D(io.BytesIO(raw));h=m.lods[0]
 ctr=xyz(obj(i).model_info.bounding_center)
 offset=pose(i)[3]-ctr
 assert np.array_equal(pose(i)[:3],np.eye(3)),i
 v=points(h)+offset
 gravel=[f for f in h.faces if f.texture==bed and (i!=19400239 or max(v[c.point_index,1]for c in f.vertices)<4)]
 assert gravel,i
 use=np.unique([c.point_index for f in gravel for c in f.vertices])
 x,y,z0=v[use].T
 if i==16832289:
  # Ajustar la orilla del 53 al mismo atlas que ya lleva su pieza contigua.
  uv1=np.stack([(x-5627)/64,(5460-z0)/64],axis=1)
  assert uv1.min()>.002 and np.all(uv1.max(0)<np.array([26,57])/64)
  for face in h.faces:
   if face.texture!=st31.WATER_TEX:continue
   face.texture=r'dz\data\data\normalmap1_dxt5.paa'
   face.material=r'dz\water\ponds\data\pond_moss_1.rvmat'
   for c in face.vertices:
    c.uv=tuple((v[c.point_index,::2]-pose(16819810)[3,::2])/16)
    c.uv_sets.clear()
    h.facenormals[c.normal_index]=(0.,-1.,0.)
 else:
  tree,heights=distinfo
  sep,ix=tree.query(v[use,::2])
  water=heights[ix]
  if model(i).startswith('baltic_stream_pilot/'):
   t=materialize(obj(i),pose(i),model(i))['vista']
   t=np.vstack([np.linspace(*pair,21) for tri0 in t for pair in [(tri0[0],tri0[1]),(tri0[1],tri0[2]),(tri0[2],tri0[0])]])
   d,j=cKDTree(t[:,::2]).query(v[use,::2])
   water=np.where(d<sep,t[j,1],water);sep=np.minimum(d,sep)
  # La gravilla empieza en la cota mojada. Por encima, dar paso al suelo
  # mineral y a los tonos de la hierba con un frente de anchura variable.
  noise=np.cos(.71*x+.31*z0)+.61*np.cos(1.09*z0-.48*x)+.33*np.sin(1.54*x+1.23*z0)
  alpha=np.clip((y-water+.047)/.26,0.,1.)
  soil=fade((sep+.96*alpha-.23+.29*noise)/2.69)
  flat=fade((y-floor(v[use,::2])+.08)/.275)
  dry=fade((.03+y-water)/.145)
  soil=np.maximum(soil,(.59-.135*noise)*dry*(1-flat))
  if i==19400239:soil=np.maximum(soil,.79*dry)
  s=fade(soil)
  u=261+105*s+6.6*noise
  w=691+25*np.sin(.22*x-.17*z0)+10*np.sin(.86*z0+.38*x)
  uv1=np.stack([np.clip(u,238,371),w],axis=1)/1024
 map2=dict(zip(use,uv1))
 uv0=v[:,::2]/4.8-np.round(offset[::2]/4.8)
 uv0[:,1]*=-1
 for f in gravel:
  f.material=rvname
  for c in f.vertices:
   c.uv=tuple(uv0[c.point_index]);c.uv_sets[1]=tuple(map2[c.point_index])
 total=0
 if i==19400239 or (model(i).startswith('baltic_stream_pilot/') and np.linalg.norm(offset[::2]-[11437,6797])<63):
  ground=totria(h,gravel)+offset
  bound=np.stack([v.max(0),v.min(0)])
  total=piedras(h,i,offset,bound,ground)
 f=types/Path(model(i)).name
 assert len(h.points)<32500
 with f.open('xb') as fp:m.write(fp)
 return dict(mlod=sha(f),modelo=f.name,origen=code(raw),antes=code(data(model(i))),cantos=total,grava=len(gravel))
def generate_models(root,trial):
 types=root/'project/tramos';types.mkdir(parents=True,exist_ok=False)
 for n in [material,world+'/streams/data/grava13_mask.paa']:
  f=root/'project'/n;f.parent.mkdir(parents=True,exist_ok=True)
  raw=data(n);assert raw==(V/'proyecto04'/n).read_bytes()
  f.write_bytes(raw)
 changes=[16832289,19400239,16819810,16819811,19399095,19399096,19399097,19399098,16819886,16819887]
 if not trial:changes.extend(map(int,read(P/'canal01/datos.json')))
 else:changes.extend([16828138,19395334,19395335])
 q=surface_distance()
 rows={}
 with zipfile.ZipFile(ref)as z:
  for i in changes:
   rows[i]=remap(z,i,types,q)
   if len(rows)%100==0:print(len(rows),flush=True)
 save(root/'datos.json',rows)
 print('cantos',len(rows),sum(r['cantos']for r in rows.values()),flush=True)
 compile_models(root)
if __name__=='__main__':generate_models(E/sys.argv[1],len(sys.argv)>2)
