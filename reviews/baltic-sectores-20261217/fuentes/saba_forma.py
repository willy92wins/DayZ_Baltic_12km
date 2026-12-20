from saba_bajo import *
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.optimize import minimize
def sn(q):return ((np.asarray(q)-[4800,5376])@np.array([[-.6,.8],[.8,.6]])).T
def inv(s,n):return np.stack([4800.-.60*s+.8*n,5376.+.8*s+.6*n],axis=-1)
def mix(a,lo,hi):
 e=np.clip((a-lo)/(hi-lo),0.,1.);return e*e*(3-2*e)
def nivel(q):
 s,n=sn(q);r=mix(s+.28*np.sin(.91*n+.13*s)*np.sin(.41*s),.64,18.3)
 return org[1]-1.182*r
curva=CubicSpline([-38,-25,-19,-10,-4,0,6,11,16.6,22,28,34,41,52],[14.,9.2,6.42,3.8,2.13,.37,-.75,.22,.02,1.96,5.25,8.48,12.36,20.])
ancho=PchipInterpolator([-40,-27,-20,-11,-6,-2,4,10,14,20,28,34,50],[6.,5.76,5.32,5.55,5.17,4.24,3.92,3.2,3.76,4.05,3.72,4.2,4.6])
def smin(u,v,c=1.):
 return np.minimum(u,v)-np.square(np.maximum(c-abs(u-v),0.))/(4*c)
def diseño(q):
 s,n=sn(q);x,z=q.T
 dn=n-curva(s)
 d=abs(dn)/(ancho(s)*(1.+.066*np.sin(.42*s+np.sign(dn)*1.49)))
 # Brazo corto, abierto hacia la madre por el seno de la margen oeste.
 m=((x-4806.3)-.203*(z-5361.4))/(3.85+.08*mix(z,5361.,5367.))
 e=(z-5362.45)/6.34
 l=np.hypot(m,e)
 u=np.minimum(1.7,smin(d,l,0.93))
 ll=mix(d-l,-.41,.43)
 agua=np.maximum(.75,nivel(q))
 prof=.466-.163*ll+.073*np.sin(.391*s+1.6)+.25*mix(s,14.,27.)
 flecha=.042*np.sin(.93*n+.39*s)*np.cos(.74*s)+.015*np.sin(1.11*n-.48*s)
 # Fondo cóncavo redondeado y asimétrico, sin arista central. Empalme con el perfil nativo.
 return agua+prof*(np.minimum(u,1.05)**2.4-1)+np.maximum(u-1.05,0.)*.86+flecha*(1.-mix(u,.5,1.21)),u
def red(x0,x1,z0,z1,step=1.):
 x=np.linspace(x0,x1,round((x1-x0)/step)+1);z=np.linspace(z1,z0,round((z1-z0)/step)+1)
 q=np.array(np.meshgrid(x,z)).reshape(2,-1).T
 ix=np.arange(len(q)).reshape(len(z),-1)[:-1,:-1].ravel()
 it=np.stack([ix[:,None]+m for m in [[0,len(x),len(x)+1],[0,len(x)+1,1]]],1).reshape(-1,3)
 return q,it
def superficie():
 # La lámina alta conserva exactamente su esquina y sus 58 caras. El faldón desaparece bajo la cota baja del mar.
 q,it=red(4782,4812,5364,5400,1.5)
 c=q[it].mean(1);s,n=sn(c)
 it=it[((c[:,0]<4800)|(c[:,1]>5376))&(abs(n)<=10.5)&(s<=21.5)]
 t=np.c_[q[:,0],nivel(q),q[:,1]][it]
 assert abs(geo(t).intersection(geo(prim()[0])).area)<1e-8
 return t
