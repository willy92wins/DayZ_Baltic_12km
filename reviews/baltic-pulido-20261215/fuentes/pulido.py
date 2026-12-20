from ribera import *
import _winapi
def patch_normals(ref):
 # Una misma normal para los lados de cada unión entre sectores.
 t=np.vstack(list(ref.values()))
 v,ix=np.unique(t.reshape(-1,3).round(5),axis=0,return_inverse=True)
 f=ix.reshape(-1,3);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 n=-normal(n*np.sign(n[:,1,None]))
 N=np.zeros_like(v)
 for k in range(3):np.add.at(N,f[:,k],n)
 return dict(zip(map(tuple,v),normal(N)))
def riverstones(h,i,p,bounds,ground):
 rng=np.random.default_rng(i)
 # No obstruir vados. Cantos bajos, dispuestos en grupos de depósito cerca de la cota del agua.
 x,z=p[::2];r=55
 w=localT('vista',x,z,r);b=localT('grava',x,z,r)
 v=ground.reshape(-1,3);q=v[::3].copy()
 q=q[(np.min(bounds[::2]-np.abs(q[:,::2]-p[::2]),axis=1)>.72)]
 level=lamina(w,q[:,::2]);hit=np.where((abs(q[:,1]-level)<.09)&(abs(q[:,1]-floor(q[:,::2]))<.27))[0]
 if i==zt:hit=hit[q[hit,2]>1162]
 centres=[]
 for u in rng.permutation(hit):
  a=q[u,::2]
  if all(np.linalg.norm(a-j[0])>6 for j in centres):centres.append((a,int(rng.integers(6,14)),rng.uniform(.09,.17)))
  if len(centres)>=(5 if i>=19000000 or i in [16819810,16819811,16819886,16819887,16819910,16819922,16817686] else 7):break
 if i==zt:
  centres.extend([(np.array([a,c]),n,m)for a,c,n,m in [(1430.08,1153.74,21,.29),(1429.81,1154.7,11,.185),(1431.29,1152.96,12,.176),(1429.26,1155.8,12,.183),(1425.27,1153.51,13,.157),(1428.89,1154.06,5,.118),(1429.4,1153.19,7,.14),(1428.37,1156.42,8,.112),(1432,1156.89,8,.098),(1428.85,1153.62,13,.229),(1427.79,1153.38,8,.135),(1426.13,1153.24,10,.237),(1425.86,1152.64,6,.16),(1428.13,1155.25,8,.144),(1431.22,1154.05,9,.163)]])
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
  if abs(orig-water)>.245 or np.ptp(heights)>.129:continue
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
  if (abs(mesh-p)>=bounds-.002).any():continue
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
def build(root,ids):
 root.mkdir(exist_ok=False)
 refined,offset=refine(ids)
 normals=patch_normals(refined)
 project=root/'project';types=project/'tramos';types.mkdir(parents=True)
 notes={}
 for i in ids:
  f=MLODS[i]
  m=py.P3D(io.BytesIO(f.read_bytes()));h=m.lods[0]
  p=pose(i)[3];bounds=points(h).max(0)
  assert len(h.selections)==0 and np.abs(bounds+points(h).min(0)).max()<1.e-5
  flow=cascada(h,p) if i==zt else 0
  stone_faces=[f for f in h.faces if f.texture==bed]
  assert len(stone_faces)==len(only('gravaV',i))
  keep=[f for f in h.faces if f.texture!=bed]
  # Retirar del LOD visual los vértices sin caras sin tocar los de agua ni el centrado.
  start=len(h.facenormals)
  h.faces[:]=keep
  a=refined[i]
  agregar(h,p,a)
  for j,q in enumerate(np.unique(a.reshape(-1,3),axis=0)):
   h.facenormals[start+j]=tuple(normals[tuple(q.round(5))])
  if i==zt:
   agregar(h,p,shoal())
   agregar(h,p,bank())
  total=riverstones(h,i,p,bounds,a)
  assert (np.abs(points(h))-bounds).max()<2e-6
  assert len(h.points)<32766
  with (types/f.name).open('xb') as fp:m.write(fp)
  notes[str(i)]=dict(original=sha(f),modelo=f.name,vertices=len(h.points),caras=len(h.faces),cantos=total,cota_grava=offset[i],cota_agua=flow,mlod=sha(types/f.name))
  print(i,len(h.faces),total,flush=True)
 save(root/'datos.json',notes)
 compile_models(root)
def compile_models(root):
 project=root/'project';types=project/'tramos';out=root/'native'
 (out/'output').mkdir(parents=True,exist_ok=True)
 resources=out/'resources/tramos';resources.mkdir(parents=True,exist_ok=True)
 cmd=cc.directory_command(project,out,next(types.glob('*.p3d')));cmd[6]='-textures='+str(resources);cmd[-1]='*.p3d'
 links=[]
 try:
  for k in ('bin','Core','DZ'):
   t=(V/'proyecto04'/k).resolve(strict=True);j=project/k
   _winapi.CreateJunction(str(t),str(j));links.append((j,t));assert j.samefile(t)
  with (root/'native.log').open('xb')as f:
   proc=sp.run(cc.raw_command(cmd),cwd=project,executable=cmd[0],stdin=sp.DEVNULL,stdout=f,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW,timeout=650)
   assert proc.returncode==0
 finally:
  for j,t in links:
   assert j.parent==project==project.resolve() and j.is_junction() and j.samefile(t) and j.name in ('bin','Core','DZ')
   os.rmdir(j)
 assert sorted(p.name for p in (out/'output').glob('*.p3d'))==sorted(p.name for p in types.glob('*.p3d'))
 print('hecho',sha(cc.BINARIZE))
if __name__=='__main__':build(P/sys.argv[1],[zt,*sorted(set(MLODS)-{zt})] if len(sys.argv)<3 else [int(i)for i in sys.argv[2:]])

