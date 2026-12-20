from abajoQ import *
from curso25 import cv,un,station,gridfaces,CubicSpline,radius
newIds=(16828860,16828859,16828858,16828857)
baseX=np.array([12162.,8139.])
P25=D/'P25f'
Q25=D/'Q25f'
@lru_cache(None)
def antiguo(i):return geom(i,odol(i))if i>=16828857 else compiled(i)
def cierre(i,j,l=1):
 a,b=[q[l].reshape(-1,3)for q in (antiguo(i),antiguo(j))]
 d=cKDTree(b).query(a)[0]
 k=np.unique(a[d<.00013],axis=0)
 return k[np.argsort(-k[:,2])]
def ports():
 for l in [1,3]:
  print('Lam',l)
  for i in [16828861,*newIds]:
   t=antiguo(i)[l]
   p=cierre(i,i-1,l);print(i,np.min(t[:,:,1]),np.max(t[:,:,1]),np.round(p[:3],5).tolist())
 print('malla',[(i,xyz(odol(i).model_info.bounding_center),pose(i)[3])for i in newIds])
 print('c25ls',c25)
def cambiar(nodos):
 fijar()
 for a,b,y in nodos:ground[2047-b//6,a//6]=y
def curva(port0,port1,via):
 left=port0.mean(0);right=port1.mean(0)
 q=np.vstack([left,via,right])
 t=np.r_[0,np.cumsum(lens(np.diff(q,axis=0)))]
 c=CubicSpline(t,q,bc_type=((1,un(cv(port0[1]-port0[0]))),(1,un(cv(port1[1]-port1[0])))))
 r=np.linspace(0,t[-1],2101);a=c(r);u=np.r_[0,np.cumsum(lens(np.diff(a,axis=0)))]
 return CubicSpline(u,a),u[-1]
def ports2():
 return cierre(16828861,16828860),cierre(16828857,16828856)
def compare(nodos,via):
 a,b=ports2()
 c,L=curva(a[:,::2],b[:,::2],np.asarray(via)+baseX)
 s=np.linspace(0,L,25)
 p=c(s);T=un(c(s,1));N=cv(T)
 cambiar(nodos)
 r=np.linspace(0.,2.55,256)
 pts=p[:,None,:]+N[:,None,:]*r[None,:,None]
 rt=p[:,None,:]-N[:,None,:]*r[None,:,None]
 data=[alturas(x[:,:,0],x[:,:,1])for x in (pts,rt)]
 first=lambda u:np.argmax(np.c_[u>2.385,np.ones(len(u),bool)],axis=1)*.01
 lim=np.c_[first(data[0]),first(data[1])]
 v=2.39864-alturas(*p.T);theta=radius(c,s)
 print(nodos,'largo',round(L,2),'min_rad',round(1./max(abs(theta)),2),'water',round(lim.sum(1).min(),2),'depth',round(v.min(),3))
 for j in range(0,len(s),2):print(*np.round(np.r_[s[j],p[j]-baseX,theta[j],lim[j],v[j]],2))
YY=[[-9.65,-3.15],[-7.45,-3.04],[-5.48,-2.51],[-3.73,-1.23],[-2.23,.86],[-.81,2.31],[.82,2.98],[2.67,3.105]]
piso=[(12156,8142,2.60)]
if __name__=='__main__':
 print(ports2())
 print(odol(16828860).lods[0].textures)
 compare(piso,YY)
 compare([(12156,8142,2.42)],YY)
