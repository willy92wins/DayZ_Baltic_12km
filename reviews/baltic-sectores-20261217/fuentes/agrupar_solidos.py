from tallar_sur import *
from scipy.spatial import ConvexHull,QhullError
def dominio(x):
 # Convención x,z. Trabajar cerca del origen para no perder precisión al cortar las proyecciones.
 a=x[:,0]
 nor=np.cross(x[:,1]-a,x[:,2]-a)
 pend=-nor[:,::2]/nor[:,1:2]
 return np.c_[pend,a[:,1]-np.sum(a[:,::2]*pend,1)]
def cubiertas(q):
 return sh.polygons(q[:,:,::2])
class Referencia:
 def __init__(self,r):
  self.offset=np.round(r.mean((0,1)));self.offset[1]=0.
  self.r=r-self.offset
  self.a=dominio(self.r);self.pol=cubiertas(self.r)
  self.tree=sh.STRtree(self.pol)
 def desvio(self,caras):
  # La diferencia de dos planos es lineal. Su máximo en la intersección está en un vértice, también si cruzan sus aristas.
  q=cubiertas(caras)
  i,j=self.tree.query(q,predicate='intersects')
  p=sh.intersection(q[i],self.pol[j])
  areas=sh.area(p)
  ac=np.bincount(i,areas,minlength=len(q))
  valido=abs(ac-sh.area(q))<.00000028
  keep=areas>1.e-11
  a,b=sh.get_coordinates(p[keep],return_index=True)
  ci=i[keep][b];ref=j[keep][b]
  dif=dominio(caras)[ci]-self.a[ref]
  delta=np.sum(dif[:,:2]*a,1)+dif[:,2]
  mayor=np.full(len(q),-10.);np.maximum.at(mayor,ci,delta)
  return np.where(valido,mayor,99.)
def formar(p,hasta):
 # Tapa convexa, con pie que queda siempre bajo el terreno. Los dos puntos de cada columna comparten X,Z.
 if len(p)<3:return
 xyz0=np.vstack([p,np.c_[p[:,0],np.full(len(p),hasta),p[:,2]]])
 try:z=ConvexHull(xyz0)
 except QhullError:return
 if len(z.vertices)>24:return
 a,ix=np.unique(z.simplices,return_inverse=True)
 faces=ix.reshape(-1,3)
 xyz0=xyz0[a]
 u=xyz0[faces]
 n=np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0])
 norma=np.linalg.norm(n,axis=1)
 if min(norma)<.000001:return
 orient=np.sum(n*z.equations[:,:3],1)>0
 faces[orient]=faces[orient,::-1]
 top=z.equations[:,1]>.0000001
 if not np.any(top):return
 return xyz0,faces,top
def analizar(ref,ids):
 # Evaluar en una sola operación las proyecciones de todos los grupos. No unir nada que atraviese lateralmente el borde exterior real.
 p=[];i=[]
 for k,u in enumerate(ids):
  z,v,a=u
  p.append(z[v[a]]);i.extend([k]*a.sum())
 x=np.full(len(ids),-1.)
 np.maximum.at(x,i,ref.desvio(np.vstack(p)))
 return x
