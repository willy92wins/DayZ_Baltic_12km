from relieve import *
def lamina(t,points):
 tree=sh.STRtree(sh.points(points))
 w=np.full(len(points),-80.)
 for first in range(0,len(t),50000):
  b=t[first:first+50000];idx,pk=tree.query(sh.polygons(b[:,:,::2]),predicate='intersects')
  A=b[idx,0];u=b[idx,1]-A;v=b[idx,2]-A
  det=u[:,0]*v[:,2]-v[:,0]*u[:,2]
  det=np.where(abs(det)<1.e-10,np.nan,det)
  dx,dz=(points[pk]-A[:,::2]).T
  val=A[:,1]+(dx*v[:,2]-dz*v[:,0])/det*u[:,1]+(dz*u[:,0]-dx*u[:,2])/det*v[:,1]
  good=np.isfinite(val)
  np.maximum.at(w,pk[good],val[good])
 return w
def cortes():
 axis=np.load('ejes.npy')
 ids=np.where(axis[:,6]%25==0)[0];row=axis[ids]
 u=np.arange(-15.,15.01,.25)
 pts=row[:,None,:2]+u[None,:,None]*row[:,None,4:6]
 flat=pts.reshape(-1,2)
 water=lamina(np.load('laminas.npy',mmap_mode='r'),flat).reshape(pts.shape[:2])
 gravel=lamina(np.load('lechos.npy',mmap_mode='r'),flat).reshape(pts.shape[:2])
 np.savez('secciones.npz',p=pts,id=ids,agua=water,grava=gravel,u=u)
 print(len(ids),len(flat))
def contorno(g,volver=False):
 level=np.load('lamina15.npy',mmap_mode='r')
 y,x=np.nonzero(level>0)
 old=np.zeros(level.shape,bool);new=np.zeros_like(old)
 for a in range(0,len(y),90000):
  i,j=y[a:a+90000],x[a:a+90000]
  for mask,height in [(old,h),(new,g)]:mask[i,j]=suelo(height,j*1.5,12282.-i*1.5)<level[i,j]-.001
 assert not (old&~new).any()
 space=new&~old
 labs,num=nd.label(new,np.ones((3,3)))
 hits=np.zeros(num+1,dtype='bool');hits[labs[old]]=True
 fresh=space&(~hits[labs])
 m=nd.label(old,np.ones((3,3)))[1]
 y,x=np.nonzero(fresh)
 print('conexiones 1.5',m,num,'más',int(space.sum()),'aislados',len(y))
 if len(y):print('muestra',list(zip(x[:3]*1.5,12282.-y[:3]*1.5)))
 np.save('charcos.npy',np.column_stack([x*1.5,12282.-y*1.5]))
 return dict(muestras_antes=old.sum(),muestras_despues=new.sum(),perdidas=(old&(~new)).sum(),nuevas=space.sum(),nuevas_aisladas=len(y),grupos=[m,num])
if __name__=='__main__':
 g=np.load('nuevo.npy')
 contorno(g)
 if not Path('secciones.npz').exists():cortes()
