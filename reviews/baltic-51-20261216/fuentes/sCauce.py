from sTraza import *
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import Delaunay
from scipy.interpolate import LinearNDInterpolator
from functools import lru_cache
def baseY(q):
 x,z=q[...,0],q[...,1]
 return np.maximum(alturas(x,z),calc(np.vstack([prim(i)[0]for i in ribS]),q))
@lru_cache(None)
def radios():
 c,L,left,right,y,anchura=way()
 s=np.linspace(0,L,401);ds=s[1]
 n=eje(c,s);P=c(s)[:,None,None,:]+n[:,None,None,:]*np.array([1.,-1.])[None,:,None,None]*np.linspace(0.,2.15,216)[None,None,:,None]
 G=baseY(P)
 a=np.argmax(np.concatenate([G>y(s)[:,None,None]-.013,np.ones((len(s),2,1),bool)],axis=2),2)/100.-.018
 # Mantener una anchura útil al paso entre los dos grupos de piedras. El cauce progresa hacia el sur.
 old=anchura(s)
 old[:,0]-=.238*np.exp(-((s-9.17)/2.35)**2)
 old[:,1]+=.303*np.exp(-((s-9.68)/2.27)**2)+.252*np.exp(-((s-26.68)/3.52)**2)
 old[:,1]+=.084*np.exp(-((s-3.85)/1.31)**2)
 old[:,0]-=.078*np.exp(-((s-24.)/1.49)**2)
 r=old.copy()
 for _ in range(6):
  r=gaussian_filter1d(np.minimum(r,a),.278/ds,axis=0,mode='nearest')
 for d,target in ((s,[1.459,1.52]),(L-s,[1.276,1.308])):
  r=r+(target-r)*(1.-fade(d/2.1))[:,None]
 return CubicSpline(s,r)
def band(s):
 c,L,p,q,y,r=way()
 g=radios()(s)+.412
 for v,end in ((s,p),(L-s,q)):
  t=fade(v/1.97)[:,None];g=t*g+(1.-t)*lens(end[0]-end[1])*.5
 assert (np.max(g*np.c_[radius(c,s),-radius(c,s)])<.61)
 return g
def agua():
 c,L,p,q,y,r=way()
 bounds=np.r_[0.,9.1,19.5,L]
 out={}
 for i,a,b in zip(IDs,bounds,bounds[1:]):
  s=np.linspace(a,b,int(np.ceil((b-a)/.273))+1)
  g=band(s)
  P=c(s)[:,None,:]+eje(c,s)[:,None,:]*g[:,:,None]*np.array([+1.,-1.])[None,:,None]
  v=np.stack([P[:,:,0],np.broadcast_to(y(s)[:,None],(len(s),2)),P[:,:,1]],axis=-1).reshape(-1,3)
  if a==0.:v[:2]=p
  if b==L:v[-2:]=q
  t=v[gridfaces(len(s),2)]
  u=t-[0.,.07,0.]
  for sel,sign in ((a==0.,-1.),(b==L,+1.)):
   if not sel:continue
   v0=p if sign<0 else q
   vec=np.zeros(3);vec[::2]=c(0. if sign<0 else L,1)*sign*.326
   t0=np.vstack([v0,v0+vec]) if sign>0 else np.vstack([v0+vec,v0])
   u=np.vstack((u,t0[gridfaces(2,2)]-[0.,.07,0.]))
  out[i]=(t,u)
 return out,bounds
def perfiles(q):
 c,L,p,o,y,b=way()
 s,u=station(c,L,q)
 # Comprobar la estación con la proyección sobre las dos tangentes exteriores.
 v=np.minimum(L,np.maximum(0,s))
 offset=q-c(v)
 d=np.sum(offset*c(v,1),axis=1)
 l=v+d
 wn=np.sum(offset*eje(c,v),axis=1)
 rr=radios()(v);a=rr.mean(1)
 g=wn+a-rr[:,0]
 return l,v,g,a,wn
