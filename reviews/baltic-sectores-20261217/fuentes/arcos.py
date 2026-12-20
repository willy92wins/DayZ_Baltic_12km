from perfilar_playas import *
from scipy.optimize import minimize
def faces(cota,m,h=h):
 z=h.astype(float)-float(cota);ids=np.flatnonzero(ndi.maximum_filter(m,3)[:-1,:-1])
 # Aritmética de índices en la cuadrícula completa.
 ids=ids+ids//2047
 arr=ids[:,None]+np.array([0,1,2049,2048]);part=z.ravel()[arr]
 ok=(part.min(1)<=0)&(part.max(1)>0)
 # Dos orientaciones. En cada fila se guardan las dos parejas que dan dx y dy locales.
 tr=np.vstack([arr[ok][:,[0,1,1,2]],arr[ok][:,[3,2,0,3]]])
 values=z.ravel()[tr];tr=tr[(values.min(1)<=0)&(values.max(1)>0)]
 e=tr.copy()
 # Extremos de aristas del triángulo. Son el par horizontal, el vertical y la diagonal 00-11.
 a,b=e[:,0:2],e[:,2:4];diag=np.stack([e.min(1),e.max(1)],1)
 ed=np.stack([a,b,diag],1)
 base=z.ravel()[ed]
 i,j=np.where((base[:,:,0]<=0)!=(base[:,:,1]<=0))
 pairs=ed[i,j];u=pairs[:,0].astype('int64')*4294967296+pairs[:,1]
 key=np.argsort(u);p,q=key[:-1],key[1:];k=u[p]==u[q]
 a,b=i[p[k]],i[q[k]]
 assert len(a)>10 and np.all(a!=b)
 return tr,a,b,pairs
def encadenar(d,t,level,s):
 # Polilíneas a partir de las aristas compartidas. Parámetro fijado en la base original.
 k,io=np.unique(t[:,0].astype(np.int64)*4294967296+t[:,1],return_inverse=True)
 io=io.ravel()
 e0,e1=k//4294967296,k%4294967296
 pair=np.stack([e0,e1],axis=1)
 grafo=defaultdict(list)
 for a,b in io.reshape(-1,2).tolist():
  grafo[a].append(b);grafo[b].append(a)
 done=set();paths=[]
 for start in sorted(grafo,key=lambda i:len(grafo[i])):
  if start in done:continue
  walk=[start];p=start
  while True:
   done.add(p)
   otros=[z for z in grafo[p] if z not in done]
   if not otros:break
   p=otros[0];walk.append(p)
  if start in grafo[p]and len(walk)>2:walk.append(start)
  paths.append(np.array(walk,int))
 near=np.searchsorted(d,pair)
 a0=nodos(e0);ab=nodos(e1)-a0
 def points(y):
  v0,v1=y[near].T
  diff=v1-v0
  con=(level-v0)/diff
  p=a0+ab*con[:,None]
  return p,-np.column_stack([1-con,con])/diff[:,None]
 z=points(s)[0];row=[];val=[];tags=[];sz=0
 for n,x in enumerate(paths):
  a=cum(z[x]);length=a[-1]
  if length<15:continue
  wire=np.arange(0.,length,1.3)
  i=np.searchsorted(a,wire,side='right').clip(1,len(a)-1)
  weight=(wire-a[i-1])/np.maximum(1.e-12,a[i]-a[i-1])
  row.append(np.column_stack([x[i-1],x[i]]));val.append(np.column_stack([1-weight,weight]))
  tags.append(np.full(len(i),n))
  sz+=len(i)
 tag=np.hstack(tags);ii=np.arange(sz)
 mat=csr_matrix((np.vstack(val).ravel(),(np.repeat(ii,2),np.vstack(row).ravel())),shape=(sz,len(pair)))
 stencils=[]
 for n,k0 in [(3,.29),(5,.58),(9,.093)]:
  ok=tag[2*n:]==tag[:-2*n];ii0=ii[n:-n][ok]
  stencils.append((mat[ii0]-mat[ii0-n],mat[ii0+n]-mat[ii0],k0))
 def penalidad(altura):
  p,der=points(altura)
  total=0.;vec=np.zeros_like(p)
  for A,B,scale in stencils:
   a=A@p;b=B@p
   la=np.sqrt(np.sum(a*a,1)+.0001);lb=np.sqrt(np.sum(b*b,1)+.0001)
   ua=a/la[:,None];ub=b/lb[:,None]
   e=ua-ub;e2=np.sum(e*e,1)
   total+=scale*np.sum(e2+e2*e2*1.125)
   w=scale*e*(1+2.25*e2[:,None])
   vec+=A.T@((w-ua*np.sum(ua*w,1)[:,None])/la[:,None])-B.T@((w-ub*np.sum(ub*w,1)[:,None])/lb[:,None])
  back=np.sum(vec*ab,1)[:,None]*der
  return total,np.bincount(near.ravel(),weights=back.ravel(),minlength=len(altura))
 return penalidad
