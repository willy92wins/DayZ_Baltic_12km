from krR3 import *
from scipy.interpolate import PchipInterpolator
id_prev,id_next=16826257,16826260
newIds=ki
originalN=complemento
step0=.30
def floorK(P):
 t=np.vstack([originalN(i)[0]for i in [*ki,id_prev,id_next]])
 return np.maximum(calc(t,P),alturas(P[...,0],P[...,1]))
@lru_cache(None)
def trazado():
 c,L,p,q,y=shapeK()
 x=np.array([0.,2.55,5.1,8.2,11.,13.9,17.,19.8,L])
 r=PchipInterpolator(x,np.array([[1.25,1.32,1.56,1.27,1.26,1.13,1.19,1.17,1.02],[1.27,1.46,1.72,1.33,1.24,1.32,1.17,1.08,1.01]]).T)
 return c,L,p,q,y,perfil(c,L,y,r)
def perfil(c,L,y,func):
 # Las dos curvas obedecen su propio límite de tierra. Las aceleraciones se minimizan en XZ.
 from curso25 import qp
 from scipy.linalg import block_diag
 n=147;s=np.linspace(0,L,n)
 C=c(s);T=un(c(s,1));N=cv(T)
 u=np.linspace(0.,2.85,286)
 mat=[];vec=[];capR=[];vals=[];eqs=[];aa=[];rhs=[]
 B=np.eye(n);d=s[1]-s[0]
 D1=np.diff(B,axis=0)/d;D2=np.diff(D1,axis=0)/d;D3=np.diff(D2,axis=0)/d
 for k,sign in enumerate([1.,-1.]):
  A=N*sign;R=C[:,None,:]+A[:,None,:]*u[None,:,None]
  occ=floorK(R)>y(s)[:,None]-.012
  bound=np.argmax(np.c_[occ,np.ones(len(occ),bool)],axis=1)*.01-.012
  target=func(s)[:,k]
  capR.append(bound)
  val=np.zeros(n);val[[0,-1]]=bound[[0,-1]]
  mats=[B,.51*D1];vs=[target,np.zeros(n-1)]
  for f,r in [(2.42,D2),(2.38,D3)]:
   for j in [0,1]:
    mats.append(f*r*A[:,j]);vs.append(-f*r@C[:,j])
  F=np.vstack(mats);mat.append(F);vec.append(np.hstack(vs)-F@val);vals.append(val)
  eqs.append(B[[0,-1]]);aa.append(np.vstack([B,-B,D1,-D1]))
  rhs.append(np.r_[bound,np.full(n,-.64),np.full(2*(n-1),.406)])
 limite=np.minimum(2.18,np.sum(capR,axis=0)-.02)
 result=qp(np.hstack(vals),block_diag(*mat),np.hstack(vec),block_diag(*eqs),np.vstack([block_diag(*aa),np.hstack([-B,-B])]),np.hstack(rhs+[-limite]))
 return CubicSpline(s,result.reshape(2,-1).T)
def aguaQ():
 c,L,p,q,y,r=trazado()
 borders=np.r_[0.,15.951,L]
 m={}
 for i,lo,hi in zip(newIds,borders,borders[1:]):
  s=np.linspace(lo,hi,int(np.ceil((hi-lo)/.245))+1)
  g=r(s)+.45
  for ds,port in [(s,p),(L-s,q)]:
   t=fade(ds/1.65)[:,None]
   g=g*t+lens(port[0]-port[1])*.5*(1.-t)
  assert np.max(g*np.c_[radius(c,s),-radius(c,s)])<.8
  pts=c(s)[:,None,:]+cv(un(c(s,1)))[:,None,:]*g[:,:,None]*np.array([1.,-1.])[None,:,None]
  if lo==0:pts[0]=p
  if hi==L:pts[-1]=q
  v=np.stack([pts[:,:,0],np.broadcast_to(y(s)[:,None],(len(s),2)),pts[:,:,1]],axis=-1).reshape(-1,3)
  t=v[gridfaces(len(s),2)]
  u=t-[0.,.07,0.]
  if lo==0:
   a=v[:2].copy()
   u=np.vstack((np.vstack((a-[.43,0,0],a))[gridfaces(2,2)]-[0.,.07,0.],u))
  if lo==0:
   base=originalN(i)
   sec=np.unique(base[1].reshape(-1,3),axis=0)
   left=base[1][:,:,0].mean(1)<p[:,0].mean()
   assert np.sum(left)==a0*2
   prev=base[1][left]
   t=np.vstack([prev,t])
   preu=base[3][base[3][:,:,0].min(1)<p[:,0].min()-.099]
   u=np.vstack((preu,u))
  if hi==L:
   edge=v[-2:]
   u=np.vstack((u,np.vstack((edge,edge+[.24,0.,-.24]))[gridfaces(2,2)]-[0.,.07,0.]))
  m[i]=[t,u]
 return m,borders
