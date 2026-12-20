from codos import *
orig=np.asarray([12192,8154],float)
start=np.array([[12166.771484375,8143.6123046875],[12166.65625,8140.423828125]])
end=np.array([[22.216796875,20.037109375],[21.982421875,16.0478515625]])+orig
def cv(x):return np.stack([-x[...,1],x[...,0]],-1)
def un(x):return x/lens(x)[...,None]
def draw(q):
 t=np.r_[0,np.cumsum(lens(np.diff(q,axis=0)))]
 c=CubicSpline(t,q,bc_type=((1,un(cv(start[1]-start[0]))),(1,un(cv(end[1]-end[0])))))
 r=np.linspace(0,t[-1],2101);a=c(r);u=np.r_[0,np.cumsum(lens(np.diff(a,axis=0)))]
 return CubicSpline(u,a),u[-1]
def radius(c,s):
 v=c(s,1);u=c(s,2)
 return np.sum(u*cv(v),axis=-1)/(lens(v)**3)
def level(j,L):
 return 2.39864349+.00003082*(1.-fade(j/4.44))+.02529937*fade((j-L+15.78)/16.5)/fade(15.78/16.5)
def widths(c,L,s):
 x=c(s);T=un(c(s,1));N=cv(T);y=level(s,L)
 rr=np.linspace(0,4,161)
 avail=[]
 for m in (-1,1):
  Q=x[:,None,:]+N[:,None,:]*(m*rr[None,:,None])
  h=alturas(*Q.transpose(2,0,1))
  r=rr[np.argmax(np.column_stack([h>y[:,None]-.012,np.ones(len(y),bool)]),axis=1).clip(0,len(rr)-1)]
  avail.append(r)
 return np.asarray(avail),y-alturas(*x.T)
def approx():
 return np.vstack([start.mean(0),orig+np.array([[-22.7,-12.1],[-19.45,-11.82],[-16.85,-11.81],[-14.28,-11.35],[-12.54,-9.87],[-11.10,-7.42],[-9.17,-6.09],[-5.90,-5.77],[-2.85,-5.61],[-.76,-4.01],[-.10,-1.95],[0.,0.],[.19,2.38],[1.74,5.02],[4.30,6.18],[9.,6.20],[13.2,5.86],[16.,6.47],[17.71,8.48],[18.,12.12],[18.75,16.19],[20.,17.54]]),end.mean(0)])
import clarabel as cl
def qp(u,F,b,d,A,h):
 from scipy.sparse import csc_matrix as sp
 cfg=cl.DefaultSettings();cfg.verbose=False;cfg.max_iter=140;cfg.max_threads=1
 cfg.tol_gap_abs=1.e-10;cfg.tol_gap_rel=1.e-10
 cfg.tol_feas=1.e-10
 P=sp(np.triu(F.T@F));q=-F.T@b
 Ix=sp(np.vstack([d,A]));z=np.hstack([np.zeros(len(d)),h-A@u])
 sol=cl.DefaultSolver(P,q,Ix,z,[cl.ZeroConeT(len(d)),cl.NonnegativeConeT(A.shape[0])],cfg).solve()
 assert str(sol.status) in ('Solved','AlmostSolved'),sol.status
 return u+np.array(sol.x)

