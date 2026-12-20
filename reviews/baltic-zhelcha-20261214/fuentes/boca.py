from tramo import *
# Project along the surveyed diagonal onto the pond side.
o=pose(oid);axis=o[0]/np.linalg.norm(o[0]);nx=axis[::2];side=np.array([nx[1],-nx[0]])
ref=raw['agua'][raw['aguaid']==oid][:,:,::2].reshape(-1,2)
edge=(ref@nx).max()
def at(a,t):
 a,t=np.broadcast_arrays(a,t)
 return np.stack((a,t+edge),axis=-1)@np.vstack([side,nx])
org=at(0.,0.)
def localq(x,t):
 a=(x-org[0])/side[0]
 return at(a,t)
def yz(a):return np.stack((a@side,a@nx-edge),axis=-1)
def field0(tag,i,x,z,r):
 t,i0=dbs[1].local(tag,x,z,r,ids=True)
 return t[i0==i] if i>0 else t[i0!=-i]
def trans():
 print(org,nx,side,edge)
 x=np.arange(1423.25,1432.,.25);t=np.array([-.002,.002,.2,.4,.7,1.,1.4,1.58,1.8])
 p=localq(x[:,None],t[None,:]).reshape(-1,2)
 objbed=heights(field0('grava',oid,*pin,6),p)
 real=np.maximum(suelo(grid,*p.T),heights(field0('grava',-oid,*pin,6),p))
 vv=heights(field0('vista',oid,*pin,6),p);cc0=heights(field0('agua',oid,*pin,6),p)
 for a,v in zip(x,np.column_stack([h.reshape(len(x),-1)[:,0]for h in (cc0,vv,objbed)]+[real.reshape(len(x),-1)])):
  print(a,' '.join('---' if z<-1 else '%d'%round(z*100)for z in v))
 i=16817669
 printmeta(i)
 print(o,'reg',i in registry)
 for n in [16817667,16817669,16817686]:
  print(n,model(n),pose(n).round(5),hashlib.sha256(data(model(n))).hexdigest(),len(obj(n).lods))
  for j,l in enumerate(obj(n).lods):
   print(j,len(l.vertices),len(l.faces),[q.split(chr(92))[-1]for q in l.textures],len(l.proxies))
  t,ix=dbs[1].local('laminas',1427,1154,2.1,ids=True)
  print('faces',t[ix==n].round(5).tolist()[:6])
if __name__=='__main__':trans()