def forma(grid,shape,st):
 c,L,p,q,y,r=trazado()
 x,z=grid.T
 s,u=station(c,L,grid)
 gap=lens(grid-c(s))
 sv=s.clip(0.,L)
 agua=y(sv);F=floorK(grid)
 radial=r(sv)
 radio=radial.mean(1)
 d=u-radial[:,0]+radio
 b=abs(d)/radio
 metros=(b-1.)*radio
 # Transición llana del lecho en el centro y pendiente progresiva hasta la lámina.
 erosion=.012*np.sin(1.09*s+.69*d)+.014*np.cos(.36*s-.33*d)
 depth=.247+.021*np.cos(.81*s+1.6)+erosion
 profundidad=depth*(1.-np.minimum(b,1.)**2.48)
 fondo=agua-profundidad
 br=.027*np.sin(.76*x+.46*z)+.022*np.cos(.45*x-.85*z)+.012*np.sin(1.68*x-1.28*z)
 v=np.maximum(metros,0.)
 slope=.314+.028*np.cos(.92*s)+br
 playa=agua+.098*(1.-np.exp(-2.51*v))+.098*v+br*fade(v/.63)
 H=np.where(metros<0.,fondo,playa)
 # La artesa desagua en los extremos antiguos. Fundir bajo el mismo apoyo y el puerto, sin escalón ni aristas verticales.
 for i,dist in [(id_prev,s),(id_next,L-s)]:
  near=dist<2.2
  a=dist[near];W=agua[near]
  g=grid[near];P=np.maximum(F[near],calc(originalN(i)[0],g))
  ref=W-.41*(1.-np.minimum(b[near],1.)**2.1)+v[near]*.325
  ref=np.where(a<-.18,np.minimum(ref,P-.025),ref)
  mix=fade((a-.08)/2.07)
  H[near]=ref*(1-mix)+H[near]*mix-.27*fade((-a-.075)/.58)
 # Rehacer los dos pequeños deltas de grava de la antigua escuadra con pendiente de terraza.
 zona=(s>-.24)&(s<L+.24)&(gap<abs(u)+.20)&(metros<0.)
 near=ndi.distance_transform_edt(~zona.reshape(shape))*st
 dist=near.ravel()
 def blur(a,sigma):return ndi.gaussian_filter(a.reshape(shape),sigma/st,mode='nearest').ravel()
 w0=np.maximum(dist-.29,0.)
 aluvion=agua+.091+.068*w0+br
 grada=np.maximum(F,np.minimum(aluvion,F+.616))
 cima=np.clip(blur(grada,.625),grada-.05,grada+.067)
 maxdist=1.-fade((dist-2.94)/2.43)
 cima=F+np.maximum(0.,cima-F)*maxdist
 # Es importante suavizar también en la junta entre la antigua triangulación de 6 m y la cama curva.
 cima+=np.minimum(.090,np.maximum(0.,blur(cima,.86)-cima))*maxdist
 blend=fade((dist-.24)/.78)*fade((s-.6)/1.83)*fade((L-s-.52)/1.72)
 # A los lados de los puertos, limitar el recrecido a menos de un metro del nivel del agua.
 prolonga=fade((dist-.382)/.99)
 factor=fade((s-.12)/1.82)*fade((L-s-.105)/1.62)
 soft=(1.-factor)*prolonga
 H=(1-blend)*H+blend*cima
 H=H*(1.-soft)+(F-.038+factor*(cima-F+.038))*soft
 H=np.minimum(H,F+.619)
 H=np.where((dist>1.3)&(H<F+.008),F-.065,H)
 peso=(1.-fade((dist-4.45)/1.44))*fade((s+.63)/.54)*fade((L-s+.52)/.38)
 H=(F-.07)*(1-peso)+peso*H
 H=np.where(gap>np.abs(u)+.51,F-.069,H)
 H=np.maximum(H,F-.067)
 # Conservar el asiento de las piedras de la orilla.
 H=F-.067+fade((lens(grid-pose(16832396)[3,::2])-.64)/.61)*(H-F+.067)
 # Limitar las crestas sobre tierra seca, sin afectar al contorno de agua.
 fact=peso*fade((dist-.205)/.74)*maxdist*fade((lens(grid-pose(16832396)[3,::2])-.64)/.61)
 capF=np.maximum(F,H)
 slope=blur(capF,.44)
 H+=np.minimum(.061,np.maximum(0.,slope-capF))*fact
 H=np.where((H<F+.003)&(dist>1.),F-.067,H)
 return s,H,F
