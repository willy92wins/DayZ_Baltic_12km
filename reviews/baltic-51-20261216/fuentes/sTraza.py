from origenS import *
from krR5 import curva,cv,un,station,gridfaces,radius
from scipy.interpolate import PchipInterpolator,CubicSpline
def hilo():
 return np.asarray(read(w/'reviews/baltic-cruces-20261214/evidencia/hilo.json')['coordenadas'])
IDs=ribS[1:4]
@lru_cache(1)
def way():
 left=ports(IDs[0])[0][::-1]
 right=ports(IDs[2])[1][::-1]
 loc=np.array([[-14.,.055],[-12.,.011],[-9.82,-.24],[-6.34,-.589],[-3.72,-.505],[-.89,-.29],[1.68,-.10],[4.5,-.106],[6.62,.095],[8.65,1.053],[10.78,2.77],[12.68,4.59]])
 c,L=curva(left[:,::2],right[:,::2],rev(loc))
 s0=station(c,L,rev(loc))[0]
 s=np.r_[0.,s0,L]
 y=PchipInterpolator(s,np.array([left[0,1],3.081,3.08,3.078,3.075,3.072,3.067,3.061,3.053,3.048,3.043,3.039,3.034,right[0,1]]))
 width=PchipInterpolator(s,np.array([[1.418,1.52],[1.31,1.35],[1.26,1.19],[1.32,1.06],[1.59,1.12],[1.25,1.055],[1.,1.21],[1.14,1.31],[1.25,1.49],[1.32,1.61],[1.45,1.43],[1.39,1.32],[1.27,1.19],[1.13,1.16]]))
 return c,L,left,right,y,width
def eje(c,s):return cv(un(c(s,1)))
if __name__=='__main__':
 cambiar(bajo)
 c,L,left,right,y,width=way()
 print('longitud',L,'puntos',left,right)
 s=np.linspace(0,L,33);q=np.linspace(0.,2.8,281)
 F=c(s);T=eje(c,s);P=F[:,None,None,:]+T[:,None,None,:]*np.array([1.,-1.])[None,:,None,None]*q[None,None,:,None]
 h=alturas(P[...,0],P[...,1])
 t=np.vstack([prim(i)[0]for i in ribS])
 G=np.maximum(h,calc(t,P))
 p=np.vstack([u[0]for u in [final(iT)]])
 H=np.maximum(G,calc(p,P))
 def anch(G):return np.argmax(np.concatenate([G>y(s)[:,None,None]-.012,np.ones((len(s),2,1),bool)],axis=2),2)/100.
 hway=hilo();h0,h1=station(c,L,hway)
 print('s  a  b    curvatura   capacidad   actual    objetivo   prof_centro   hilo')
 for j,u in enumerate(s):
  ix=np.flatnonzero(abs(h0-u)<.56)
  print(f'{u:4.1f}',*( (F[j]-Piv)@Rho).round(2),radius(c,s)[j].round(2),anch(G)[j],anch(H)[j],width(s)[j].round(2),round(y(u)-G[j,0,0],2),[round(float(np.min(h1[ix])),2),round(float(np.max(h1[ix])),2)]if len(ix)else '')
 for j,i in enumerate((ribS[0],ribS[-1])):
  g,v,r,u=prim(i)
  p=(left,right)[j]
  a0=eje(c,np.atleast_1d([0.,L][j]))[0]
  P=p.mean(0)[::2]+np.linspace(-2.,2.,17)[:,None]*a0
  W=calc(np.vstack([prim(i)[1]for i in ribS]),P)
  N=calc(np.vstack([prim(i)[3]for i in ribS]),P)
  print('port heights',i,np.round(np.maximum(calc(np.vstack((t,final(iT)[0])),P),alturas(*P.T)),3))
  print('control',W.round(2),N.round(2))
 print('Y J',[(i,prim(i)[1][:,:,1].max(),prim(i)[3][:,:,1].max())for i in ribS])
 print('profundidades de contacto en juntas',np.round(np.array([calc(np.vstack([prim(i)[3]for i in ribS]),v[:,::2])for v in [left,right]]),3))