def optimizar(cota,seleccion,dc,h=h,tope=None):
 t,a,b,pairs=faces(cota,seleccion,h)
 grid,addr=np.unique(t,return_inverse=True)
 addr=addr.reshape(-1,4)
 x0=h.ravel()[grid].astype(float)
 extra=encadenar(grid,pairs,cota,x0)
 islake=cota>1.2;mov=seleccion.ravel()[grid].copy()
 cover=ndi.distance_transform_edt(seleccion).ravel()[grid]
 l=-np.minimum(.47 if islake else .61,cover*.185);u=np.minimum(.43 if islake else .58,cover*.187)
 y=x0-cota
 # Permanencia del lado seco, del mojado y del calado. Respetar también el intervalo de marea en el golfo.
 if islake:
  mov&=x0>1.004
 else:
  mov&=x0>-3.28
 for pivot in ([cota]if islake else [cota,1.]):
  prev=x0-pivot
  u=np.where(prev<=0,np.minimum(u,np.maximum(0,-prev-.015)),u)
  l=np.where(prev>0,np.maximum(l,np.minimum(0,-prev+(.048 if islake else .015))),l)
 if islake:l=np.maximum(l,np.minimum(0.,1.005-x0))
 u=np.where(y<-.60,np.minimum(0,u),u) if islake else np.where(y<-.47,np.minimum(u,np.maximum(0.,-.31-x0)),u)
 l=np.where(mov,l,0);u=np.where(mov,u,0)
 if tope is not None:
  limite=tope.ravel()[grid]
  l=np.maximum(l,-limite)
  u=np.minimum(u,limite)
 bound=np.stack([l,u],1)
 # Es un problema angular. En cada cara, su gradiente horizontal da la normal a la orilla independientemente de dónde la corta.
 def grad(q):return np.stack([q[addr[:,1]]-q[addr[:,0]],q[addr[:,3]]-q[addr[:,2]]],1)
 g0=grad(x0);s0=leng(g0)
 bb=np.maximum(np.minimum(s0,.98),.085)
 peso=np.minimum(5.,.13/(.12+np.bincount(addr.ravel(),weights=np.repeat(s0,4))/np.bincount(addr.ravel()))**2)
 radio=np.where(cota==.75,.042,.043)
 # Conservar perfiles largos. Una penalización del cambio de altura evita recortar puntas enteras.
 def loss(delta):
  q=x0+delta;g=grad(q)
  norm=np.sqrt(np.sum(g*g,1)+1.e-14)
  n=g/norm[:,None]
  diff=n[a]-n[b]
  d2=(diff*diff).sum(1)
  sharp=np.maximum(0,d2-.112)
  adjusted=diff*(1.+18*sharp[:,None])
  A=np.stack([np.bincount(a,weights=v,minlength=len(n))-np.bincount(b,weights=v,minlength=len(n)) for v in adjusted.T],axis=-1)
  gg=(A-n*np.sum(n*A,axis=1)[:,None])/norm[:,None]
  # Disuadir la creación de paredes en tierra o en el fondo.
  scal=radio*(g-g0)/(bb[:,None]**2)
  gg+=scal
  total,der=extra(q)
  objective=total+d2.sum()+9.*(sharp*sharp).sum()+np.sum(delta*delta*peso)+np.sum((g-g0)*scal)
  vec=np.stack([-gg[:,0],gg[:,0],-gg[:,1],gg[:,1]],1).ravel()
  return objective*.5,der+np.bincount(addr.ravel(),weights=vec)+delta*peso
 # Preacondicionador. Evita que una lámina casi horizontal inmovilice el resto del litoral.
 s=np.clip(np.bincount(addr.ravel(),weights=np.repeat(s0,4))/np.bincount(addr.ravel()),.018,1.45)
 def function(x):
  val,g=loss(x*s);return val,g*s
 res=minimize(function,np.zeros(len(grid)),jac=True,method='L-BFGS-B',bounds=bound/s[:,None],options={'maxiter':250,'ftol':1.e-10,'maxcor':11})
 delta=res.x*s;pre=loss(np.zeros(len(grid)))[0]
 print('grad',round(pre,2),round(res.fun,2),len(t),len(grid),res.nit,flush=True)
 assert res.fun<=pre
 # Compensación en el lado de tierra, con los nodos de intersección fijos.
 mod=np.zeros(h.shape,dtype=float);mod.ravel()[grid]=delta
 fin=np.zeros(h.shape,dtype=bool);fin.ravel()[grid]=True
 interior=seleccion&~fin&(dc>0)&(dc<22)&(h>cota+.07)
 altura0=h.astype(float)
 w0=ndi.gaussian_filter(altura0,.90)-altura0
 holgura=np.minimum(.22,(altura0-cota-.07)*.4)
 for _ in range(3):
  target=.9*ndi.gaussian_filter(mod,.84)+np.clip(.26*w0,-.085,.08)*np.maximum(0.,1.-abs(dc-10)/13.)
  mod[interior]=np.minimum(.19,np.maximum(-holgura[interior],target[interior]))
 if cota<1.:
  for k in [1.0]:
   mod=np.where(altura0<k,np.minimum(mod,np.maximum(0,k-.01-altura0)),np.maximum(mod,np.minimum(0,k+.01-altura0)))
 if islake:
  # Conservar una banda por encima del plano en vértices terrestres que pueden ocultar un límite de tesela.
  mod=np.where(altura0>cota,np.maximum(mod,np.minimum(0,cota+.048-altura0)),mod)
 return mod,res.fun/pre
