from junta import *
def juncos(h,p,R,W,i,rng,espacio):
 # Agrupar las matas sólo en los tramos emergidos entre el cauce y el terreno circundante.
 v=R[:,:,::2];a,b=(v[:,1:,:]-v[:,:1,:]).transpose(1,0,2);area=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])*.5
 indices=np.repeat(np.arange(len(R)),(area*5.7+rng.random(len(R))).astype(int))
 pts=np.einsum('ij,ijk->ik',rng.dirichlet(np.ones(3),len(indices)),R[indices])
 x,y,z=pts.T;v=pts[:,::2];liq=lamina(W,v);base=suelo1(v)
 keep=(y>liq+.118)&(y>base-.028)&(y<3.51)&(y>2.58)
 dense=np.sin(.97*x+.69*z)+.61*np.cos(z*1.72-.93*x)+.44*np.sin(2.4*x+z*2.7)+.42*np.sin(.39*x-.52*z)
 keep&=rng.random(len(x))<fade((dense+.21)/1.8)*.89
 keep&=espacio(pts)
 old=len(h.faces)
 use=pts[keep].copy()
 if not len(use):return 0
 rng.shuffle(use);matas(h,p,use[:480],i,amp=.53,limit=20000)
 for k,f in enumerate(h.faces[old:]):
  f.texture=rush;f.material=carrizo if (k//12)%4 else pradera
  for v in f.vertices:v.uv_sets[1]=v.uv
 return (len(h.faces)-old)//12
def ajustar(root):
 preparo(root)
 out={};rng=np.random.default_rng(63207)
 W=localT('vista',5130,5841,58)
 for i in [19394394,19394395,19394396,19394397]:
  m=ml(i);p=origen(i);assert np.allclose(pose(i)[:3],np.eye(3))
  h,geo,mem,rd=m.lods;changes=[]
  for j,l in [(0,h),(3,rd)]:
   t=points(l)+p;x,y,z=t.T
   ix=set(k.point_index for f in l.faces if 'gravel'in f.texture or 'stone_tex' in f.texture for k in f.vertices)
   assert not any(k.point_index in ix for f in l.faces if 'flowmap'in f.texture or 'water_ext'in f.texture for k in f.vertices)
   # Dos lenguas someras en las curvas, sin mover la lámina ni reducir el canal profundo.
   u=x+z
   a=fade((u-10957)/9.)*fade((11000.-u)/9.)*fade((y-2.415)/.19)*fade((3.45-y)/.55)
   ds=.062+.054*np.sin(x*.88-z*.42)+.038*np.cos(.91*z+x*.65)+.016*np.sin(2.3*x+1.67*z)
   dy=-a*np.maximum(0,ds)
   changes.append(mover(l,p,ix,dy,j==0))
  g=py.LOD();g.resolution=geo.resolution;g.properties.update(geo.properties)
  t=totria(rd,[f for f in rd.faces if 'gravel'in f.texture])
  assert len(t)==912
  for j,v in enumerate(t):st31.add_prism(g,v,j+1,depth=.3515625)
  m.lods[1]=g
  cnt=juncos(h,p,t+p,W,i,rng,lambda pt:(pt[:,0]+pt[:,2]>10948)&(pt[:,0]+pt[:,2]<11014))
  vertices(h,[points(g).min(0),points(g).max(0)]);setbounds(h,centro(i))
  print(i,changes,cnt)
  out[i]=save_model(root,i,m,cauce='Vruda',ajustes=changes,matas=cnt)
 finish(root,out)
def verificar_vruda(root):
 c=catalogo([root.name]);ix=range(19394394,19394398)
 def canon(t):return sorted(tuple(x)for x in t.reshape(len(t),9))
 for i in ix:
  v=objnew(i,c[i]);u=original(i)
  for k in ('vista','agua'):assert canon(v[k])==canon(u[k])
  for k in ('gravaV','grava'):
   t=u[k];assert abs(v[k][:,:,1].max()-t[:,:,1].max())<.2
 x,z=np.meshgrid(np.arange(5117,5150,.082),np.arange(5827,5863,.082))
 q=np.c_[x.ravel(),z.ravel()]
 rec=[]
 for w,g in [('vista','gravaV'),('agua','grava')]:
  up=lamina(np.vstack([only(w,i) for i in ix]),q)
  prev=up-np.maximum(floor(q),lamina(np.vstack([only(g,i) for i in ix]),q))
  new=up-np.maximum(floor(q),lamina(np.vstack([objnew(i,c[i])[g] for i in ix]),q))
  deep=prev>.18
  rec.append(dict(capa=w,profundos=int(deep.sum()),secos=int((new[deep]<=0).sum()),fondo=float(new[deep].min()),area_entrada=float(np.sum((prev>0)&(new<=0))*.082**2)))
  print(rec[-1]);assert new[deep].min()>.07
 save(root/'estado.json',rec)
if __name__=='__main__':
 root=D/sys.argv[1]
 if not (root/'resultado.json').exists():ajustar(root)
 verificar_vruda(root)
