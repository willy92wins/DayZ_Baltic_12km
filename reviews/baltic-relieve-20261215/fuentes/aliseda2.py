from vanos import *
def margen():
 a=np.array([9.,11.,13.,14.4,16.,18.5,20.5,22.,24.6,26.,28.4,30.5,33.2,36.,37.5,39.5,42.,44.,45.6,47.,49.,51.])
 iz=np.array([-3.78,-3.15,-2.36,-1.,-.28,-.89,-1.62,-1.49,-.56,-.88,-1.97,-1.88,-.73,-1.73,-1.61,-.58,1.63,3.8,5.08,4.77,3.96,4.7])
 de=np.array([4.75,4.33,4.18,4.79,5.38,5.61,5.06,5.24,5.32,4.93,4.02,4.84,5.65,5.57,4.83,5.54,7.23,9.81,11.44,11.95,12.38,12.7])
 b=np.arange(9.,51.,.45);f=np.arange(-3.04,2.55,.38)
 path=near(foto['ORE3'],46,todo);tr=cKDTree(path['matrix'][:,9::2])
 ans=[]
 for s,line in [(1,iz),(-1,de)]:
  u,d=np.meshgrid(b,f);v=CubicSpline(a,line)(u)+s*d
  q=np.stack((7810+(u+v)/np.sqrt(2.),6675+(u-v)/np.sqrt(2.)),axis=-1).reshape(-1,2)
  x,z=q.T;U=u.ravel();D0=d.ravel()
  g=suelo1(q)
  y=3.975-.177*D0+.018*np.cos(U*1.545)+.01*np.sin(.96*x-1.42*z)
  y=np.minimum(y,g+.32)
  alpha=fade((U-9.1)/3.45)*fade((50.5-U)/4.3)*fade((2.88-np.abs(D0))/1.44)
  nearby=tr.query(q)[0]
  y=np.minimum(y,np.maximum(g-.018,4.039+.154*nearby))
  if s<0:alpha*=fade((47.1-U)/1.9)
  y=g-.109+alpha*np.maximum(0.,y-(g-.109))
  t=st31.strip_faces(*u.shape);t=t[(y-g)[t].max(1)>-.017]
  v=np.c_[x,y,z][t]
  # Mantener orientación coherente de las caras.
  sel=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])[:,1]>0;v[sel]=v[sel,::-1]
  ans.append(v)
 return np.vstack(ans)
def crear(root):
 i=16820980;m=ml(i);p=origen(i);h,g,mem,rd=m.lods
 assert not len(g.faces) and not np.any(centro(i))
 s=margen();print('Lenguas',len(s));assert len(s)<4900
 tria(h,s,p,bed,scale=3.63)
 for j,t in enumerate(s):st31.add_prism(g,t-p,j+1,depth=.4275)
 tria(rd,s,p,st31.BED_ROAD)
 v=s.mean(1);pt=v[:,::2];rng=np.random.default_rng(1284)
 a=(v[:,1]>4.054)&(v[:,1]>suelo1(pt)-.018)&(rng.random(len(v))<.38)
 old=len(h.faces)
 matas(h,p,v[a],i,amp=.47)
 for k,f in enumerate(h.faces[old:]):
  f.texture=rush;f.material=carrizo if (k//12)%4 else pradera
  for x in f.vertices:x.uv_sets[1]=x.uv
 vertices(h,[points(g).min(0),points(g).max(0),points(mem).min(0),points(mem).max(0)]);setbounds(h,centro(i))
 preparo(root);r=save_model(root,i,m,cauce='Oredezh_orilla',talud=len(s),matas=(len(h.faces)-old)//12)
 finish(root,{i:r})
def verificar_ore(root):
 i=16820980;old=original(i);r=read(root/'resultado.json')[str(i)]
 a=objnew(i,r|dict(serie=root.name))
 x,z=np.meshgrid(np.arange(-7.,14.,.055),np.arange(12.5,48.5,.075))
 q=np.stack((7810+(z+x)/np.sqrt(2.),6675+(z-x)/np.sqrt(2.)),axis=2).reshape(-1,2)
 f=suelo1(q);rec={}
 def sig(t):return sorted(tuple(x)for x in t.reshape(len(t),9))
 for label,g in [('vista','gravaV'),('agua','grava')]:
  assert sig(a[label])==sig(old[label])
  w=lamina(localT(label,*foto['ORE3'],55),q)
  for pref,src in [('antes',old),('despues',a)]:
   y=np.maximum(f,lamina(src[g],q)if len(src[g])else f)
   wet=((w-y)>.01).reshape(x.shape)
   l=np.argmax(wet,1);u=len(x[0])-1-np.argmax(wet[:,::-1],1)
   print('huecos',sum(wet.sum(1)<u-l+1),'giros',[[round(float(z[j,0]),2)for j in np.flatnonzero(abs(np.diff(k))>3)[:6]] for k in (l,u)])
   rec[label+'_'+pref]=dict(secciones=len(l),ancho=float(np.min(np.sum(wet,axis=1))*.055),quiebros=[float(np.ptp(np.diff(i,1))*.055) for i in [l,u]],minimo_central=float(np.min((w-y).reshape(x.shape)[np.arange(len(l)),(u+l)//2])))
   print(label,pref,rec[label+'_'+pref])
   assert rec[label+'_'+pref]['ancho']>3.9
 if len(sys.argv)==2:save(root/'estado.json',rec)
if __name__=='__main__':
 root=D/sys.argv[1]
 if len(sys.argv)>2:
  g=margen();i=16820980;t=original(i)
  a=dict(t,grava=g,gravaV=np.vstack([g,t['gravaV']]))
  objnew=lambda i,r:a
  verificar_ore(root);sys.exit()
 if not (root/'resultado.json').exists():crear(root)
 verificar_ore(root)
