from sotos import *
def pasoT():
 rasante()
 # Bajo el vano, la carretera real es el Roadway elevado. Verificarlo antes de tocar el cauce.
 i=19399094
 slab=only('firme',i)
 assert len(slab)==48 and slab[:,:,1].min()>8.68 and set(db['firmeid'][close(db['firme'],11358,6720,12.1)])=={i}
 for x,y in [(11352,.66),(11358,.52),(11364,.69)]:
  k=where(x,6720)
  assert M['firme'][k]and all(not v[k] for s,v in M.items()if s!='firme')
  assert grid[k]==1.0 and G[k]==1.0
  G[k]=y;patches[x,6720]=(1.,float(G[k]),'Tigoda_bajo_tablero')
 assert G.min()==grid.min()
def puente(root):
 i=19399094;p=origen(i);assert not np.any(centro(i))
 m=py.P3D(io.BytesIO(arch(grupo()[i],True).read_bytes()))
 h,geo,road=m.lods
 # Los apoyos se prolongan verticalmente bajo la rasante, sin mover ejes, dintel o caras de conducción.
 memo={}
 for l in (h,geo):
  q=points(l)+p;xx,yy,zz=q.T
  for y in np.unique(yy[yy<8.4]):
   ids=np.flatnonzero(yy==y)
   assert np.ptp(xx[ids])<.76 and np.ptp(zz[ids])<.76
   sink=float(max(.0,y+.142-suelo1(q[ids][:,::2]).min()))
   assert sink<.5,(y,sink)
   if l is geo:assert abs(memo[float(y)]-sink)<1e-5
   else:memo[float(y)]=sink
   if sink>0:
    for j in ids:l.points[j].coords=tuple(q[j]-[0,sink,0]-p)
  q=points(l)+p;sel=q[:,1]<8.4
  cover=suelo1(q[sel,::2])-q[sel,1]
  assert cover.min()>.141
 for f in h.faces:
  a=[k.point_index for k in f.vertices]
  pts=points(h)[a]
  if pts[:,1].min()+p[1]>=8.4:continue
  # Proyección continua en todas las caras de los apoyos, sin la banda clara inferior.
  f.texture=dark
  for k in f.vertices:
   x,y,z=h.points[k.point_index].coords
   k.uv=(.211*(x+z)+.17,.179*(y+.17))
 return save_model(root,i,m,cauce='Tigoda_pies',prolongacion=[[a,b]for a,b in memo.items()])
def lecho(root):
 i=19399096;m=ml(i);p=origen(i)
 h,geo,mem,road=m.lods
 for l in (h,road):
  q=points(l)+p;x,y,z=q.T
  t=fade((x-11345.)/6.5)*fade((11371.-x)/6.7)
  axis=6720.01+.117*np.sin(.59*x)
  delta=t*(.308+.059*np.cos(x*.94+z*.48))*fade((2.02-np.abs(z-axis))/1.18)
  s={v.point_index for f in l.faces if 'gravel'in f.texture or 'stone_tex'in f.texture for v in f.vertices}
  for j in s:
   if delta[j]>1.e-6:l.points[j].coords=tuple(q[j]-p-[0,delta[j],0])
  ns=defaultdict(list);a=points(l)
  for f in l.faces:
   b=[k.point_index for k in f.vertices]
   if not s.intersection(b):continue
   n=normal(np.cross(a[b[1]]-a[b[0]],a[b[2]]-a[b[0]]))
   for k in f.vertices:
    j=k.normal_index;ns[j].append(n if n@l.facenormals[j]>=0 else -n)
  for j,a in ns.items():
   r=normal(np.sum(a,axis=0))
   if np.linalg.norm(r)>.99:l.facenormals[j]=tuple(r)
 # El nuevo sólido se divide por caras para conservar la convexidad de cada componente.
 t=totria(road,[f for f in road.faces if 'gravel'in f.texture])
 assert len(t)==490
 g=py.LOD();g.resolution=geo.resolution;g.properties.update(geo.properties)
 for j,v in enumerate(t):st31.add_prism(g,v,j+1,depth=.46)
 m.lods[1]=g
 return save_model(root,i,m,cauce='Tigoda_canal')
def verificar(cat):
 rec={}
 i=19399094
 b=load(i,arch(cat[i]).read_bytes());a=odol(i)
 assert lodblocks(arch(cat[i]).read_bytes(),b)[-1]==lodblocks(raw(i),a)[-1] or np.array_equal(np.sort(materialize(a,pose(i),model(i))['firme'].reshape(-1,3),axis=0),np.sort(objnew(i,cat[i])['firme'].reshape(-1,3),axis=0))
 def normtri(q):return sorted(tuple(x)for x in q.reshape(-1,9))
 assert normtri(objnew(i,cat[i])['firme'])==normtri(only('firme',i))
 rec['tablero']=len(only('firme',i))
 s=np.array([xyz(q)for q in b.lods[0].vertices])@pose(i)[:3]+pose(i)[3];s=s[s[:,1]<8.4]
 rec['penetracion_minima']=float(np.min(suelo1(s[:,::2])-s[:,1]))
 assert rec['penetracion_minima']>.14
 i=19399096;v=objnew(i,cat[i]);aa=original(i)
 for k in ('vista','agua'):assert normtri(aa[k])==normtri(v[k])
 x,z=np.meshgrid(np.arange(11353,11361.01,.12),np.arange(6717.5,6722.5,.025))
 q=np.c_[x.ravel(),z.ravel()]
 for name,j in [('antes',aa),('nuevo',v)]:
  for w,g in [('vista','gravaV'),('agua','grava')]:
   d=lamina(j[w],q)-np.maximum(lamina(j[g],q),floor(q)if name=='antes'else suelo1(q))
   width=(d.reshape(x.shape)>.009).sum(0)*.025
   rec[name+w]=[float(width.min()),float(width.mean()),float(width.max())]
 print(rec)
 assert rec['nuevovista'][0]>rec['antesvista'][0]+.5 and rec['nuevoagua'][0]>rec['antesagua'][0]+.5
 return rec
if __name__=='__main__':
 root=D/sys.argv[1]
 pasoT()
 if not (root/'resultado.json').exists():
  preparo(root);s=puente(root);q=lecho(root);finish(root,{s['id']:s,q['id']:q})
 save(root/'estado.json',verificar(catalogo(['tren1',root.name])))