def calcular():
 with np.load(C/'zonacosta.npz')as r:
  todo=r['sel'];dc=r['dc'];land=r['zona'];nivel=r['agua']
 inicial=np.load(C/'hd.npy');post=inicial.copy();informe=[]
 for i,nombre,cota in [(1,'Golfo',.75),(2,'Ládoga',float(np.float32(1.425))),(3,'Peipus',float(np.float32(2.65))),(4,'Ilmen',2.125)]:
  sector0=todo&(land==i)&(inicial==h)
  d,r0=optimizar(cota,sector0,dc)
  assert np.max(abs(d[~sector0]))==0.
  mov=abs(d)>.0005
  post[mov]+=d[mov]
  ok=post!=inicial
  assert np.all((post[ok]<nivel[ok])==(h[ok]<nivel[ok]))
  ac=sector0&(abs(dc)<14)
  r=medir(h,cota,sector0,ac);t=medir(post,cota,sector0,ac)
  print(nombre,'nodos',mov.sum(),'despl.',np.percentile(abs(d[mov]),[50,99,100]).round(3),'metros',int(r['m']),int(t['m']),'ang',r['angulos'].round(1),t['angulos'].round(1),'agudos',r['mas30'],t['mas30'],flush=True)
  informe.append(dict(nombre=nombre,cota=cota,antes=r,ahora=t,nodos=mov.sum(),zmax=np.max(abs(d)),coste_relativo=r0))
 np.save(C/'hh.npy',post)
 (D/'arcosH.json').write_bytes(enc(informe))
if __name__=='__main__':calcular()
