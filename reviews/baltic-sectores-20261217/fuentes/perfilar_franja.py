from ribera_costera import *
# Dos triángulos por arista del relieve. Los ejes son este y sur.
GEO=np.int64([[[0,1,-Z,0],[0,1,1,Z+1]], [[-1,0,0,Z],[Z,Z+1,0,Z]], [[0,1,1,Z+1],[Z,Z+1,0,Z]]])
AR=np.array([[0,1],[0,Z],[0,Z+1]])
def funcion(u,x,variar=False):
 t=x['t'];nivel=x['nivel']
 origin=np.unique(np.concatenate([(np.flatnonzero(u)[:,None]-np.unique(k)).ravel()for k in GEO]))
 arista=(origin[:,None,None]+AR).reshape(-1,2)
 adj=(origin[:,None,None,None]+GEO).reshape(-1,2,4)
 ok=u.ravel()[adj].any((1,2))
 arista=arista[ok];adj=adj[ok]
 nv=np.where(u.ravel()[adj],nivel.ravel()[adj],0.);mx=np.amax(nv,(1,2))
 yy=np.where(nv>0,nv,mx[:,None,None])
 assert np.min(np.amin(yy,(1,2))==mx)
 assert np.min(mx)>0.
 a,b=t.ravel()[arista].T
 b0=np.minimum(a,b);b1=np.maximum(a,b)
 T=(b0<mx)&(b1>mx)
 W=np.zeros_like(mx)
 for k in [.65,.70,.80,.85]:W+=((mx==.75)&(b0<k)&(b1>k))
 mira=T|(W>0)
 arista=arista[mira];adj=adj[mira];mx=mx[mira];W=W[mira];T=T[mira]
 # Ordenar los puntos compartidos. Acotar cada cota de agua en sus dos lados.
 grid,coords=np.unique(adj,return_inverse=True)
 coords=coords.reshape(-1,2,4)
 def grad(z):
  p=z[coords]; return p[:,:,[1,3]]-p[:,:,[0,2]]
 mov=u.ravel()[grid]
 y=t.ravel()[grid].astype(float);c=nivel.ravel()[grid]
 assert (c[mov]>0).all()
 lim=np.minimum(.29,.042+.73*np.abs(y-c))
 lo=-lim;hi=lim.copy()
 lo[y<c]=np.maximum(lo[y<c],np.minimum(0.,c[y<c]-.97-y[y<c]))
 hi[y<c]=np.minimum(hi[y<c],np.maximum(0.,np.minimum(.079,c[y<c]-.339-y[y<c])))
 for lev in ([c,1.]if variar else[c,1.,.65,.70,.80,.85]):
  lo=np.where(y>=lev,np.maximum(lo,np.minimum(0.,lev+.015-y)),lo)
  hi=np.where(y<=lev,np.minimum(hi,np.maximum(0.,lev-.015-y)),hi)
 lo[~mov]=0;hi[~mov]=0
 gr=grad(y)
 def unidad(g):
  le=np.sqrt((g*g).sum(2)+1.e-14)
  return g/le[:,:,None],le
 def ang(z):
  q,_=unidad(grad(z));d=np.linalg.norm(q[:,0]-q[:,1],axis=1)
  return np.rad2deg(2*np.arcsin(np.clip(.5*d,0.,1.)))
 ini=ang(y)
 # Los tramos cortos no deben decidir por sí solos. Proteger además la orilla alta y la orilla baja.
 peso=1.55*T+.265*W
 def f(z):
  g=grad(z);n,norma=unidad(g);a=n[:,0]-n[:,1]
  d2=(a*a).sum(1)
  tmp=np.maximum(0.,d2-.16)
  extra=np.maximum(0.,d2-.75)
  paso=np.maximum(0.,d2-np.minimum(3.99999,np.maximum(.35,2.-2*np.cos(np.deg2rad(ini+1.4)))))
  # Penalidad continua con mayor rigidez al apartarse de un tramo suave.
  score=peso*(d2+3.3*tmp**2+11.5*extra**2+92.*paso**2)
  coef=peso*(1.+6.6*tmp+23.*extra+184.*paso)
  v=(a*coef[:,None])[:,None,:]*np.array([[[1.],[-1.]]])
  vec=(v-n*np.sum(v*n,2)[:,:,None])/norma[:,:,None]+.085*(g-gr)
  a=np.stack([-vec[:,:,0],vec[:,:,0],-vec[:,:,1],vec[:,:,1]],axis=-1)
  reg=3.1
  val=.5*(score.sum()+.085*np.sum((g-gr)**2)+reg*np.sum((z-y)**2))
  der=np.bincount(coords.ravel(),weights=a.ravel(),minlength=len(z))+reg*(z-y)
  return val,der
 idx=np.where(lo<hi)[0]
 s=np.clip(np.abs(y-c)+.04,.04,.48)[idx]
 def fun(delta):
  z=y.copy();z[idx]+=delta*s
  v,d=f(z)
  return v,d[idx]*s
 start=np.zeros(len(idx));w0,g=fun(start)
 # Diferencias finitas en una dirección reproducible.
 d=np.random.default_rng(411).normal(size=len(idx))
 actual=(fun(1.e-6*d)[0]-fun(-1.e-6*d)[0])/2.e-6
 assert abs(actual-d@g)<.00015*max(1.,abs(actual)),(actual,d@g)
 res=minimize(fun,start,jac=True,method='L-BFGS-B',bounds=np.stack([lo[idx]/s,hi[idx]/s],1),options={'maxiter':320,'ftol':1.e-12,'maxcor':12})
 print('Función',len(idx),'iteraciones',res.nit,round(w0,1),round(res.fun,1),flush=True)
 assert res.fun<=w0
 final=t.copy()
 dz=res.x*s;dz[abs(dz)<.00045]=0
 final.ravel()[grid[idx]]+=dz
 fin=ang(final.ravel()[grid].astype(float))
 for tag,sel in [('normal',T),('otras',~T)]:
  print(tag,sel.sum(),[(k,int(sum(ini[sel]>k)),int(sum(fin[sel]>k)),int(sum((ini[sel]<=k)&(fin[sel]>k))))for k in [30,45,60,90,120]],round(float(np.max((fin-ini)[sel])),2),round(float((ini-fin)[sel].sum()),2),flush=True)
 return dict(t=final,arista=arista,vecinos=adj,inicial=ini,final=fin,normal=T,nv=mx)
