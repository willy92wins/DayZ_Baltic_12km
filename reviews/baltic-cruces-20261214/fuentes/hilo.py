from acabar import *
from scipy.sparse.csgraph import dijkstra
def trace(db,g,rocks):
 x,z,r,n=8432,7563,25,1501
 step=2*r/(n-1)
 fields=[]
 for d in db:
  m,w,b=scene(d,g,x,z,r,n)
  fields.append(w-np.maximum(m,b))
 clear=np.minimum(*fields)>.102
 clear[raster(rocks,x,z,step,n)>-70]=False
 dist=nd.distance_transform_edt(clear)*step
 start=141;end=1436
 available=(dist>.041)
 gr,nr=nd.label(available)
 valid=sorted(set(gr[:,start])&set(gr[:,end])-{0})
 assert valid
 route=(gr==valid[0])
 # A weighted path on the depth raster supplies a candidate only. No raster distances enter the proof.
 a=dist[:,start]*route[:,start];b=dist[:,end]*route[:,end]
 ids=np.flatnonzero(route)
 node=np.full(gr.size,-1,dtype=int);node[ids]=np.arange(len(ids))
 x0,z0=divmod(ids,n)
 e=np.r_[ids,ids];f=np.r_[ids+1,ids+n]
 ok=(f<node.size)&(e%n<n-1)
 e,f=e[ok],f[ok];ok=node[f]>=0;e,f=e[ok],f[ok]
 cost=1.+.42/(.02+np.minimum(dist.flat[e],dist.flat[f]))
 graph=sparse.csr_matrix((cost,(node[e],node[f])),shape=(len(ids),len(ids)))
 i=node[start+n*a.argmax()];j=node[end+n*b.argmax()]
 length,prev=dijkstra(graph,directed=False,indices=i,return_predecessors=True)
 back=[j]
 while back[-1]!=i:
  j=prev[back[-1]];assert j>=0;back.append(j)
 rr,cc=np.divmod(ids[back[::-1]],n)
 q=np.c_[x-r+cc*step,z+r-rr*step]
 return sh.get_coordinates(sh.LineString(q).simplify(.026))
class Surface:
 def __init__(self,t):
  a=flat(t);self.a=a
  self.b=np.linalg.inv(np.concatenate([a[:,:,::2]-a[:,0:1,::2],np.ones((len(a),3,1))],axis=2))
 def runs(self,x,y):
  def bary(q):
   p=np.c_[q-self.a[:,0,::2],np.ones(len(self.a))]
   return np.einsum('ij,ijk->ik',p,self.b)
  u=bary(x);v=bary(y)-u
  # Each barycentric coordinate must stay nonnegative along the interval.
  cut=np.divide(-u,v,out=np.zeros_like(u),where=abs(v)>1.e-14)
  l=np.maximum(0,np.maximum.reduce(np.where(v>1.e-14,cut,-1.),axis=1))
  r=np.minimum(1,np.minimum.reduce(np.where(v< -1.e-14,cut,2.),axis=1))
  valid=(l<r)&(~((abs(v)<=1e-14)&(u<0)).any(1))
  q0=np.sum(u[valid]*self.a[valid,:,1],1)
  slope=np.sum(v[valid]*self.a[valid,:,1],1)
  return np.stack((l[valid],r[valid],q0,slope),axis=1)
def check(path,w,bed,roof):
 holes=[];depth=100.;height=100.;pieces=0
 for x,y in pairwise(path):
  a,b,c=[s.runs(x,y)for s in (w,bed,roof)]
  allcuts=np.unique(np.r_[0.,a[:,:2].ravel(),b[:,:2].ravel(),c[:,:2].ravel(),1.])
  for l,r in pairwise(allcuts):
   half=(l+r)/2
   def subset(u):return u[(u[:,0]<=half)&(u[:,1]>=half),2:]
   above,floor,over=map(subset,(a,b,c))
   if not len(above)or not len(floor):
    holes.append([float((r-l)*np.linalg.norm(y-x)),*(x+half*(y-x)).tolist()]);continue
   pieces+=1
   # Compare both endpoints of each affine interval against every active substrate and ceiling triangle.
   ends=np.array([[1.,1.],[l,r]])
   high=above@ends;low=(floor@ends).max(0)
   depth=min(depth,float((high-low).min(1).max()))
   if len(over):height=min(height,float(((over@ends).min(0)-high.max(0)).min()))
 return dict(intervalos=pieces,hueco_max_m=max([v[0]for v in holes],default=0),hueco_total_m=sum(v[0]for v in holes),altura_libre_minima_m=height,profundidad_minima_m=depth)
def main():
 db,ad,report=dbcompiled(P/'finales')
 g=np.load(P/'alturas_finales.npy')
 rocks=np.vstack([tri(obj(i).lods[5],pose(i)) for i in [16832978,16832979]])
 q=trace(db,g,rocks);L=sh.LineString(q)
 print('recorrido',len(q),q[[0,-1]],L.length)
 assert np.array_equal(q,np.array(read(P/'hilo_base.json')['coordenadas']))
 gaps=L.distance(sh.union_all(sh.polygons(flat(rocks)[:,:,::2])))
 t=ad[railID]['colision'];high=t[:,:,1].max(1)>4.
 roof=Surface(t[high]);banks=terrain(g,*win['SU'])
 rec=[]
 for d in db:
  a,b=crop('SU',d)
  s=check(q,Surface(a),Surface(np.vstack([banks,rocks,b,t[~high]])),roof)
  print(s);rec.append(s)
 print('margen rocas',gaps)
 save(P/'hilo.json',dict(longitud=L.length,coordenadas=q,capas=rec,distancia_rocas_m=gaps))
 assert gaps>0 and all(r['hueco_max_m']<1e-8 and r['profundidad_minima_m']>.05 and .5<r['altura_libre_minima_m']<10 for r in rec)
if __name__=='__main__':main()