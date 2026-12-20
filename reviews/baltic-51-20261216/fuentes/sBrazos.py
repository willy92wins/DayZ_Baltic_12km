from sViejo import *
from curso25 import qp,fade
from scipy.linalg import block_diag
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import Delaunay
from scipy.interpolate import LinearNDInterpolator
from sAguas import sCrudo
cambiados={'L':[(3150,4128,7.23),(3162,4128,7.54),(3156,4140,7.53),(3168,4140,7.22),(3168,4152,7.34)],
'Z':[(1410,1128,3.17)]}
dom={'L':(3138.,3181.,4111.,4166.),'Z':(1391.,1428.,1102.,1148.)}
def cambios():
 cambiar(bajo)
 for n,p in cambiados.items():
  for x,z,h in p:ground[2047-z//6,x//6]=h
@lru_cache(None)
def conserva(i):
 if i!=16830688:return todo(i)
 g,w,r,u=todo(i);st=[t for t in separa(r)if len(t)not in (700,453)]
 assert len(st)==4 and len(g)==len(r)==3543
 return np.vstack(st),w,np.vstack(st),u
@lru_cache(None)
def residual(n,j):return np.vstack([conserva(i)[j]for i in otros[n]])
def floor(n,Q,j=0):
 return np.maximum(alturas(Q[...,0],Q[...,1]),calc(residual(n,j),Q))
def puntos(n):
 t=np.array(pts0[n])
 if n=='L':
  t[:,:2]=[[3144.06,4118.77],[3144.84,4120.97],[3147.34,4122.26],[3151.59,4122.5],[3154.62,4124.16],[3155.63,4127.97],[3156.7,4132.13],[3160.41,4135.41],[3162.06,4139.74],[3163.63,4144.09],[3167.67,4145.82],[3172.1,4147.1],[3173.89,4149.54],[3174.,4152.]]
  t[:,2]=[6.935,6.952,6.955,6.957,6.962,6.966,6.967,6.976,6.979,6.99,6.996,7.004,7.013,7.017]
  t[:3,3:]=[[1.54,1.22],[1.68,.78],[1.61,1.0]]
  t[3:,3:]+=.025
  t[-1,3:]=[1.39,1.14]
  t=np.vstack([t,[3173.89,4156.,6.94,1.23,1.48],[3174.03,4160.43,6.94,1.46,1.48]])
  t[:,2]=np.linspace(6.943,6.938,len(t))
  t[3:12,3:]=[[1.24,1.29],[1.51,1.55],[1.02,1.21],[1.31,1.24],[1.28,1.57],[1.30,1.18],[1.39,1.57],[1.47,1.42],[1.27,1.35]]
 else:
  t[:,:2]=[[1398.66,1110.01],[1401.71,1110.37],[1403.68,1112.85],[1404.08,1116.67],[1405.19,1120.35],[1409.26,1121.97],[1413.13,1122.28],[1415.5,1124.51],[1415.86,1128.26],[1415.55,1132.25],[1415.83,1136.32],[1416.94,1139.46],[1421.06,1140.24]]
  t[:,2]=[2.023,2.035,2.058,2.145,2.326,2.502,2.674,2.792,2.951,3.051,3.131,3.157,3.164]
  t[:,3:]=[[1.76,1.75],[1.17,1.29],[1.19,1.43],[1.04,1.28],[1.48,1.04],[1.17,1.29],[1.25,1.56],[1.13,1.42],[1.32,1.01],[1.61,1.31],[1.25,1.20],[1.60,1.12],[1.52,1.51]]
  t[-1,3:]=[1.46,1.52]
 return t
def traza(n):
 t=puntos(n)
 pts=t[:,:2];h=t[:,2];w=t[:,3:]
 dirs=[[0.,1.],[0.,1.]]if n=='L'else [[1.,0.],[1.,-.163]]
 s=np.r_[0,np.cumsum(lens(np.diff(pts,axis=0)))]
 c=CubicSpline(s,pts,bc_type=((1,un(np.array(dirs[0]))),(1,un(np.array(dirs[1])))))
 # Redondear el cambio de curvatura en los puntos de paso sin rectificar los meandros.
 v=np.linspace(-3.,s[-1]+3.,4601)
 x=c(v.clip(0.,s[-1]))+(v-v.clip(0.,s[-1]))[:,None]*c(v.clip(0.,s[-1]),1)
 b=gaussian_filter1d(x,.685/(v[1]-v[0]),axis=0,mode='nearest')
 u=np.linspace(0.,s[-1],2101)
 a=CubicSpline(v,b)(u)
 r=np.r_[0,np.cumsum(lens(np.diff(a,axis=0)))]
 # Las alturas y anchuras quedan ligadas a la nueva progresiva.
 new=np.interp(s,u,r)
 return CubicSpline(r,a),r[-1],PchipInterpolator(new,h),PchipInterpolator(new,w)
def limites1(n,s,c,r,y):
 C=c(s);T=un(c(s,1));N=cv(T)
 u=np.linspace(0.,2.85,286)
 Q=C[:,None,None,:]+N[:,None,None,:]*np.array([1.,-1.])[None,:,None,None]*u[None,None,:,None]
 G=floor(n,Q);B=alturas(Q[...,0],Q[...,1])
 def distg(g,offset):
  return np.argmax(np.concatenate([g>y(s)[:,None,None]-offset,np.ones((len(s),2,1),bool)],axis=2),2)/100.-.018
 return distg(G,.009),distg(B,.009),y(s)-G[:,0,0]
def informe(n):
 c,L,y,r=traza(n);s=np.linspace(0,L,311)
 a,b,h=limites1(n,s,c,r,y);ang=radius(c,s)
 print(n,L,'min G ancho',a.sum(1).min(),'T',b.sum(1).min(),'min lado',a.min(),'prof min',h.min(),'k',np.max(abs(ang)))
 idx=np.unique([np.argmin(g)for g in (h,*a.T,a.sum(1),*b.T,b.sum(1),-abs(ang))])
 for j in idx:
  print('%.2f'%s[j],c(s)[j].round(2),r(s)[j].round(2),a[j].round(2),'T',b[j].round(2),round(h[j],2),round(ang[j],3))
 print('rangos más estrechos',[(float(s[i].round(1)),a[i].round(1).tolist(),round(h[i],2))for i in range(0,len(s),10)if (a[i]<1.).any() or h[i]<.3])
def ancho(n,c,L,y,r):
 k=int(np.ceil(L/.226));s=np.linspace(0.,L,k)
 C=c(s);T=un(c(s,1));N=cv(T)
 a,_,h=limites1(n,s,c,r,y)
 curv=radius(c,s)
 b=np.minimum(a,np.minimum(1.96,.795/np.maximum(np.c_[curv,-curv],.001)-.326))
 assert b.min()>.36,(n,b.min(),s[np.argmin(b.min(1))])
 B=np.eye(k);d=s[1]-s[0]
 D1=np.diff(B,axis=0)/d;D2=np.diff(D1,axis=0)/d;D3=np.diff(D2,axis=0)/d
 mat=[];vec=[]
 for j,sig in enumerate([1.,-1.]):
  A=N*sig
  mats=[B,.51*D1];vs=[r(s)[:,j],np.zeros(k-1)]
  for f,op in [(1.74,D2),(1.4,D3)]:
   for q in range(2):
    mats.append(f*op*A[:,q]);vs.append(-f*op@C[:,q])
  mat.append(np.vstack(mats));vec.append(np.hstack(vs))
 lo=np.minimum(2.25,b.sum(1)-.048)
 I=np.eye(2*k);V=block_diag(D1,D1)
 A=np.vstack([I,-I,V,-V,np.hstack([-B,-B])])
 rhs=np.r_[b.T.ravel(),-np.minimum(.78,b.T.ravel()-.015),np.full(4*(k-1),.464),-lo]
 z=qp(np.zeros(k*2),block_diag(*mat),np.hstack(vec),np.zeros((0,k*2)),A,rhs)
 return CubicSpline(s,z.reshape(2,-1).T)
@lru_cache(None)
def ruta(n):
 c,L,y,r=traza(n)
 return c,L,y,ancho(n,c,L,y,r)
if __name__=='__main__':
 cambios()
 for n in sys.argv[1:]:
  informe(n)
  c,L,y,r=ruta(n);a=r(np.linspace(0.,L,101))
  print('anchuras',a.min(),a.sum(1).min(),a.sum(1).max())