def fitbank(c,L,n=284):
 s=np.linspace(0,L,n);q=c(s);T=un(c(s,1));N=cv(T);y=level(s,L)
 rr=np.linspace(0,4,401)
 r,_=widths(c,L,s)
 ss=s[1]-s[0]
 B=np.eye(n);u=np.diff(B,axis=0)/ss;v=np.diff(u,axis=0)/ss;w=np.diff(v,axis=0)/ss
 e=np.zeros((n,2));e[:,0]=-1;e[:,1]=1
 results=[];ms=[];vs=[];caps=[];dsall=[];eqs=[];rhs=[];aa=[]
 for j,m in enumerate((-1,1)):
  # Keep both banks smooth in world space even on the inside of a bend.
  lim=np.minimum(r[j]-.04,np.where(radius(c,s)*m>0,.78/np.maximum(radius(c,s)*m,.001),5.))
  pref=np.minimum(2.42,1.64+.18*np.sin(.53*s+m*1.17)+.20*np.cos(.26*s-1.10)+.54*np.sin(.162*s)**2)
  # retain first and last stream ports
  lim[0]=min(1.34,lim[0]);lim[-1]=min(1.298,lim[-1])
  pref[-1]=lim[-1];pref[0]=lim[0]
  pref=np.minimum(pref,lim+.3)
  ds=np.zeros_like(s);ds[0]=lim[0];ds[-1]=lim[-1]
  mat=[];vec=[]
  for k,o in [(1,B),(.55,u)]:
   mat.append(k*o);vec.append((pref if o is B else np.zeros(len(o)))*k)
  for a,h in [(3.1,v),(5.5,w)]:
   for b in range(2):
    mat.append(a*h*(N[:,b]*m));vec.append(-h@q[:,b]*a)
  F=np.vstack(mat);A=np.vstack([B,-B,u,-u]);b=np.r_[lim,np.full(n,.45),np.full(2*(n-1),.6)]
  ms.append(F);vs.append(np.hstack(vec)-F@ds);caps.append(lim);dsall.append(ds);eqs.append(B[[0,-1]]);aa.append(A);rhs.append(b)
 from scipy.linalg import block_diag
 cap=np.asarray(caps)
 limit=np.minimum(1.68+.74*fade(s/4.75),cap.sum(0)-.02)
 print('rad',round(float(1./np.max(abs(radius(c,s)))),2),'lim',round(float(np.min(limit[s>5.6])),2),'largo',round(float(L),2))
 assert np.min(limit[s>5.6])>2.25
 res=qp(np.hstack(dsall),block_diag(*ms),np.hstack(vs),block_diag(*eqs),np.vstack([block_diag(*aa),np.hstack([-B,-B])]),np.hstack(rhs+[-limit]))
 return s,res.reshape(2,-1)
def series():
 from suelo51 import aplicar
 aplicar()
 c,L=draw(approx());s,r=fitbank(c,L)
 def ribs(s0):
  return np.stack([np.interp(s0,s,a)for a in r],axis=-1)
 return c,L,ribs

from suelo51 import aplicar
from via import calc
rm=r'dz\surfaces\data\roadway\gravel_small_ext.paa'
rw=r'dz\surfaces\data\roadway\water_ext.paa'
flow=r'dz\water\streams\data\streams_flowmap_ca.paa'
fluid=r'dz\water\streams\data\water_streambed.rvmat'
c25=list(range(16828856,16828843,-1))
_p=prim
def prim(i):
 if i==16828857:return geom(i,odol(i))
 return _p(i)
def gridfaces(nz,nx):
 u=np.arange(nz*nx).reshape(nz,nx)
 a=u[:-1,:-1].ravel()
 return np.stack((np.c_[a,a+1,a+nx],np.c_[a+nx,a+1,a+nx+1]),axis=1).reshape(-1,3)
def station(c,L,P):
 v=np.linspace(-.75,L+.95,841);tr=cKDTree(c(v));s=v[tr.query(P)[1]]
 for _ in range(3):s=np.clip(s+np.sum((P-c(s))*c(s,1),axis=-1),-.8,L+.98)
 return s,np.sum((P-c(s))*cv(un(c(s,1))),axis=-1)
def line(c,L,r,s):
 n=cv(un(c(s,1)))
 V=r(s)
 cross,across=V.T
 return c(s)+n*((across-cross)*.5)[:,None],(across+cross)*.5
