from sMargen import *
from sBTaller import cambios
from scipy.spatial import Delaunay
from scipy.ndimage import gaussian_filter as blur
from curso25 import fade
centro={'MGC':(11132.5,8726.5,19.),'TIa':(11279.,6562.,25.),'TIb':(11269.,6546.,21.),'TC':(11296.,6584.,28.),'TO':(10103.,8472.,22.),'VC':(5111.5,5814.,17.),'T102':(11296.,6595.,17.),'SABA':(5973.,4486.,19.)}
zonas.update(centro)
@lru_cache(None)
def antes(n,step=.063,func=prev):
 x,z,L=centro[n];nn=int(np.ceil(L/step/2))*2+1
 d=scene(x,z,L,nn,func,con_base(x,z,L*.5+.32))
 d.update(centro=[x,z],L=L)
 guard=defend(x,z,L*.76)
 d.update(guard=guard)
 return d
def infil(k,radius=None):
 x0,z0,L=centro[k]
 a=parts0()
 if k=='TIa':pat=[f'TI_{i}'for i in [0,1,4,5,6]]
 elif k=='TIb':pat=['TI_2','TI_3']
 elif k=='TO':pat=['TO_0','TO_1']
 elif k=='MGC':pat=['MGC_3']
 elif k=='TC':pat=['TC_'+str(j) for j in range(4)]
 else:pat=[n for n in a if n.startswith(k+'_')]
 if not pat:return np.empty((0,3,3))
 return np.vstack([clipped(a[n],x0,z0,L*.5)for n in pat])
def estado(d):
 X,Z,W,G,J,U,T=[d[k]for k in ('x','z','w','h','j','u','t')]
 wet=W>G+.008;real=U>J+.008;step=d['step']
 l=edt(~wet,return_distances=False,return_indices=True)
 lv=blur(W[tuple(l)],.117/step)
 sd=(edt(wet)-edt(~wet))*step-np.where(wet,1.,-1.)*step*.5
 sat=np.minimum(G,J)
 return X,Z,W,G,J,U,T,wet,real,step,lv,sd,sat
def simplificaP(d,H):
 X,Z,W,G,J,U,T,wet,real,step,lv,sd,sat=estado(d)
 global_guard=d['guard']
 mask=np.full_like(X,16.)
 if not global_guard.is_empty:
  sh.prepare(global_guard)
  inside=sh.intersects_xy(global_guard,X,Z)
  if inside.any():mask=edt(~inside)*step
 sleeve=fade((mask-.284)/.61)
 H=sat-.075+np.maximum(0.,H-sat+.075)*sleeve
 F=sat.ravel();H=H.ravel()
 # Preservar el empalme cerca de la lámina con más resolución que en seco.
 shape=X.shape
 base=(H>F-.016).reshape(shape)
 assert not any([a.any()for a in [base[j]for j in [0,-1]]+[base[:,j] for j in [0,-1]]])
 sel=ndi.binary_dilation(base,iterations=4)
 full=np.flatnonzero(sel.ravel())
 i,j=np.where(sel);sw=-sd[i,j]
 base=base.ravel();F=F[full];H=H[full];q=np.c_[X.ravel()[full],Z.ravel()[full]]
 ix,iz=np.unravel_index(full,shape)
 on=np.zeros(shape,bool);on.ravel()[full]=True
 margin=(ndi.distance_transform_edt(on).ravel()[full]<=1.)
 use=((ix%5==1)&(iz%5==1))|(margin&((ix+2*iz)%3==0))
 # Mayor resolución junto al agua que en la parte sumergida o en la transición a suelo seco.
 tol=.004+.005*np.minimum(1.,abs(sw)/.69)+.013*fade((sw-.16)/1.01)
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

 return tops[it[maxedge<1.38]].astype('<f4').astype(float)
def cierra(d):
 X,Z,W,G,J,U,T,wet,real,step,lv,sd,F=estado(d)
 t=infil('MGC')
 baseline=np.maximum(mas(d,t),F)
 a=Z-8729.987+.049*(X-11124.)+.048*np.cos(.87*X)
 b=X-11132.845-(8727.-Z)*.552+.125*np.sin(Z*.83)
 dx=np.logaddexp(a/.977,b/1.065)*.995
 H=2.17+.215*np.tanh(dx/1.26)+.015*dx
 H=np.minimum(H,lv+.29)
 H+=.026*fade((dx-.33)/.85)*np.cos(1.11*X+Z*.714)
 H=np.maximum(H,baseline)
 # La apertura principal continúa por el sureste. La lengua lateral termina sobre una playa de limo.
 m=fade((X-11124.9)/2.62)*fade((8732.47-Z)/1.53)*fade((Z-8722.6)/2.07)*fade((11138.68-X)/1.63)
 fr=F-.077
 H=np.where(H>F-.015,H,fr)
 H=np.maximum(fr+(H-fr)*m,np.where(baseline>F+.001,baseline,fr))
 return H
def comprobar(n,t,st=.037):
 d=antes(n,st)
 X,Z,W,G,J,U,T,wet,real,step,lv,sd,F=estado(d)
 g=mas(d,t);v=np.maximum(g,G)
 assert not sh.intersects(d['guard'],sh.polygons(t[:,:,::2])).any()
 s0=np.hypot(*np.gradient(G,step));s1=np.hypot(*np.gradient(v,step))
 ok=(g>G+.003)&(s1>s0+.01)
 k=np.unravel_index(np.argmax(s1*ok),g.shape)
 print(n,len(t), 'pend',round(float((s1*ok).max()),3),X[k].round(2),Z[k].round(2),'realce',round((v-G).max(),3))
 for name,w,o in [('vista',W,G),('físico',U,J)]:
  a=w>o+.008;b=w>np.maximum(o,g)+.008
  diff=(a!=b)
  W1=edt(a)*step;W2=edt(b)*step
  hist=[]
  for x,y in [(0.,0.),(.42,.3),(.77,.54),(1.10,.83)]:
   pre,N0=ndi.label(W1>x);post,N1=ndi.label(W2>y)
   for j in np.unique(pre[diff])if x==0. else range(1,N0+1):
    if j==0:continue
    ix=pre==j
    if ix.sum()*step*step<.3:continue
    hits=np.bincount(post[ix])[1:]
    hist.append([x,int((hits*step*step>.18).sum()),round(float(hits.max(initial=0)/ix.sum()),3)])
  print(name,'m2',round(diff.sum()*step**2,2),'cambios',[(i,q,r)for i,q,r in hist if q!=1 or r<.6])
  angs=[]
  for m in (a,b):
   amp=contours(d,m,1.08)
   amp=amp[lens(amp[:,:2]-d['centro'])<d['L']*.415]
   current=[]
   while len(amp)and len(current)<4:
    uk=amp[np.argmax(amp[:,2])]
    current.append(uk.round(1).tolist())
    amp=amp[lens(amp[:,:2]-uk[:2])>2.2]
   angs.append(current)
  if name=='vista':print(*angs)
def genera(n,path):
 d=antes(n,.1015)
 if n=='MGC':H=cierra(d)
 else:raise KeyError(n)
 t=simplificaP(d,H)
 comprobar(n,t)
 path.mkdir(exist_ok=True,parents=True)
 file=path/(n+'.npy')
 if not file.exists():np.save(file,t)
 assert np.array_equal(np.load(file),t)
if __name__=='__main__':
 cambios()
 for n in sys.argv[2:]:genera(n,S/sys.argv[1])
