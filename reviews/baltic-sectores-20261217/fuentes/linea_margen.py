from pliussa_alto import *
from lectura_suelos import *
def cam(no,param=None):
 rows=read(real/'rutaK1.json')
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

def ver(t,gr,no,u,param=None):
 proy,eye,m=cam(no,param)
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
 ad=xyz[:,::2]
 for xx,l,j,si in zip(p,k,np.c_[ad,h,g,w,xyz[:,1]],xyz):
  print(tuple(map(int,xx)),list(gr)[l],j.round(2))
 return k,xyz

def entorno(o,t=None):
 root=D/'vuelta'
 if t is None:t=np.load(root/'altura_prueba.npy')
 with np.load(root/'Pliussa-lectura.npz')as u:
  gm=o.conjunto('gravaV',u['gravaV'])
  rio=o.conjunto('vista',u['vista'])
 q,it=red(5790,6120,1230,1674,6.)
 tierra=np.c_[q[:,0],suelo(q,t),q[:,1]][it]
 grupos={'tierra':tierra,'lecho':gm,'rio':rio}
 return t,grupos
def ver_zonas():
 o=Vuelta()
 t,g=entorno(o)
 for n,p in [(28,[(476,275),(653,274),(1126,348),(1182,341),(1293,372),(1450,416),(321,311),(620,428),(892,396),(1161,382),(1304,601),(818,352)]),
             (29,[(1197,240),(1248,226),(1248,232),(1210,267),(1330,242),(917,279),(420,388),(301,628),(635,519),(1030,485),(888,615),(780,563),(1210,310)]),
             (27,[(1183,453),(986,337),(1116,438),(1314,563),(241,483),(447,511),(583,326),(315,211)])]:
  print('Vista',n,flush=True)
  k,v=ver(t,g,n,p)
  s,e=o.localizar(v[:,::2]);print(np.c_[s,e].round(2).tolist(),flush=True)
if __name__=='__main__':ver_zonas()
