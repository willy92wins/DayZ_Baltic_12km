from vanos import *
def peñas(root):
 i=16820633;r=catalogo(['ore1'])[i];m=py.P3D(io.BytesIO(arch(r,True).read_bytes()))
 a=objnew(i,r);h,g,mem,rd=m.lods;p=origen(i)
 tex=sorted({(f.texture,f.material)for f in h.faces if 'stone_tex' in f.texture})
 rng=np.random.default_rng(11663)
 spots=[(7504.48,6646.28,.615),(7504.9,6646.88,.435),(7505.59,6647.07,.335),(7506.55,6644.65,.685),(7506.02,6644.15,.505),(7506.19,6645.02,.315),(7508.48,6642.71,.56),(7509.17,6643.18,.72),(7508.88,6643.97,.45),(7509.67,6643.61,.39),(7509.10,6644.44,.27),(7509.63,6646.8,.31),(7510.01,6647.2,.51)]
 pts=[];j0=0
 for ix,(cx,cz,rad)in enumerate(spots):
  n=9;q=np.array([[cx,cz]])
  w=lamina(a['vista'],q)[0];f=suelo1(q)[0]
  if not .09<w-f<.55:continue
  top=min(.19,rad*.315);theta=(np.arange(n)*np.pi*2/n)+rng.uniform(-.135,.135,n)
  sc=rng.uniform(.89,1.12,n);dx=rad*sc*np.cos(theta);dz=rad*.78*sc*np.sin(theta)
  a0=rng.uniform(0,6.1);v=np.c_[dx*np.cos(a0)-dz*np.sin(a0),dx*np.sin(a0)+dz*np.cos(a0)]
  b=[[cx,w+top,cz]]
  for k,key in [(.48,.81),(.78,.28),(1.,-.51)]:
   x=q+v*k
   y=lamina(a['vista'],x)
   assert y.min()>0
   y=y+(key+rng.uniform(-.14,.11,n))*top
   if k==1.:y=np.minimum(suelo1(x)-.085,y)
   b.extend(np.c_[x[:,0],y,x[:,1]].tolist())
  faces=[]
  for j in range(n):
   u=j+1;v=(j+1)%n+1;faces.append([0,u,v])
   for k in (0,n):faces.extend([[u+k,u+n+k,v+k],[v+k,u+n+k,v+n+k]])
  b=np.array(b)
  st31.add_mesh(h,b-p,np.array(faces),*tex[ix%2],uv=(b[:,::2]-p[::2])/1.12)
  t=b[np.array(faces)]
  for tb in t:st31.add_prism(g,tb-p,j0+1,depth=.786);j0+=1
  tria(rd,t,p,st31.BED_ROAD);pts.append([cx,cz,rad,top])
 assert len(pts)>=9
 vertices(h,[points(g).min(0),points(g).max(0),points(mem).min(0),points(mem).max(0)]);setbounds(h,centro(i))
 print('Piedras',len(pts))
 preparo(root);v=save_model(root,i,m,cauce='Oredezh_rapido',escollos=len(pts))
 finish(root,{i:v})
 save(root/'estado.json',dict(escollos=pts))
def comprobar(root):
 i=16820633
 c=objnew(i,catalogo(['ore1',root.name])[i]);a=objnew(i,catalogo(['ore1'])[i])
 for w,g in [('vista','gravaV'),('agua','grava')]:
  assert np.allclose(a[w],c[w],atol=.000001,rtol=0)
  x,z=np.meshgrid(np.arange(7504.,7511.55,.06),np.arange(6641.8,6648,.06))
  q=np.c_[x.ravel(),z.ravel()]
  d=lamina(c[w],q)-np.maximum(lamina(c[g],q),suelo1(q))
  from scipy.ndimage import label
  out,n=label((d.reshape(x.shape)>.035))
  res=set(out[:,0])&set(out[:,-1])-{0}
  print(w,'pasillo',res)
  assert res
if __name__=='__main__':
 root=D/sys.argv[1]
 if not (root/'resultado.json').exists():peñas(root)
 comprobar(root)