def hacer(raices=False,var=False):
 x=cargar();ok=x['seguro'].copy()
 if not raices:ok&=~x['vegetacion']
 t=x['t']
 p=read(WRK/'candidatos.json')
 nodos=np.array([v['vertices']for v in p if ok.ravel()[v['vertices']].any()]).ravel()
 cerca=np.zeros_like(t,bool);cerca.ravel()[nodos]=True
 mask=ok&ndi.maximum_filter(cerca,5)
 r=funcion(mask,x,var)
 y=r['t']
 assert not ((y!=t)&~mask).any()
 diff=abs(y-t)
 print('Nodos',int((diff>0).sum()),'delta',float(diff.max()),'intervalos',[(lev,int(((y<lev)!=(t<lev)).sum()))for lev in [.65,.70,.75,.80,.85,1.]],flush=True)
 maps={tuple(k):i for i,k in enumerate(r['arista'])}
 total=0;rows=[]
 for v in p:
  b=v['vertices']
  if not ok.ravel()[b].any():continue
  j=maps[tuple(b[:2])]
  assert abs(v['giro']-r['inicial'][j])<.4
  ch=v['giro']-r['final'][j]
  rows.append(dict(xz=v['xz'],k=j,ini=v['giro'],fin=r['final'][j],saliente=v['linea'],delta=ch))
  total+=int(ch>=15)
 for v in sorted(rows,key=lambda a:a['saliente']*a['delta'],reverse=True)[:11]:
  print(np.round(v['xz'],1),round(v['saliente'],2),round(v['ini'],1),round(v['fin'],1))
 print('Variaciones importantes',total,'de',len(rows))
 return x,r,rows
if __name__=='__main__':
 x,r,rows=hacer('raices' in sys.argv,'marea'in sys.argv)
