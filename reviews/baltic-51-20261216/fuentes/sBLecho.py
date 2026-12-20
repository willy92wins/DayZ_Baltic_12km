from sBrazos import *
def local(n,Q):
 c,L,y,r=ruta(n)
 s,u=station(c,L,Q)
 v=np.clip(s,0.,L)
 d=Q-c(v)
 l=v+(d*un(c(v,1))).sum(1)
 off=(d*cv(un(c(v,1)))).sum(1)
 R=r(v)
 rad=R.mean(1)
 trans=off+rad-R[:,0]
 externo=np.maximum(np.maximum(-l,0.),l-L)
 return l,v,trans,rad,off,externo
def perfilb(n,Q):
 c,L,y,r=ruta(n)
 x,z=Q.T
 l,v,u,rad,b,ex=local(n,Q)
 F=floor(n,Q)
 amp=abs(u)-rad;d=np.maximum(0.,amp)
 esp=.291+.032*np.cos(.591*v+.87*u)+.015*np.cos(1.02*v-.71*u)+.016*np.cos(.39*v+.62*u)
 if n=='L':
  esp+=.037
  # El modelo del lado norte presenta un resalte transversal bajo el agua.
  # Subir gradualmente el fondo antes del encuentro y volver a darle profundidad al salir.
  esp-=np.maximum(0.,esp-.148)*np.exp(-((l-(L-2.313))/1.521)**4)
  esp-=np.maximum(0.,esp-.24)*np.exp(-((l-2.446)/.967)**2)
 # La cresta y la llanura de inundación siguen curvas distintas a cada lado.
 lecho=-esp*(1.-np.minimum(1.,abs(u)/rad)**2.63)
 rizo=.031*np.cos(.847*l-.676*b)+.026*np.cos(1.13*z+.687*x)+.011*np.cos(2.483*l+1.706*b)
 seco=.092*(1.-np.exp(-d*4.68))+.165*d+(.054*np.sin(.363*l+1.182*b)+.025*np.sin(1.945*l-.362*b))*d*.58+rizo*fade(d/.64)
 H=y(v)+lecho+seco
 # La grava sube hasta el talud nativo. Evitar el corte vertical al final de las caras.
 w=fade((d-.169)/.54)
 H+=w*(.051*np.exp(-((H-F)/.125)**2))
 length=1.866+.31*np.sin(.713*l+.775*b)+.17*np.cos(1.047*l-.33*b)
 reach=1.-fade((d-length)/1.415)
 sleeve=fade((l+1.45)/1.93)*fade((L-l+1.26)/2.17)
 if n=='Z':
  # No salir de la orilla ni entrar en las celdas reales de turbera o de isla.
  sleeve*=1.-fade((x-1421.60)/.93)
  # Límite local del humedal en Z=1119, al sur del giro. Nunca recortar hacia dentro del agua.
  sleeve*=1.-fade((1119.76-z)/.714)*fade((x-1406.1)/.878)*(1.-fade((x-1413.)/.83))
  sleeve*=1.-fade((x-1418.09)/.82)*fade((z-1124.0)/.91)*(1.-fade((z-1137.)/.93))
 k=reach*sleeve
 H=F-.10+k*(H-F+.10)
 H=np.where((H<F-.012)&(d>.284),F-.081,H)
 return np.maximum(H,F-.106),F,l,amp,k
def suave(n,H,F,l,sw,k,shape,step,q):
 c,L,y,r=ruta(n)
 # El talud interior no sigue normales que se cortan. Su transición se apoya en 
 # la distancia real a la lámina. El perfil en U junto al agua queda fijo.
 length=l.clip(0.,L)
 dd=edt((sw>=0.).reshape(shape))*step
 dist=dd.ravel()-.5*step
 def blur(v,g):return ndi.gaussian_filter(v.reshape(shape),g/step,mode='nearest').ravel()
 h0=y(length)
 soft=blur(h0,.83)
 boundary=fade((l+1.23)/2.1)*fade((L-l+1.38)/2.36)
 level=soft+.073+.165*dist+.021*np.cos(.69*q[:,0]+.85*q[:,1])+.036*np.sin(.797*q[:,0]-.42*q[:,1])
 pool=fade((dist-.112)/.511)
 surf=np.maximum(H,F)
 floor0=pool*np.maximum(surf,level)+(1.-pool)*surf
 env=fade((4.86-dist)/2.48)*boundary
 target=np.maximum(surf,env*floor0+(1.-env)*surf)
 for g in (.851,.675,.47,.283):
  target=np.maximum(surf*.92+.08*target,blur(target,g))*(pool*.93)+target*(1.-pool*.93)
 # Al encajar, dejar desaparecer sólo la parte que esté realmente bajo la superficie nativa.
 reach=(1.-fade((dist-3.57)/1.31))*boundary
 hi=blur(target,.38)+.01
 kdry=fade((dist-.099)/.6)*reach
 result=H+kdry*(hi-H)
 result=np.maximum(H*(1.-pool)+(F-.098)*pool,result)
 if n=='Z':
  guard=defend(1409.,1126.,25.5)
  sh.prepare(guard)
  inside=sh.intersects_xy(guard,q[:,0],q[:,1]).reshape(shape)
  sep=edt(~inside).ravel()*step
  limit=fade((sep-.30)/.785)
  result=(F-.135)+(result-F+.135)*limit
 k=np.maximum(k,kdry)
 return result,k
