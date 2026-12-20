from junta import *
def torno(x,z):
 v=np.hypot(x-11452.,z-6816.5)
 return fade((22.3-v)/7.7)
def despl(t):
 x,y,z=t.T
 w=torno(x,z)
 return np.c_[w*(.347*np.sin(.637*z-.388*x)+.165*np.sin(.53*x+.42*z)),w*(.236*np.cos(.42*x+.39*z)-.298*np.sin(.593*x-.215*z))]
def remanso(root):
 pasoT();preparo(root);out={}
 ids=[i for i in tig if np.min(np.linalg.norm(only('grava',i)[:,:,::2]-foto['T106'],axis=2))<22.3]
 assert len(ids)>9
 from scipy.spatial import cKDTree
 lines=[]
 for i in ids:
  k=points(ml(i).lods[3])[:195].reshape(5,39,3)[:,19]+origen(i)
  a=k[:,::2]+despl(k)
  lines.append((a[:-1,None]+np.diff(a,axis=0)[:,None]*np.linspace(0,1,39)[None,:,None]).reshape(-1,2))
 eje=cKDTree(np.vstack(lines))
 for i in ids:
  assert np.allclose(pose(i)[:3],np.eye(3))
  p=origen(i)
  m=ml(i);h,geo,mem,rd=m.lods
  for j,l in [(0,h),(3,rd)]:
   t=points(l)+p;x,y,z=t.T
   ix=set(k.point_index for f in l.faces if 'gravel'in f.texture or 'stone_tex' in f.texture for k in f.vertices)
   wat=set(k.point_index for f in l.faces if 'flowmap'in f.texture or 'water_ext'in f.texture for k in f.vertices)
   assert ix.isdisjoint(wat)
   a=list(ix|wat);dp=despl(t)
   for k in a:l.points[k].coords=tuple(t[k]-p+np.array([dp[k,0],0,dp[k,1]]))
   # El fondo sigue sumergido. Evitar el perfil triangular uniforme del caballón de ambas orillas.
   y0=1.69921875;crest=fade((y-y0+.12)/.12)
   dy=torno(x,z)*crest*(.045*np.sin(.56*x-.61*z)+.039*np.cos(.88*z+.92*x)+.038*np.sin(1.38*x-.43*z)-.056)
   dy=np.minimum(dy,np.maximum(0,(y-y0)*.545))
   # Fundir el borde exterior con la vega a lo largo de toda la ladera, antes de llegar al pie.
   a2=points(l)+p;gg=suelo1(a2[:,::2])
   width=eje.query(a2[:,::2])[0]
   w=torno(x,z)*fade((width-2.36)/2.75)
   rg=y-dy-gg
   dy+=w*np.maximum(0,rg+.035)
   mover(l,p,ix,dy,j==0)
  t=totria(rd,[f for f in rd.faces if 'gravel'in f.texture])
  assert len(t)==304
  g=py.LOD();g.resolution=geo.resolution;g.properties.update(geo.properties)
  for j,v in enumerate(t):st31.add_prism(g,v,j+1,depth=.3515625)
  m.lods[1]=g
  # Hierba irregular discontinua y más alta en los flancos secos.
  tex=totria(h,[f for f in h.faces if 'flowmap'in f.texture])+p
  rng=np.random.default_rng(i+5220);old=len(h.faces)
  v=t+p
  pt=np.einsum('ij,ijk->ik',rng.dirichlet(np.ones(3),2200),v[rng.integers(len(v),size=2200)])
  x,y,z=pt.T;f=suelo1(pt[:,::2])
  dens=np.sin(x*.99+z*.82)+np.sin(z*1.68-x*.81)+.7*np.cos(1.77*x+1.23*z)
  keep=(y>1.772)&(y>f-.015)&(rng.random(len(x))<.23*fade((dens+.39)/1.82))
  keep&=(y>lamina(tex,pt[:,::2])+.055)
  matas(h,p,pt[keep],i,amp=.57)
  for k,f in enumerate(h.faces[old:]):
   f.texture=rush;f.material='' if (k//12)%3==0 else carrizo
   for v in f.vertices:v.uv_sets[1]=v.uv
  vertices(h,[points(g).min(0),points(g).max(0),points(mem).min(0),points(mem).max(0)]);setbounds(h,centro(i))
  out[i]=save_model(root,i,m,cauce='Tigoda106',matas=(len(h.faces)-old)//12)
 print(len(out),sum(r['matas']for r in out.values()))
 finish(root,out)
def paso106(root):
 pasoT()
 c=catalogo([root.name]);ix=list(map(int,read(root/'resultado.json')))
 vv=np.vstack([only('vista',i)for i in ix]);obs=[objnew(i,c[i])for i in ix]
 xz=vv[:,:,::2];a,b=(xz[:,1:,:]-xz[:,:1,:]).transpose(1,0,2)
 origin=xz[:,0,:]
 alpha=np.array([[i/14.,j/14.]for i in range(1,14) for j in range(1,14-i)])
 uv=(origin[:,None]+a[:,None]*alpha[:,0:1]+b[:,None]*alpha[:,1:2]).reshape(-1,2)
 non=np.c_[uv[:,0],np.zeros(len(uv)),uv[:,1]]
 apex=vv.reshape(-1,3)
 nextp=(apex[:,::2]+despl(apex)).reshape(-1,3,2)
 end=nextp[:,0];r,s=(nextp[:,1:,:]-end[:,None]).transpose(1,0,2)
 q=(end[:,None]+r[:,None]*alpha[:,0:1]+s[:,None]*alpha[:,1:2]).reshape(-1,2)
 out={}
 for w,g in [('vista','gravaV'),('agua','grava')]:
  up=lamina(np.vstack([v[w] for v in obs]),q)
  prev=lamina(np.vstack([only(w,i) for i in ix]),uv)-np.maximum(suelo1(uv),lamina(np.vstack([only(g,i) for i in ix]),uv))
  new=up-np.maximum(suelo1(q),lamina(np.vstack([v[g] for v in obs]),q))
  deep=prev>.18
  out[w]=dict(muestras=int(sum(deep)),seco=int((new[deep]<=0).sum()),fondo=float(new[deep].min()),area=float(poly(np.vstack([v[w] for v in obs])).area))
  print(w,out[w]);assert new[deep].min()>.05
 save(root/'estado.json',out)
if __name__=='__main__':
 d=D/sys.argv[1]
 if not (d/'resultado.json').exists():remanso(d)
 paso106(d)
