"""Anclajes de autor. (u,v,z) son metros, z vertical y cero en la cara del pavimento."""
from perfiles_king import *
POSE={'K01':([3655.5,6871.],226.7,4.56),'K02':([3950.,6859.],84.9,4.18)}
def calle(k,p):return eje(*POSE[k][:2],p)
def taller(k,p):return local(*POSE[k][:2],p)
def altura_k(k,p):return cota(calle(k,p))-POSE[k][2]
def suelo_k(k,x,X,y,Y):return polig(*POSE[k][:2],x,X,y,Y)
def andenes():
 q=np.load(DAT/'rail.npz')['19399463_paso']
 q[:,:,:2]=taller('K02',q[:,:,:2]);q[:,:,2]-=POSE['K02'][2]
 v=np.unique(q.reshape(-1,3),axis=0)
 v=v[(v[:,1]>-6.1)&(abs(v[:,0])<27.)]
 assert np.all(np.diff(v[:,0])>1.92)
 xs=np.r_[-12.,v[abs(v[:,0])<12,0],12.]
 vs=np.stack([xs,*[np.interp(xs,v[:,0],v[:,k])for k in [1,2]]],axis=1)
 assert len(vs)==14 and (vs[:,1]<-5.48).all()
 return vs
def arranques():
 t={}
 for k,n,x,y,r,w in [('K01','calle',0,-9.26,0,2.4),('K01','ribera',0,10.48,180,1.96),('K01','reparto',-18.5,0,-90,1.82),
   ('K02','sur',-23.5,0,-90,2.),('K02','norte',23.5,0,90,2.),('K02','oficina',0,9.12,180,1.72)]:
  pts=np.stack([np.linspace(-w,w,81),np.zeros(81)],1)
  puntos=eje([x,y],r,pts)
  h=altura_k(k,puntos)
  vs=[h[0],h[-1]];u=np.linspace(*vs,len(h))
  res=h-u
  assert abs(res).max()<.035
  t[n]=dict(h=np.array(vs)+min(res)-.008,diferencia=np.ptp(res),cen=[x,y],ancho=w*2,azimut=r,altura=h[40])
  print(n,np.round(t[n]['h'],4),'oscilación',np.ptp(res).round(4))
 return t
def capturar():
 v=andenes()
 for k,a in POSE.items():
  po=suelo_k(k,-12,12,(-6.2 if k=='K01' else -4.2),(6.2 if k=='K01'else 4.2))
  print(k,'techo-suelo min/max',np.round(np.percentile(altura_k(k,np.array(np.meshgrid(np.linspace(-12,12,55),np.linspace(-6.2,6.2,41))).transpose(1,2,0)),[0,100]),3))
  print('pavimento',po.distance(huella('pavement')),'tren y andén',po.distance(huella('rail')))
 save(E/'replanteo.json',dict(padre=MAP,pose=POSE,anden=19399463,labio=v,accesos=arranques()))
if __name__=='__main__':capturar()