def molde(st=step0):
 cambiar(bajo)
 water,borders=aguaQ()
 x=np.arange(5860.,5894.,st);z=np.arange(1223.,1249.,st)
 X,Z=np.meshgrid(x,z);q=np.c_[X.ravel(),Z.ravel()]
 s,H,F=forma(q,X.shape,st)
 keep=ndi.binary_dilation((H>F-.04).reshape(X.shape),iterations=1)
 tri=gridfaces(*X.shape)
 tri=tri[keep.ravel()[tri].any(1)]
 print('use',q[keep.ravel()].min(0),q[keep.ravel()].max(0),np.round(q[H>F+.003].min(0),3));assert not any([keep[0].any(),keep[-1].any(),keep[:,0].any(),keep[:,-1].any()])
 pts=np.c_[q[:,0],H,q[:,1]]
 idx=np.searchsorted(borders[1:-1],s[tri].mean(1))
 parts={}
 for j,i in enumerate(newIds):
  t=pts[tri[idx==j]]
  orig=originalN(i)[0]
  assert np.array_equal(orig,originalN(i)[2])
  top=np.vstack([orig,t])
  parts[i]=(top,water[i][0],top,water[i][1])
 return parts
def evalK(parts,verbose=True):
 c,L,p,q,y,r=trazado()
 def current(i):return parts[i]if i in parts else originalN(i)
 s=np.linspace(-.75,L+.64,561);n=cv(un(c(s,1)))
 samples=c(s)[:,None,:]+n[:,None,:]*np.linspace(-2.87,2.87,289)[None,:,None]
 T=alturas(samples[:,:,0],samples[:,:,1])
 d=scene(5877.15,1236.2,24.5,750,current,[*newIds,id_prev])
 rows={}
 for nombre,kw,kg,idx in [('vista','w','h',0),('contacto','u','j',2)]:
  wet=d[kw]>d[kg]+.008
  wc=ndi.label(wet)[1]
  tags=peaks(d,wet,[5877.35,1236.2],10.,1.08)[0][:3]
  slopes=np.hypot(*np.gradient(d[kg],d['step']))
  dist=ndi.distance_transform_edt(~wet)*d['step']
  close=(dist>0)&(dist<2.37)
  slope=np.percentile(slopes[close],[50,95,99,100])
  slip=np.unravel_index((slopes*close).argmax(),wet.shape)
  t,water=[np.vstack([current(i)[j]for i in [*newIds,id_prev,id_next]])for j in [idx,idx+1]]
  g=np.maximum(calc(t,samples),T)
  dep=calc(water,samples)-g;wid=(dep>.008).sum(1)*5.74/288.
  center=dep[:,144]
  salto=abs(np.diff(g[:,144]))
  total=sh.union_all(sh.polygons(water[:,:,::2]))
  pts=sh.get_coordinates(sh.segmentize(total.boundary,.035))
  u,v=station(c,L,pts)
  pts=pts[(u>-.27)&(u<L+.18)]
  h=np.maximum(calc(t,pts),alturas(*pts.T));drop=calc(water,pts)-h
  row=dict(ancho_m=np.percentile(wid,[0,50,100]).tolist(),prof_min_m=float(center.min())if center.min()>-3 else None,cambio_eje_m=float(salto.max()),segmentos=int(wc),picos=tags,talud=slope.tolist(),max_expuesto_m=float(drop.max()),puntos=len(pts))
  rows[nombre]=row
  if verbose:
   print(nombre,'grupo',wc,'picos',tags[:2],'pend',slope.round(3),np.round([d[k][slip]for k in ('x','z')],2))
   print('ancho',np.round(row['ancho_m'],2),'prof',round(center.min(),3),s[center.argmin()].round(2),'salto',round(row['cambio_eje_m'],3),round(s[salto.argmax()],2),'borde',len(pts),round(row['max_expuesto_m'],4),pts[drop.argmax()].round(2))
 return rows
if __name__=='__main__':
 cambiar(bajo)
 t=molde()
 print('trias',[(i,len(u[0]),np.ptp(u[0][:,:,1],axis=1).max())for i,u in t.items()])
 evalK({});evalK(t)
