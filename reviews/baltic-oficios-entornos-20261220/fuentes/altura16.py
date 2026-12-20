from lugares16 import *
def local(l,row,k):
 f=forma(N[row['model']]);v=f.mundo(row['matrix'],k);v[:,::2]=l.l(v[:,::2]);v[:,1]-=l.xyz[1]
 return v[f.f[k]]
@lru_cache(None)
def suelo(i):
 l=lugar(i);superficies=[]
 for row in l.area:
  uid=row['ids']
  if uid not in l.fijas:continue
  name,b,g,w,s=l.fijas[uid]
  if w.is_empty or name.startswith('dz/'):continue
  t=local(l,row,'W')
  h=t[:,:,1];t=t[(h.min(1)>-.65)&(h.max(1)<.45)]
  if len(t):superficies.append(t)
 return np.vstack(superficies) if superficies else np.empty((0,3,3))
def piso(l,q):
 p=np.asarray(q);r=p.reshape(-1,2);z=l.h(r);ts=suelo(l.i)
 if len(ts):
  a,b=r.min(0),r.max(0);t=ts[:,:,::2]
  for f in ts[((t.max(1)>=a)&(t.min(1)<=b)).all(1)]:
   o=f[0,::2];mx=f[1:,::2]-o
   if abs(np.linalg.det(mx))<1e-10:continue
   uv=(r-o)@np.linalg.inv(mx)
   hit=(uv.min(1)>=-1.e-6)&(uv.sum(1)<=1.000001)
   z[hit]=np.maximum(z[hit],f[0,1]+uv[hit]@(f[1:,1]-f[0,1]))
 return z.reshape(p.shape[:-1])
def detalle(i):
 l=lugar(i)
 for k,(n,b,g,w,s)in l.fijas.items():
  if k not in l.ids and (i not in(3,4,6)or np.linalg.norm(np.mean(b,axis=0)[::2])>7 and k<19402500):continue
  print(i,k,Path(n).stem,b.round(2).ravel(),round(g.area,2),round(w.area,2))
 q=np.stack(np.meshgrid(np.arange(-5,5.1,.5),np.arange(-5,5.1,.5)),-1).reshape(-1,2)
 d=(piso(l,q)-l.h(q))*100
 print('piso cm',np.percentile(d,[0,50,100]).round(1),'cota frente',(piso(l,[[0,-2],[0,-1],[0,0],[0,1]])*100).round(1))
if __name__=='__main__':
 for i in [1,2,3,4,5,6,9,12]:detalle(i)
 print('plantas',[(k,v['tipo'],Path(v['modelo']).stem.removesuffix('_summer'))for k,v in ca.GR.items() if v['maxV'][1]<6])
