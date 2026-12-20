from naturales import *
from soportes import setbounds
from pasoz import retoque
def protegido(k):return any(M[n][k]for n in ('humedal','reserva','navegable','nucleo','firme','tren','apoyos'))
tig=sorted(i for i in nref if Path(model(i)).name.startswith('cs_38p0') and min(np.linalg.norm(pose(i)[3,::2]-foto[n]) for n in ('T105','T106'))<43)
def rasante():
 G[:]=grid;patches.clear();prep()
 # Apoyar la cara exterior del terraplén en una vega con pendiente progresiva.
 # Mantener el terreno bajo la lámina del arroyo, incluso en las diagonales.
 w=np.vstack([only('vista',i)for i in tig]);polyw=poly(w)
 q=sh.get_coordinates(sh.segmentize(polyw,.3));d0=cKDTree(q)
 groups=['T105','T106']
 xx,zz=np.meshgrid(np.arange(11370,11502,6),np.arange(6738,6894,6));q=np.stack((xx,zz),axis=2).reshape(-1,2)
 sel=sh.contains_xy(polyw,*q.T)
 d=d0.query(q)[0];d[sel]=0.
 plants=near(np.array([11433,6800]),117,todo)
 plants=plants['matrix'][[names[i].startswith('dz/plants') for i in plants['model']],9::2]
 dist=cKDTree(plants).query(q)[0]
 base=G.copy()
 for (x,z),b,j in zip(q,d,dist):
  k=where(x,z)
  if protegido(k)or b>23.8:continue
  orig=float(G[k])
  cap=1.242+.535*fade(b/8.4)+.065*np.sin(x*.29-z*.38)+.031*np.sin(x*.72+z*.37)
  goal=orig+max(0,min(cap-orig,.48+.34*fade((j-6)/7)))*fade((23.8-b)/10)
  if goal-orig>.028:change(x,z,goal,'Tigoda_vado')
 # Bajo el creciente y las bocas vecinas, imponer la condición con el triángulo exacto.
 w=localT('vista',11435,6806,81)
 uv=np.array([(i/8,j/8,1-(i+j)/8) for i in range(9)for j in range(9-i)])
 pts=np.einsum('ij,tjk->tik',uv,w).reshape(-1,3)
 org=suelo(base,pts[:,0],pts[:,2])
 limit=np.maximum(org,pts[:,1]-.14)
 for j in range(6):
  err=suelo1(pts[:,::2])-limit;hot=err>1.e-5
  if not hot.any():break
  cols=np.floor(pts[hot,0]/6).astype(int);rows=np.floor(2047.-pts[hot,2]/6).astype(int)
  dif=err[hot]
  delta={}
  for a,b,c in zip(rows,cols,dif):
   for r in (a,a+1):
    for k in (b,b+1):
     if G[r,k]>base[r,k]:delta[r,k]=max(delta.get((r,k),0),c)
  for (r,k),val in delta.items():
   change(k*6,(2047-r)*6,max(base[r,k],G[r,k]-val-.018),'Tigoda_vado')
 assert (suelo1(pts[:,::2])-limit).max()<.0001
 for x,z in list(patches):
  if grid[where(x,z)]==G[where(x,z)]:del patches[x,z]
 print('Terreno',Counter(v[2]for v in patches.values()))
@lru_cache(120)
def original(i):
 return materialize(odol(i),pose(i),model(i))
def trim(h,p,bank,w,i,amp=.47,den=2.58,where0=None):
 if not len(bank):return 0
 rng=np.random.default_rng(i);g=bank
 if where0 is not None:g=g[where0(g[:,:,::2].mean(1))]
 if not len(g):return 0
 # Variación continua en coordenadas mundiales para no dibujar la costura entre piezas.
 u=g[:,1,::2]-g[:,0,::2];v=g[:,2,::2]-g[:,0,::2]
 s=np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])/2
 ix=np.repeat(np.arange(len(s)),np.floor(s*den*3.7+rng.random(len(s))).astype(int))
 if not len(ix):return 0
 pt=np.einsum('ij,ijk->ik',rng.dirichlet(np.ones(3),len(ix)),g[ix])
 x,y,z=pt.T;f=suelo1(pt[:,::2]);b=lamina(w,pt[:,::2])
 y[:]=np.maximum(f,y)
 sel=(f<y+.001)&(f<=np.max(g[ix,:,1],1)+.16)
 sel&=(y>b+.027)&(y<4.2)
 vign=np.sin(x*.89-z*.79)+np.sin(z*1.39+x*.34)+.69*np.cos(z*1.77+x*1.3)+.53*np.cos(z*3.66-x*2.7)
 sel&=rng.random(len(x))<(.052+.55*fade((vign+.97)/2.21))
 others=pt[sel].copy()
 if not len(others):return 0
 rng.shuffle(others);count=len(h.points)
 matas(h,p,others,i,amp,limit=21400 if i!=zt else 25900)
 # UV1 cuando el cuerpo utiliza dos canales.
 if any(v.uv_sets for f in h.faces[:18]for v in f.vertices):
  for f in h.faces:
   if f.texture in (rush,meadow):
    for k in f.vertices:k.uv_sets[1]=k.uv
 return (len(h.points)-count)//12