def unir(ref,selector,t,umbral=.021):
 r=ref.r[selector];pts,ix=np.unique(r.reshape(-1,3),axis=0,return_inverse=True)
 ix=ix.reshape(-1,3)
 edges=defaultdict(list)
 for i,(a,b,c) in enumerate(ix):
  for e in ((a,b),(b,c),(c,a)):edges[tuple(sorted(e))].append(i)
 pares=np.array([v for v in edges.values()if len(v)==2],dtype=int).reshape(-1,2)
 fijos={i:set([i])for i in range(len(r))}
 guia={k:set(v)for k,v in enumerate(ix)}
 index=np.arange(len(r));price={};rechazo=set();etapa=0
 while len(pares):
  cand=np.unique(np.sort(index[pares],1),axis=0)
  cand=cand[cand[:,0]!=cand[:,1]]
  lista=[];geo=[];ranking=[]
  for j,k in cand:
   key=(j,k,len(fijos[j]),len(fijos[k]))
   if key in rechazo:continue
   if key in price:
    ranking.append((price[key],j,k))
    continue
   a=guia[j]|guia[k]
   if len(a)>23:continue
   v=pts[sorted(a)]
   if np.ptp(v[:,::2],axis=0).max()>4.5:continue
   b=formar(v,min(v[:,1])-1.64)
   if b is None:continue
   lista.append(key);geo.append(b)
  if lista:
   extra=analizar(ref,geo)
   for key,e in zip(lista,extra):
    if e>umbral:rechazo.add(key);continue
    j,k=key[:2]
    # Favorecer agrupaciones compactas para no prolongar aristas de contacto lineales.
    cost=max(0.,e)+.00026*np.linalg.norm(np.ptp(pts[sorted(guia[j]|guia[k]),::2],0))
    price[key]=cost;ranking.append((cost,j,k))
  if not ranking:break
  used=set()
  for e,j,k in sorted(ranking):
   if j in used or k in used:continue
   used.add(j);used.add(k)
   index[list(fijos[k])]=j;fijos[j].update(fijos.pop(k));guia[j].update(guia.pop(k))
  etapa+=1
  assert etapa<40
 piezas=[];grupos=[]
 for k in sorted(fijos):
  ps=pts[sorted(guia[k])]
  pa=ps[:,::2]+ref.offset[::2]
  nivel=min(np.min(ps[:,1])-.326,min(suelo(pa,t))-.201)
  assert nivel>min(ps[:,1])-1.64
  pieza=formar(ps,min(ps[:,1])-1.64)
  if pieza is not None:
   v0=pieza[0];v0[v0[:,1]<min(ps[:,1])-.99,1]=nivel
  assert pieza is not None,(k,len(ps),ps.round(4).tolist())
  piezas.append(pieza);grupos.append(sorted(fijos[k]))
 delta=analizar(ref,piezas)
 assert max(delta)<umbral+.0001 and min(delta)>-.00001,(min(delta),max(delta))
 sal=[]
 for gr,(q,ii,tp),dd in zip(grupos,piezas,delta):
  dz=max(dd,0.)+.000042 if dd>.000002 else 0.
  u=q+ref.offset;u[:,1]-=dz
  sal.append((u,ii,tp,dz,gr))
 assert sorted(x for v in grupos for x in v)==list(range(len(r)))
 return sal
def piezas_sueltas(d,crudo='cauces1'):
 if d=='saba':
  root=D/(crudo if crudo.startswith('saba')else 'saba5');t=np.load(root/'terreno.npy')
  r=np.load(root/'salida.npz')['gravaV']
  yield nombre.split('/')[-1],t,Referencia(r),np.arange(len(r)),37
 else:
  if d=='Pliussa':
   from pliussa_alto import Vuelta
   o=Vuelta()
  else:o=Curso(d)
  raw=np.load(D/crudo/(d+'-fuente.npz'));r=raw['r']
  t=tfin.copy();t.ravel()[raw['idx']]=raw['z']
  ir=np.searchsorted(o.sta[1:],o.localizar(r.mean(1)[:,::2])[0],side='right').clip(max=len(o.ids)-1)
  body,_=fisica(t,r)
  ref=Referencia(r)
  for i,(ruta,org)in enumerate(catalogo(o)):
   n=Path(ruta).name
   sel=np.flatnonzero((ir==i)&body)
   ext=0
   if n==o.n:
    f=ff.py.P3D(io.BytesIO((D/crudo/'project/rail'/o.n).read_bytes()))
    ext=len(f.lods[1].selections)-len(sel)
   yield n,t,ref,sel,ext
def calcular(root,d,umbral=.021,prueba=None,crudo='cauces1'):
 for n,t,ref,idx,especial in piezas_sueltas(d,crudo):
  if prueba and prueba not in n:continue
  p=root/(n+'.npz')
  start=time.perf_counter()
  if not p.exists():
   a=unir(ref,idx,t,umbral)
   q,i,b,dz,gr=zip(*a)
   p.parent.mkdir(parents=True,exist_ok=True)
   np.savez_compressed(p,pts=np.vstack(q),tri=np.vstack(i),sup=np.hstack(b),nv=list(map(len,q)),nf=list(map(len,i)),delta=dz,sel=idx,orden=np.hstack(gr),ng=list(map(len,gr)))
  datos=np.load(p)
  print(n,especial,len(idx),'a',len(datos['nv']),len(datos['nv'])+especial,'techo',np.round(np.percentile(datos['delta'],[50,100]),5),'faces',len(datos['tri']),'seg',round(time.perf_counter()-start,2),flush=True)
if __name__=='__main__':calcular(D/sys.argv[1],sys.argv[2],*([float(sys.argv[3]),*sys.argv[4:]] if len(sys.argv)>3 else []))
