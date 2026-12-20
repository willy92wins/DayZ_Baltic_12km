from viales import *
def tabla_nodo(q):
 u=np.asarray(q,float)*[1/6,-1/6]+[0,2047];u=u.clip(0,2046.99999999)
 a=u.astype(int);x,z=(u-a).T
 r=a[:,0]+2048*a[:,1]
 filas=np.stack([r,r+2049,r+1,r+2048],1)
 coefs=np.stack([1-np.maximum(x,z),np.minimum(x,z),np.maximum(x-z,0),np.maximum(z-x,0)],1)
 return filas,coefs
def suelo(q,hh=h):
 x,b=tabla_nodo(q);return np.sum(hh.ravel()[x]*b,1)
def cruza(p,q):return p[...,0]*q[...,1]-p[...,1]*q[...,0]
class Plano:
 def __init__(self,t):
  self.t=np.asarray(t,dtype=float)
  self.pol=sh.polygons(self.t[:,:,::2])
  self.tree=sh.STRtree(self.pol)
 def muestras(self,pts):
  i,j=self.tree.query(sh.points(pts))
  t=self.t[j];v=t[:,0];ab=t[:,1]-v;ac=t[:,2]-v
  d=pts[i]-v[:,::2];a,b=ab[:,::2],ac[:,::2]
  det=cruza(a,b)
  with np.errstate(divide='ignore',invalid='ignore'):
   u=cruza(d,b)/det;z=cruza(a,d)/det
   keep=(abs(det)>1.e-10)&(u>-.00003)&(z>-.00003)&(u+z<1.00003)
  return i[keep],j[keep],v[keep,1]+ab[keep,1]*u[keep]+ac[keep,1]*z[keep]
 def top(self,pts,base=-100.):
  a=np.full(len(pts),base,dtype=float);i,j,y=self.muestras(pts);np.maximum.at(a,i,y);return a
 def dist(self,pts,maxd=50):
  a=np.full(len(pts),np.inf);idx,dist=self.tree.query_nearest(sh.points(pts),max_distance=maxd,all_matches=False,return_distance=True)
  a[idx[0]]=dist;return a
@lru_cache(1)
def capasagua():return Plano(np.load(V/'wet.npy'))
@lru_cache(1)
def asfaltos():return Plano(fisico())
@lru_cache(1)
def carriles():
 mask=np.array([n.startswith(world+'/rail/') for n in ns])
 rows=np.flatnonzero(mask[ob['model']]);return rows,cKDTree(xy(ob[rows]))
def caras(l):
 return np.array([(f.vertex_indices[0],x,y)for f in l.faces for x,y in pairwise(f.vertex_indices[1:])],dtype=int).reshape(-1,3)
@lru_cache(220)
def nativo(j):
 n=ns[ob['model'][j]];cl=od.ODOL.from_bytes(recurso(n),strict=True)
 assert not cl.lod_errors
 m=ob['matrix'][j].reshape(4,3).astype(float);x=[]
 for i,l in enumerate(cl.lods):
  if i and abs(l.resolution-3e15)>1e9:continue
  t=(np.array([xyz(q)for q in l.vertices])@m[:3]+m[3])[caras(l)]
  x.append(t)
 return x
def material_ferreo(p,r=84.):
 ix,arbol=carriles();j=ix[arbol.query_ball_point(p,r)]
 t=[nativo(i)for i in j]
 tra=np.vstack([q[-1]for q in t if len(q)==2])
 return Plano(tra)
def cortes():
 datos=[]
 for i in sorted(set(k['eje']for k in read(E/'ejes_v6.json')['excepciones']if k['tipo']=='agua')):
  p=equi(ejes[i],.5);s=cum(p)
  q=asfaltos().dist(p,12)>6
  ter=suelo(p);nivel=capasagua().top(p,.75)
  for a,b in intervalos(q&(ter<nivel)):
   punto=p[(a+b-1)//2]
   datos.append(dict(eje=i,sector=sector(*punto)+1,centro=punto,dist=s[[a,b-1]],extremos=p[[a,b-1]],largo=s[b-1]-s[a],prof=np.max(nivel[a:b]-ter[a:b]),y=nivel[a:b].max()))
 for k in datos:print(k['eje'],np.round(k['centro']).astype(int),round(k['largo'],1),round(k['prof'],2),round(k['y'],2))
 save(E/'cruces_sin_firme.json',datos)
if __name__=='__main__':cortes()
