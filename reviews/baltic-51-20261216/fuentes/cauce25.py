from rodalmejor import *
from suelo51 import aplicar
from via import calc
rm=r'dz\surfaces\data\roadway\gravel_small_ext.paa'
rw=r'dz\surfaces\data\roadway\water_ext.paa'
flow=r'dz\water\streams\data\streams_flowmap_ca.paa'
fluid=r'dz\water\streams\data\water_streambed.rvmat'
c25=ids25[1:][::-1]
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
 for i,j in ((16828851,s),(16828843,L-s)):
  sel=j<1.38
  other=calc(prim(i)[0],Q[sel])
  previous=np.maximum(F[sel],other)
  at=j[sel];dist=d[sel]
  # El modelo vecino termina antes del vértice siguiente. Solape bajo la rasante compartida.
  seam=y[sel]-.295*(1.-np.minimum(p[sel],1.)**2.1)+np.maximum(dist,0)*.335
  ref=np.where(at<-.15,np.minimum(previous-.032,seam),seam)
  H[sel]=(ref*(1-fade(at/1.26))+H[sel]*fade(at/1.26))-.38*fade((-.14-at)/.52)
  H[sel]+=np.maximum(0.,np.minimum(.18,(np.abs(m[sel])-r0[sel])*.39))*fade((.78-np.abs(at))/.63)
 H-=fade((-s-.28)/.44)+fade((s-L-.27)/.44)
 H-=fade((np.abs(m)-r0-2.27)/.75)
 return s,H,F
def sheet(c,L,r,breaks):
 a=.0
 for i,b in zip(c25,breaks[1:]):
  s=np.linspace(a,b,int(np.ceil((b-a)/.315))+1);T=un(c(s,1));N=cv(T);y=level(s,L)
  v=r(s)+.408
  # Tangentes de la lámina original en los dos empalmes.
  v=v*fade(s/.94)[:,None]+1.625*(1-fade(s/.94))[:,None]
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
 breaks=np.interp(np.arange(8),np.arange(8),np.array([0,5.25,10,16.9,21.5,26.8,31.72,L]))
 water=dict(sheet(c,L,r,breaks))
 x=np.arange(12185.,12222.,spacing);z=np.arange(8149.,8179.,spacing);X,Z=np.meshgrid(x,z);Q=np.c_[X.ravel(),Z.ravel()]
 ss,H,F=bed(c,L,r,Q)
 tris=gridfaces(len(z),len(x))
 # Guardar también un anillo sumergido y el margen enterrado en los extremos secos.
 use=ndi.binary_dilation(((H>F-.085)&(ss>-.79)&(ss<L+.94)).reshape(X.shape),iterations=2)
 assert not any([use[0].any(),use[-1].any(),use[:,0].any(),use[:,-1].any()])
 tris=tris[use.ravel()[tris].any(1)]
 bed3=np.c_[Q[:,0],H,Q[:,1]]
 bed3[~use.ravel(),1]=np.minimum(bed3[~use.ravel(),1],F[~use.ravel()]-.09)
 k=np.searchsorted(breaks[1:-1],ss[tris].mean(1))
 groups={}
 for j,i in enumerate(c25):
  g=bed3[tris[k==j]]
  w=water[i];groups[i]=(g,w,g,w-[0,.07,0.])
 return groups
def result(grp):
 x,z=12203,8163
 d=scene(x,z,38,571,lambda i:grp[i]if i in grp else prim(i),add=c25)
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
  p=sh.get_coordinates(sh.segmentize(ln,.0625));inside=(p[:,1]>8154.02)&((p[:,0]<12213.96)|(p[:,1]>8173.72)&(p[:,0]<12214.16));p=p[inside]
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
  g,w=[np.vstack([v[j]for v in list(grp.values())+[prim(16828843),prim(16828851)]])for j in (k,l)]
  h=np.maximum(calc(g,q),alturas(q[:,:,0],q[:,:,1]))
  y=calc(w,q);dep=y-h;wid=(dep>.008).sum(1)*.03188
  print('width',np.percentile(wid,[0,50,100]).round(3),'depth',dep[:,90].min().round(3),'max dy',abs(np.diff(h[:,90])).max().round(3))
  assert np.min(dep[:,90])>.13
 return d
if __name__=='__main__':
 grp=shell()
 for i,(g,w,*_)in grp.items():print(i,len(g),len(w))
 result(grp)