def bed(c,L,r,Q):
 s,u=station(c,L,Q)
 x,z=Q.T;y=level(s.clip(0,L),L)
 F=alturas(x,z);s0=s.clip(0,L)
 u_=r(s0);r0=u_.mean(1);m=u-u_[:,1]+r0
 # Perfil de artesa con asimetrías de erosión, nunca dos planos confluyendo en el eje.
 p=np.abs(m)/r0
 depth=.263+.026*np.cos(.36*s+.24)+.013*np.sin(1.43*s-.41)+.016*np.cos(1.38*s+.96*m)
 wetted=y-depth*(1.-np.minimum(p,1.)**2.10)
 d=(p-1)*r0
 a=.042*np.sin(.85*x+.55*z)+.039*np.cos(.87*z-.41*x)+.017*np.sin(2.4*x+1.6*z)
 v=np.maximum(d,0.)
 slope=.325+a+.034*np.cos(s*.46)
 dry=y+slope*v-.040*v*v+a*fade(v/.62)
 H=np.where(d<=0,wetted,dry)
 # Redondear el hombro al empalmar con el terreno y enterrar todo el perímetro sobrante.
 H-=fade((v-1.10-.17*np.cos(.75*s)+.17*np.sin(.91*z))/1.85)*1.32
 for i,j in ((16828857,s),(16828843,L-s)):
  sel=j<1.38
  other=calc(prim(i)[0],Q[sel])
  previous=np.maximum(F[sel],other)
  at=j[sel];dist=d[sel]
  # El modelo vecino termina antes del vértice siguiente. Solape bajo la rasante compartida.
  base=np.where(i==16828857,.438,.399)
  seam=y[sel]-base*(1.-np.minimum(p[sel],1.)**2.1)+np.maximum(dist,0)*.335
  ref=np.where(at<-.15,np.minimum(previous-.032,seam),seam)
  H[sel]=(ref*(1-fade(at/2.04))+H[sel]*fade(at/2.04))-.38*fade((-.14-at)/.52)
  H[sel]+=np.maximum(0.,np.minimum(.18,(np.abs(m[sel])-r0[sel])*.39))*fade((.78-np.abs(at))/.63)
 H-=fade((-s-.28)/.44)+fade((s-L-.27)/.44)
 H-=fade((np.abs(m)-r0-2.27)/.75)
 # El ajuste termina en el primer pie seco. La proyección aproximada puede salir del abanico normal
 # lejos de la ribera, por lo que también imponemos una distancia euclídea al eje.
 gap=lens(Q-c(s))
 H-=.06*fade((p-1.6)/1.8)
 H=np.minimum(H,y+.225+.066*np.sin(.57*s+.43*u))
 H=np.where(gap>np.abs(u)+.54,F-.084,H)
 H=np.minimum(H,F+.54)
 H-=fade((gap-3.75)/.8)*.72
 H=np.maximum(H,F-.071)
 return s,H,F
def sheet(c,L,r,breaks):
 a=.0
 for i,b in zip(c25,breaks[1:]):
  s=np.linspace(a,b,int(np.ceil((b-a)/.315))+1);T=un(c(s,1));N=cv(T);y=level(s,L)
  v=r(s)+.408
  # Tangentes de la lámina original en los dos empalmes.
  v=v*fade(s/1.53)[:,None]+lens(start[0]-start[1])*.5*(1-fade(s/1.53))[:,None]
  v=v*fade((L-s)/1.04)[:,None]+lens(end[1]-end[0])*.5*(1-fade((L-s)/1.04))[:,None]
  assert np.all(v*np.c_[-radius(c,s),radius(c,s)]<.92)
  P=c(s)[:,None,:]+N[:,None,:]*v[:,::-1,None]*np.array([1.,-1.])[None,:,None]
  if a==0:P[0]=start
  if b==L:P[-1]=end
  pts=np.stack([P[:,:,0],np.broadcast_to(y[:,None],(len(s),2)),P[:,:,1]],axis=-1).reshape(-1,3)
  tris=gridfaces(len(s),2)
  yield i,pts[tris]
  a=b