def reshape(i,section):
 g=section.copy();a=g.reshape(-1,3);x,y,z=a.T
 # El umbral exterior se deshace contra el suelo. Mismo desplazamiento en la junta.
 if i==16830419:
  weight=fade((z-3026.8)/2.1)*fade((3044.68-z)/3.48)
  lw=1.94+.00048*(z-3030)
 else:
  weight=fade((x-12189.95)/4.3)*fade((12219-x)/6.7)*fade((z-8154.21)/2.32)
  lw=2.3987+.00105*np.maximum(z-8161.,0.)
 b=suelo1(a[:,::2])
 excess=np.maximum(y-b-.068,0)
 feather=.028*np.cos(x*1.37+z*.69)+.025*np.sin(z*1.45-x*.71)
 amt=np.minimum(np.maximum(y-lw+.02,0.)*.63,excess*.63)
 y[:]=y-weight*fade((y-lw+.105)/.107)*np.maximum(0,amt+feather)
 return g
def medialuna(root,i):
 a=original(i)
 assert not centro(i).any()and np.allclose(pose(i)[:3],np.eye(3))
 assert len(todo[todo['model']==names.index(model(i))])==1
 m=blank();h,geo,mem,road=m.lods;h.resolution=0.
 s=reshape(i,a['grava']);p=pose(i)[3]
 assert np.abs(a['gravaV'].mean((0,1))-a['grava'].mean((0,1))).max()<.0001
 tria(h,s,p,bed,scale=3.63)
 tria(h,a['vista'],p,st31.WATER_TEX,st31.WATER_MAT,8.)
 for j,top in enumerate(s):st31.add_prism(geo,top-p,j+1,depth=.3515625)
 tria(road,s,p,st31.BED_ROAD);tria(road,a['agua'],p,st31.WATER_ROAD)
 cnt=trim(h,p,s,a['vista'],i,amp=.454,den=4.2)
 couple(m)
 return save_model(root,i,m,cauce='OR113' if i==16830419 else '25b',matas=cnt,rebaja_max=float(np.max(a['grava'][:,:,1]-s[:,:,1])))
def suyd(m,p):
 # El cajón del puente es independiente. Comprimir solo el ribazo de grava y los cantos
 # con la misma transformación afín de sus LOD físicos y visuales.
 for h in m.lods:
  if 9e14<h.resolution<1.1e15:continue
  a=points(h)+p
  if 9e12<h.resolution<1.1e13:
   ind={v:k for k,v in enumerate(h.points)}
   k=[]
   for sel in h.selections.values():
    ix=[ind[v]for v in sel.points]
    if not ix:continue
    if np.max(a[ix,1])<3.54 and np.max(a[ix,1])<3.46:k+=ix
   j=np.unique(k)
  else:
   k=[v.point_index for f in h.faces if ('gravel'in f.texture or 'stone_tex' in f.texture) and all(a[b.point_index,1]<3.57 for b in f.vertices) for v in f.vertices]
   j=np.unique(k)
  assert len(j)>450,(h.resolution,len(j))
  b=a[j,1];a[j,1]=b*.775+3.001*.225-.025
  for v in j:h.points[v].coords=tuple(a[v]-p)
  print('Suyda',h.resolution,len(j))
def cultivo(root,i):
 assert np.allclose(pose(i)[:3],np.eye(3))
 m=ml(i);p=origen(i);h=m.lods[0]
 if i==zt:retoque(m,i)
 if i==19400239:suyd(m,p)
 fg=[f for f in h.faces if 'gravel'in f.texture and max(h.points[k.point_index].coords[1]+p[1] for k in f.vertices)<4.]
 if not fg:return
 g=totria(h,fg)+p
 a=original(i)
 w=localT('vista',*pose(i)[3,::2],48) if i==19400239 or i in tig else a['vista']
 if i==zt:
  w=totria(h,[f for f in h.faces if 'flowmap'in f.texture or 'normalmap1'in f.texture])+p
  g=g[g[:,0,2]>1157.4]
 regions={16819810:['LEMO','LEMO2','HORMIGON'],16819886:['SABA','SABAN'],16819887:['SABAE'],16819910:['SABAE'],16832289:['HORMIGON'],zt:['ZCURVA','ZGIRO','ZLADO']}
 cond=lambda q:np.minimum.reduce([np.linalg.norm(q-foto[n],axis=1)for n in regions[i]])<24
 cnt=trim(h,p,g,w,i,amp=.555 if i in tig else .486,den=2.64 if i in tig else 2.98,where0=cond if i in regions else None)
 if not cnt and i not in (zt,19400239):return
 if np.any(centro(i))or i==16832289:setbounds(h,centro(i))
 info={'cauce':'Zhelcha' if i==zt else 'Suyda'}if i in(zt,19400239)else{}
 return save_model(root,i,m,matas=cnt,**info)
def do(root):
 rasante();preparo(root);out={}
 for i in [*range(16828843,16828851),16830419]:
  out[i]=medialuna(root,i)
 for i in [19400239,zt,19399095,19399096,19399098,16819810,16832289,16819910,16819886,16819887,*tig]:
  v=cultivo(root,i)
  if v:out[i]=v
 print(len(out),sum(v['matas']for v in out.values()))
 finish(root,out)
if __name__=='__main__':do(D/sys.argv[1])