def malla(n,step=.10):
 x1,x2,z1,z2=dom[n]
 X,Z=np.meshgrid(np.arange(x1,x2,step),np.arange(z1,z2,step))
 q=np.c_[X.ravel(),Z.ravel()]
 H,F,l,sw,k=perfilb(n,q)
 H,k=suave(n,H,F,l,sw,k,X.shape,step,q)
 base=(H>F-.026)&(k>.006)
 assert not any([a.any()for a in [base.reshape(X.shape)[j]for j in [0,-1]]+[base.reshape(X.shape)[:,j] for j in [0,-1]]]),q[base].min(0)
 sel=ndi.binary_dilation(base.reshape(X.shape),iterations=4).ravel()
 return q[sel],H[sel],F[sel],l[sel],sw[sel],X.shape,np.where(sel)[0],base
def simplifica(n):
 q,H,F,l,sw,shape,full,base=malla(n)
 c,L,y,b=ruta(n)
 ix,iz=np.unravel_index(full,shape)
 on=np.zeros(shape,bool);on.ravel()[full]=True
 margin=(ndi.distance_transform_edt(on).ravel()[full]<=1.)
 use=((ix%5==1)&(iz%5==1))|(margin&((ix+2*iz)%3==0))
 # Mayor resolución junto al agua que en la parte sumergida o en la transición a suelo seco.
 tol=.0038+.004*np.minimum(1.,abs(sw)/.69)+.013*fade((sw-.16)/1.01)
 tol+=.034*(H<F-.028)
 for j in range(15):
  i0=np.where(use)[0]
  t=Delaunay(q[i0])
  r=t.find_simplex(q);inside=r>=0
  b0=t.transform[r,:2,:]@(q-t.transform[r,2,:])[:,:,None]
  bary=np.c_[b0[:,:,0],1.-b0.sum(axis=(1,2))]
  idx=i0[t.simplices[r]]
  v=np.sum(bary*H[idx],axis=1)
  err=abs(H-v)/tol
  err=np.where(H<F-.024,(v-F+.023)/.034,err)
  bad=(err>1.)&inside&~use
  use|=~inside & ((H>F-.014)|margin)
  if not bad.any() and inside[base[full]].all():break
  lab=np.flatnonzero(bad)
  pick=lab[np.argsort(-err[lab])]
  _,first=np.unique(r[pick],return_index=True)
  use[pick[first]]=True
  if j==14:print('cola de simplificación',len(lab),np.sum(~inside))
 tops=np.c_[q[:,0],H,q[:,1]]
 it=i0[t.simplices]
 c0=q[it].mean(1)
 use=np.any((H-F)[it]>-.055,1)
 it=it[use]
 # Si un triángulo se salta una concavidad por debajo, sólo vale mientras está oculto.
 maxedge=lens(q[it]-q[np.roll(it,1,1)]).max(1)
 print('triángulos',len(it),'máx',round(maxedge.max(),2),'colas',sum(maxedge>1.3),'p99',round(np.percentile(maxedge,99),3),'error m',np.max(abs((H-v)[H>F-.014])))
 return tops[it],np.mean(l[it],axis=1)