def perfil(q):
 l,s,u,r,wn=perfiles(q)
 c,L,p,o,y,b=way()
 F=baseY(q)
 # Lecho tendido, que recupera el encaje de los puertos originales.
 dry=abs(u)-r;d=np.maximum(dry,0.)
 x,z=q.T
 onda=.014*np.sin(l*1.14+u*.44)+.011*np.cos(l*.56-u*1.05)+.004*np.cos(u*2.39+l*.77)
 profundidad=.315+.024*np.sin(.59*s+1.66)+onda
 # Pequeña cama natural que recibe los cantos del conjunto físico 16832978.
 profundidad-=.184*np.exp(-((l-10.12)/.604)**2-((wn-.554)/.395)**2)
 profundidad-=.061*np.exp(-((l-24.42)/.92)**2-((wn+.03)/1.19)**2)
 # En los extremos la cota original del lecho sigue siendo la referencia.
 playa=.074*(1.-np.exp(-5.71*d))+.091*d+(.014*np.sin(.84*x-.63*z)+.011*np.cos(.66*x+1.6*z)+.014*np.cos(1.01*l-.5*d))*fade(d/.46)
 H=y(s)-profundidad*(1.-np.minimum(1.,abs(u)/r)**2.66)+playa
 for a in (l,L-l):
  k=fade((a-.035)/1.94);h0=y(s)-.386*(1.-np.minimum(1.,abs(u)/r)**2.43)+playa
  H=k*H+(1.-k)*h0
 # Suavizar antes de entrar al terreno de apoyo. No recortar el margen bajo la lámina.
 H=np.minimum(H,F+.62)
 w=fade((d-.246)/.83)
 sob=np.clip(H-F,0.,.42)
 H+=(np.maximum(0.,.036-.62*abs(H-F))-.027*sob)*w
 # La huella se desvanece dentro de la tierra. El último anillo queda oculto.
 k=(1.-fade((d-1.096-.29*np.sin(.69*l+u*.81)-.20*np.cos(.442*l-u*.71))/1.18))*fade((l+.892)/.897)*fade((L-l+.861)/.91)
 H=F-.094+k*(H-F+.094)
 H=np.where((H<F-.012)&(d>.219),F-.092,H)
 return np.maximum(H,F-.099),F,l,s,dry,k
def tile():
 # Evaluar un mallado auxiliar y condensarlo con error acotado en los puntos de muestra.
 x=np.arange(8412.30,8452.15,.095);z=np.arange(7546.33,7577.14,.095)
 X,Z=np.meshgrid(x,z);q=np.c_[X.ravel(),Z.ravel()]
 H,F,l,s,sw,k=perfil(q)
 base=(H>F-.026)&(k>.006)
 assert not any([a.any()for a in [base.reshape(X.shape)[j]for j in [0,-1]]+[base.reshape(X.shape)[:,j] for j in [0,-1]]])
 sel=ndi.binary_dilation(base.reshape(X.shape),iterations=4).ravel()
 return q[sel],H[sel],F[sel],l[sel],sw[sel],X.shape,np.where(sel)[0],base
def reducir():
 q,H,F,l,sw,shape,full,base=tile()
 c,L,p,o,y,b=way()
 ix,iz=np.unravel_index(full,shape)
 on=np.zeros(shape,bool);on.ravel()[full]=True
 margin=(ndi.distance_transform_edt(on).ravel()[full]<=1.)
 use=((ix%5==1)&(iz%5==1))|(margin&((ix+2*iz)%3==0))
 # Mayor resolución junto al agua que en la parte sumergida o en la transición a suelo seco.
 tol=.005+.005*np.minimum(1.,abs(sw)/.69)+.008*fade((sw-.16)/1.01)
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
def recorteT(t):
 # Conservar la grava que no toca el nuevo cauce y encajar el borde del resto por debajo.
 q=t.reshape(-1,3)
 H,F,l,s,sw,k=perfil(q[:,::2])
 L=way()[1]
 peso=fade((l-.027)/.906)*fade((L-l-.088)/1.02)*(1.-fade((sw-.69)/.952))
 nuevo=np.minimum(q[:,1],H-.143)
 v=q.copy();v[:,1]+=peso*(nuevo-q[:,1])
 v=v.reshape(-1,3,3)
 quitar=(peso.reshape(-1,3)>.999).all(axis=1)
 caps=v[~quitar]
 return caps
def formaS():
 cambiar(bajo)
 a,bounds=agua()
 tg,sc=reducir()
 ixs=np.searchsorted(bounds[1:-1],sc)
 partes={}
 for j,i in enumerate(IDs):
  p0=prim(i)
  assert np.max(abs(p0[0]-p0[2]))<.00015
  t=np.vstack([p0[0],tg[ixs==j]])
  partes[i]=(t,a[i][0],t,a[i][1])
 t=recorteT(final(iT)[0])
 partes[iT]=(t,np.empty((0,3,3)),t,np.empty((0,3,3)))
 print('tramos',[(i,list(map(len,u)))for i,u in partes.items()])
 return partes
if __name__=='__main__':formaS()
