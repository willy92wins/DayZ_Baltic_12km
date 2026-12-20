from lectura_suelos import *
def cam(no,param=None):
 rows=read(E/'sobre_tablas.json')['ruta'] if no in (26,27) else read(D/('rutaE1.json'if no>20 else 'rutaB1.json'))
 row=next(t for t in rows if t['id']=='V%02d'%no)
 if param is None:param=[1.698,801.,0.,0.,0.]
 al,f,tx,ty,off=param
 eye=np.array(row['feet'])+[0.,al,0.]
 dir=np.array(row['target'])-eye;dir=dir/np.linalg.norm(dir);u=np.cross([0,1,0],dir);u/=np.linalg.norm(u)
 eye+=off*u
 mat=np.stack([u,np.cross(dir,u),dir])
 def proy(xyz):
  arr=(np.array(xyz)-eye)@mat.T
  return np.stack((f*arr[...,0]/arr[...,2]+800+tx,450+ty-f*arr[...,1]/arr[...,2],arr[...,2]),-1)
 return proy,eye,mat
def objetivo():
 q=np.array([[4798.35,5386.92],[4788.7,5380.93],[4784.73,5385.26],[4794.78,5397.04]])
 t=np.load(C/'hv.npy')
 p=np.c_[q[:,0],suelo(q,t),q[:,1]]
 for i in [21,23]:
  proy,*_=cam(i);print(i,np.c_[p,proy(p)].round(3))
def entorno(no,extra=None):
 t=np.load(C/'hv.npy')
 if no in (21,23):
  p=np.load(D/'saba6/salida.npz')
  gm=extra if extra is not None else p['gravaV']
  a0=4782;a1=4824;z0=5352;z1=5406
 else:
  o=Curso(s13 if no in (14,26) else s14)
  p=np.load(D/'cauces3'/(o.k+'-lectura.npz'));t=np.load(D/'cauces3/altura_prueba.npy');gm=p['gravaV']
  x,z=(centro(o)//6*6).astype(int);a0=x-126;a1=x+126;z0=z-126;z1=z+126
  if extra is not None:gm=extra
  else:gm=np.vstack([gm,o.ts['gravaV'][~np.isin(o.ix['gravaV'],o.ids)]])
 q,it=red(a0,a1,z0,z1,6.)
 tierra=np.c_[q[:,0],suelo(q,t),q[:,1]][it]
 grupos={'tierra':tierra,'lecho':gm,'rio':p['vista']}
 if no in (26,27):grupos['rio']=np.vstack([grupos['rio'],o.ts['vista'][~np.isin(o.ix['vista'],o.ids)]])
 if no in (21,23):grupos.update(mar=np.c_[q[:,0],np.full(len(q),.79),q[:,1]][it],piedras=p['piedras'])
 return t,grupos
def ver(no,u,extra=None,param=None):
 t,gr=entorno(no,extra);proy,eye,m=cam(no,param)
 p=np.array(u,float)
 def toque(tr):
  a=proy(tr);a=a[np.min(a[:,:,2],1)>.05].copy()
  z=a[:,:,2].copy()
  a[:,:,2]=a[:,:,1];a[:,:,1]=1./z
  return 1./np.maximum(1.e-6,Plano(a).top(p))
 profundidad=np.array([toque(ar)for ar in gr.values()])
 k=np.argmin(profundidad,0);dist=profundidad.min(0)
 if param is None:param=[1.698,801.,0.,0.,0.]
 al,f,tx,ty,off=param
 xyz=eye+(dist[:,None]*np.c_[(p[:,0]-800-tx)/f,(450+ty-p[:,1])/f,np.ones(len(p))])@m
 assert np.max(abs(proy(xyz)[:,:2]-p))<.001
 h=suelo(xyz[:,::2],t);g=Plano(gr['lecho']).top(xyz[:,::2]);w=Plano(gr['rio']).top(xyz[:,::2])
 if no in [21,23]:
  s,n=sn(xyz[:,::2]);d=n-curva(s)
  ad=np.stack([s,d],1)
 else:ad=xyz[:,::2]
 for xx,l,j,si in zip(p,k,np.c_[ad,h,g,w,xyz[:,1]],xyz):
  print(tuple(map(int,xx)),list(gr)[l],j.round(2),si[::2].round(2))
 return k,xyz
if __name__=='__main__':
 objetivo()
 ver(23,[(x,y)for x,y in [(311,602),(650,381),(920,411),(1010,419),(1160,432),(1220,435),(1340,449),(670,614),(816,619),(965,627),(1190,640),(673,440),(790,482),(790,420),(767,412),(485,493),(902,401),(901,468),(575,512)]])
 ver(21,[(120,401),(210,410),(360,400),(525,388),(496,486),(853,523),(469,497),(555,380),(588,391)])
 ver(15,[(50,540),(343,547),(430,541),(1170,528),(1345,525),(1482,526),(1510,519),(1523,515),(1173,508),(1227,486)])