def shell(spacing=.331):
 aplicar();c,L,r=series()
 breaks=np.r_[0,8.52,12.69,17.90,23.,28.10,L-34.8,L-29.55,L-24.8,L-17.9,L-13.3,L-8.,L-3.08,L]
 water=dict(sheet(c,L,r,breaks))
 x=np.arange(12160.,12222.,spacing);z=np.arange(8134.,8179.,spacing);X,Z=np.meshgrid(x,z);Q=np.c_[X.ravel(),Z.ravel()]
 ss,H,F=bed(c,L,r,Q)
 tris=gridfaces(len(z),len(x))
 # Guardar también un anillo sumergido y el margen enterrado en los extremos secos.
 use=ndi.binary_dilation(((H>F-.054)&(ss>-.79)&(ss<L+.94)).reshape(X.shape),iterations=2)
 assert not any([use[0].any(),use[-1].any(),use[:,0].any(),use[:,-1].any()])
 tris=tris[use.ravel()[tris].any(1)]
 bed3=np.c_[Q[:,0],H,Q[:,1]]
 bed3[~use.ravel(),1]=np.minimum(bed3[~use.ravel(),1],F[~use.ravel()]-.09)
 k=np.searchsorted(breaks[1:-1],ss[tris].mean(1))
 groups={}
 for j,i in enumerate(c25):
  g=bed3[tris[k==j]]
  w=water[i];groups[i]=(g,w,g,w-[0,.07,0.])
 assert max(np.max(np.ptp(v[0][:,:,1],axis=1))for v in groups.values())<.59
 return groups
def result(grp):
 x,z=12199,8158
 d=scene(x,z,60,751,lambda i:grp[i]if i in grp else prim(i),add=c25)
 wet=d['w']>d['h']+.008
 physical=d['u']>d['j']+.008
 n=d['step']
 print('wet',ndi.label(wet)[1],ndi.label(physical)[1],(wet.sum()*n*n).round(2))
 print('angles',peaks(d,wet,[12204,8164],13.45)[0])
 t=np.vstack([q[1] for q in grp.values()])
 wet0=sh.union_all(sh.polygons(t[:,:,::2]))
 # Borde de la pieza de agua completo por debajo de la orilla salvo empalmes.
 lines=sh.get_parts(wet0.boundary);ar=[]
 for ln in lines:
  p=sh.get_coordinates(sh.segmentize(ln,.0625));inside=(p[:,0]>12166.86)&((p[:,0]<12213.96)|(p[:,1]>8173.72)&(p[:,0]<12214.16));p=p[inside]
  if not len(p):continue
  t1=np.vstack([q[0]for q in grp.values()]+[prim(16828843)[0]])
  H=np.maximum(alturas(*p.T),calc(t1,p))
  W=calc(t,p)
  ar.extend(np.c_[p,W-H])
 bad=np.stack(ar);bad=bad[bad[:,2]>-.01]
 print('bordes',len(ar),len(bad),bad[::1+len(bad)//6].round(3))
 c,L,r=series();s=np.linspace(.05,L-.08,421);p,b=line(c,L,r,s);N=cv(un(c(s,1)))
 q=p[:,None,:]+N[:,None,:]*np.linspace(-2.87,2.87,181)[None,:,None]
 for k,l in [(0,1),(2,3)]:
  g,w=[np.vstack([v[j]for v in list(grp.values())+[prim(16828843),prim(16828857)]])for j in (k,l)]
  h=np.maximum(calc(g,q),alturas(q[:,:,0],q[:,:,1]))
  y=calc(w,q);dep=y-h;wid=(dep>.008).sum(1)*.03188
  print('width',np.percentile(wid,[0,50,100]).round(3),'depth',dep[:,90].min().round(3),'max dy',abs(np.diff(h[:,90])).max().round(3))
  print('extremos',dep[:4,90].round(2),dep[-4:,90].round(2))
 return d
if __name__=='__main__':
 grp=shell()
 for i,(g,w,*_)in grp.items():print(i,len(g),len(w))
 result(grp)