def linea(n):
 c,L,y,r=ruta(n)
 arr=np.array([pose(i)[-1,::2]for i in nuevos[n]])
 sa=local(n,arr)[0];b=np.r_[0.,(sa[1:]+sa[:-1])*.5,L]
 assert np.all(np.diff(b)>1.2)
 res={}
 for i,(l,h)in zip(orillas[n],pairwise(b)):
  s=np.linspace(l,h,int(np.ceil((h-l)/.17))+1)
  g=r(s)+.433
  assert np.max(g*np.c_[radius(c,s),-radius(c,s)])<.80
  pts=c(s)[:,None,:]+cv(un(c(s,1)))[:,None,:]*g[:,:,None]*np.array([1.,-1.])[None,:,None]
  v=np.stack([pts[:,:,0],np.broadcast_to(y(s)[:,None],(len(s),2)),pts[:,:,1]],axis=-1).reshape(-1,3)
  u=v.copy()
  dep=.069*np.ones(len(s))
  if n=='L':
   dep*=fade((s-1.1)/1.95)
   dep+=(.131-.069)*(1.-fade((L-s)/1.50))
   dep-=.033*np.exp(-((s-L+2.023)/1.3)**2)
  else:
   dep+=(.204-.069)*(1.-fade(s/3.13))+(.146-.069)*(1.-fade((L-s)/2.3))
  u[:,1]-=np.repeat(dep,2)
  f=gridfaces(len(s),2)
  t=v[f];u=u[f]
  if h==L:
   # El borde del último par se prolonga por debajo del encuentro.
   edge=np.array([u[-2,2],u[-1,2]])
   p=edge.copy()
   vec=un(c(L,1))*.51
   p[:,::2]+=vec;p[:,1]-=.025
   u=np.vstack((u,np.vstack([edge,p])[gridfaces(2,2)]))
  res[i]=(t.astype('<f4').astype(float),u.astype('<f4').astype(float))
 return res,b
def arma(n):
 water,b=linea(n)
 t,l=simplifica(n)
 t=t.astype('<f4').astype(float)
 guard=defend(1409.,1126.,25.5)if n=='Z'else defend(3159.,4135.,35.)
 sh.prepare(guard)
 far=lens(t[:,:,::2]-np.roll(t[:,:,::2],1,1)).max(1)>1.21
 cross=sh.intersects(guard,sh.polygons(t[:,:,::2]))
 # Sólo descartar caras del borde que caen por debajo del terreno.
 skip=cross|far
 if np.any(skip):
  assert (t[skip,:,1]-floor(n,t[skip,:,::2])).max()<.011
  t=t[~skip];l=l[~skip]
  print('retirados bajo terreno',int(sum(skip)), 'en límite',int(sum(cross)))
 cut=np.searchsorted(b[1:-1],l)
 e=np.empty((0,3,3))
 part={}
 for j,i in enumerate(nuevos[n]):
  g=t[cut==j]
  k=orillas[n][j];w,u=water[k]
  part[i]=(g,e,g,e);part[k]=(e,w,e,u)
 return part
def prueba_rapida(n,parts):
 c,L,y,r=ruta(n)
 s=np.linspace(-.9,L+.81,585)
 rad=np.linspace(-2.87,2.87,295)
 v=c(s)[:,None,:]+cv(un(c(s,1)))[:,None,:]*rad[None,:,None]
 ans={}
 ts=[np.vstack([residual(n,j)]+[p[j]for p in parts.values()])for j in range(4)]
 for idx in (0,2):
  t,w=ts[idx:idx+2]
  f=np.maximum(alturas(v[:,:,0],v[:,:,1]),calc(t,v))
  h=calc(w,v)
  a=h-f;wet=a>.008
  w1=wet.sum(1)*(rad[1]-rad[0])
  central=a[:,len(rad)//2]
  med=np.diff(h[:,len(rad)//2])
  row=np.sum(np.diff(np.c_[np.zeros(len(s)),wet,np.zeros(len(s))],axis=1)>0,1)
  along=c(s)+cv(un(c(s,1)))*(r(s)[:,0]-r(s)[:,1])[:,None]*.5
  c0=calc(w,along)-np.maximum(alturas(*along.T),calc(t,along))
  print(n,idx,'ancho',w1.min().round(3),'en',round(s[w1.argmin()],2),'máx',w1.max().round(3),'cota min',central.min().round(3),'media',c0.min().round(3),'maxmin',a.max(1).min().round(3),'multiples',(row>1).sum(),'salto',max(abs(med)).round(3),'en',s[np.argmax(abs(med))].round(2))
  fn=np.flatnonzero(row!=1)
  if len(fn):print('bifurcación',s[fn[::1+len(fn)//12]].round(2).tolist())
  ans[idx]=[float(w1.min()),float(w1.max()),float(c0.min()),int(np.sum(row!=1)),float(max(abs(med)))]
 return ans
def ejecutar(n,out):
 cambios()
 parts=arma(n)
 print('cap', [len(parts[i][0])for i in nuevos[n]])
 out.mkdir(exist_ok=True,parents=True)
 for i,grp in parts.items():
  f=out/f'{i}.npz'
  if not f.exists():np.savez(f,*grp)
  assert all(np.array_equal(a,b)for a,b in zip(np.load(f).values(),grp))
 prueba_rapida(n,parts)
if __name__=='__main__':
 for n in sys.argv[2:]:ejecutar(n,S/sys.argv[1])
