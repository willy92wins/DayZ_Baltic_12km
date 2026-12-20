from canales import *
from arcenes import cierres
from andenes import pesos
from scipy.optimize import minimize
def preservar():
 z=vigente()
 guarda=cierres()|rv|hum|campo['nucleo']|z['respeto']|(agua<=10)|(h<1.46)|(tren<6)|(vial<7)
 # Todas las caras del firme y las vías quedan inmóviles, incluidos sus dos triángulos de apoyo.
 guarda|=ndi.maximum_filter(mascara2()['vial']|mascara2()['tren'],7)[::3,::3]
 for r in read(D/'pasosSur.json').values():
  i,j=celda(*np.array(r['centro']));guarda[i-6:i+7,j-6:j+7]=True
 for s in actualizacion():
  i,j=celda(*np.array(s['inicio']));guarda[i-4:i+5,j-4:j+5]=True
 guarda[:2,:]=True;guarda[-2:,:]=True;guarda[:,:2]=True;guarda[:,-2:]=True
 return guarda
def aliviar(q,h0,guard,tasa):
 p0=q[len(q)//2];i,j=celda(*p0);xx,yy=np.meshgrid(np.arange(j-7,j+8),np.arange(i-7,i+8))
 ix=((xx>=0)&(xx<2048)&(yy>=0)&(yy<2048))
 r=np.sort(xx[ix]+2048*yy[ix])
 r=r[~guard.ravel()[r]]
 r=r[cKDTree(q).query(nodos(r))[0]<16.5]
 if not len(r):return
 g=nodos(r)
 perfil=h0.ravel()[r]
 # Reducir y repartir los cambios bruscos en el eje y en las huellas laterales sin nivelar el relieve.
 mat=np.eye(len(r))*.36;v=np.zeros(len(r));P=[];d=[]
 def add(a,b,w):
  nonlocal mat,v
  mat+=w*a.T@a;v+=w*a.T@b
 for dv in (np.array([6,0]),np.array([0,6]),np.array([6,-6]),np.array([6,6])):
  left=pesos(g+dv,r);right=pesos(g-dv,r)
  dh=suelo(g+dv,h0)+suelo(g-dv,h0)-2*perfil
  add(2*np.eye(len(r))-left-right,np.clip(dh*.32,-.17,.17),1.*6/leng(dv))
 normal=unit(perp(np.gradient(q,axis=0)))
 for off in [-1.17,0.,1.17]:
  p=q+normal*off;z=suelo(p,h0);m=pesos(p,r)
  a=np.diff(m,axis=0);b=np.diff(z)
  add(np.diff(a,axis=0),-np.diff(b),16.)
  P.append(a);d.append(b)
 A=np.vstack(P);b=np.hstack(d)
 def obj(x):
  rx=A@x+b;rx0=rx-np.clip(rx,-tasa,tasa)
  return .5*(x@mat@x-v@x*2+165.*np.sum(rx0**2)),mat@x-v+165.*A.T@rx0
 prev=obj(np.zeros(len(r)))[0]
 res=minimize(obj,np.zeros(len(r)),jac=True,method='L-BFGS-B',bounds=[(-min(.38,float(max(0,y-1.42))),.40)for y in perfil],options={'maxiter':90})
 if res.fun<prev:
  post=perfil+res.x
  post[abs(res.x)<.001]=perfil[abs(res.x)<.001]
  ini=suelo(q,h0);fin=ini+pesos(q,r)@(post-perfil)
  if np.max(abs(np.diff(fin)))<=np.max(abs(np.diff(ini)))+.0001:h0.ravel()[r]=post
def lugares(t,guard):
 vias={**red(),**{str(k)+'_ant':v for k,v in ejes.items()}}
 out=[]
 for k,v in vias.items():
  g=equi(v,1.);s=cum(g);u=suelo(g,t);grad=abs(np.diff(u)/np.diff(s))
  idx=celda(*g[:-1].T);ok=~guard[idx]
  a=.185 if k.endswith('_ant')else .147
  grupos=ndi.maximum_filter1d((grad>a)&ok,23)
  for b,c in intervalos(grupos):
   if c-b>180:continue
   ante=np.max(grad[b:c])
   if ante<.145:continue
   out.append((k,g[max(0,b-10):c+10],a-.023))
 return out
def preparar_trazas():
 ref=np.load(C/'hp.npy');t=ref.copy()
 guard=preservar()
 casos=lugares(t,guard)
 detalle=[]
 for k,q,tasa in casos:
  for i in range(0,len(q)-30,37):aliviar(q[i:i+57],t,guard,tasa)
 for k,q,tasa in casos:
  grad=[np.max(np.abs(np.diff(suelo(q,p)))) for p in (ref,t)]
  detalle.append(dict(id=k,p=q[len(q)//2],antes=grad[0],tras=grad[1]))
 print(len(casos),int((ref!=t).sum()),'mejor',sum(a['tras']<a['antes']-.002 for a in detalle),'peor',sum(a['tras']>a['antes']+.002 for a in detalle))
 print([(a['id'],np.round([a['antes'],a['tras']],3).tolist())for a in detalle if not a['id'].endswith('_ant')])
 assert np.all(ref[guard]==t[guard])
 np.save(C/'hq.npy',t)
 (D/'pendientes.json').write_bytes(enc(detalle))
if __name__=='__main__':preparar_trazas()