def molde():
 original=np.load(C/'ht.npy');t=original.copy()
 q,it=red(4782,4824,5352,5406,.5)
 s,n=sn(q);de,u=diseño(q);base=suelo(q,t)
 iy=np.flatnonzero((((s>-17.7)&(s<24.)&(abs(n-curva(s))<9.))|((q[:,0]>=4801.5)&(q[:,0]<4815)&(q[:,1]>5353)&(q[:,1]<5368)))&(u<1.53))
 cols,coef=tabla_nodo(q[iy])
 sel1=np.unique(cols);g=divmod(sel1,2048)
 a=np.stack([g[1]*6,N-g[0]*6],-1)
 s0,n0=sn(a);x,z=a.T
 ok=(((s0>=-19)&(s0<=24)&(abs(n0-curva(s0))<8.5))|((x==4806)&(z==5358)))&(x>=4788)&(x<=4812)&(z>=5358)&(z<=5394)
 jj=sel1[ok]
 assert not np.any((campo['apoyos']|campo['navegable']|hum|rv|campo['firme']|campo['tren']).ravel()[jj])
 b=np.zeros((len(cols),len(sel1)))
 b[np.arange(len(cols))[:,None],np.searchsorted(sel1,cols)]=coef
 b=b[:,ok]
 orig=t.ravel()[jj]
 def coste(k):
  resid=base[iy]+b@k-de[iy]
  m=mix(u[iy],1.22,1.62)
  w=(1.-m)*np.where(resid>0.,np.where(u[iy]<1.07,42.,4.),.48)+m*.02
  extra=np.array([.86 if v[1]==5358 else 1. for v in a[ok]])
  return np.sum(w*resid**2)+np.sum(2.4*k*k*extra),2*b.T@(w*resid)+4.8*extra*k
 tar,_=diseño(a[ok])
 lim=[(max(-1.32,-.13-v,ev-v-.93 if ev-v<.87 else -.81),.60) for v,ev in zip(orig,tar)]
 for i,(x0,z0)in enumerate(a[ok]):
  if (x0,z0)==(4812,5376):lim[i]=(-.166,.4)
  if (x0,z0)==(4806,5358):lim[i]=(-.212,.06)
  if (x0,z0)==(4812,5370):lim[i]=(-.36,.3)
  if (x0,z0)==(4788,5388):lim[i]=(-.86,.2)
  if (x0,z0)==(4806,5364):lim[i]=(-.56,.22)
 result=minimize(coste,np.zeros(len(jj)),jac=True,method='L-BFGS-B',bounds=lim,options=dict(ftol=5.e-12,maxiter=300))
 assert result.success, result.message
 t.ravel()[jj]=orig+result.x
 t[celda(4800.,5358.)]=1.882
 t[celda(4806.,5352.)]=1.944
 t[celda(4818.,5358.)]=1.848
 return t
def grava(t):
 q,it=red(4782,4824,5352,5406,1.)
 s,n=sn(q);x,z=q.T;de,u=diseño(q);b=suelo(q,t)
 mask=mix(z,5352.,5355.49)*mix(4824.-x,0.,2.85)*mix(s,-31.2,-26.3)*(1.-mix(s,22.7,30.4))
 mask*=1.-mix(u,1.24,1.77)
 # Hundir el borde bajo tierra sin generar una segunda arista sobre la lámina ni islas de grava en seco.
 level=np.maximum(.82,nivel(q))
 de=smin(de,level+.151+.034*np.sin(x*.88+z*.48)+.018*np.cos(x*1.25-z*.91),.13)
 ajuste=mix(s,-30.,-24.)*mix(2.-s,1.,9.)
 ue=ndi.gaussian_filter(de.reshape(55,43),.73).ravel()
 de+=ajuste*(ue-de-.013)
 # El labio del remanso enlaza con la orilla alta sin una recta en la diagonal de 6 m.
 c=np.array([[4802.1,5365.5],[4802.35,5362.],[4802.23,5359.5],[4802.78,5357.73],[4804.15,5356.29],
   [4805.6,5355.94],[4807.56,5356.74],[4809.5,5359.52],[4811.41,5361.36],[4813.21,5361.49],
   [4815.64,5360.41],[4817.8,5359.7],[4819.37,5358.77],[4820.24,5357.24],[4820.41,5355.2],[4820.07,5353.4],[4819.79,5351.2],[4821.5,5349.2]])
 L=cum(c);cv=CubicSpline(L,c);r=np.linspace(0.,L[-1],3001);pts=cv(r)
 dd,ix=cKDTree(pts).query(q)
 d=np.sign(cruza(cv(r[ix],1),q-pts[ix]))*dd
 rel=mix(5366.6-z,0.,6.)*(1-mix(dd,1.74,4.45))*mix(x,4799.,4802.)
 lateral=1.7-.216*d+.013*d*d
 de=de*(1-rel)+lateral*rel
 mask=np.maximum(mask,rel*mix(4824.-x,0.,2.8)*mix(z,5352.,5354.))
 y=mask*(de-b+.054)-.054
 y[y<.001]=np.minimum(y[y<.001],-.013)
 ids=it[(y[it]>0).any(1)]
 assert not np.any((y>0)&((x<4783)|(x>4823)|(z<=5352)|(z>=5406)))
 return np.c_[x,y+b,z][ids]
def exam(t):
 e=superficie();a=prim()[0];o=grava(t)
 print('caras de agua y grava',len(e),len(o),'tierra',np.sum(t!=np.load(C/'ht.npy')),flush=True)
 g=t-np.load(C/'ht.npy')
 for r,j in zip(*np.nonzero(g)):print(j*6,N-r*6,round(float(t[r,j]),3),round(float(g[r,j]),3))
 # perfil previo disponible en boca1
 capa(a,t,'boca2',o,e,x=4799,z=5380,w=66.,step=.08)
if __name__=='__main__':exam(molde())
