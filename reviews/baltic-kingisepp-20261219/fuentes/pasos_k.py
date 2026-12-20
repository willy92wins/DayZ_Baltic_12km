"""Recorridos de obra en coordenadas del terreno. Sin usar los planos del generador de colisiones."""
from lote_k import *
from solar_k import POSE,calle,taller
from itertools import pairwise
from shapely import MultiPoint,Point
from scipy.spatial import cKDTree
RUT={
 'K01':{'Plaza a ribera':[[0,-11],[0,11.8]],'Descarga a reloj':[[-20,0],[10.63,0]]},
 'K02':{'Rampa sur a norte':[[-25,0],[25,0]],'Carga sur':[[-4.8,0],[-4.8,-7.12]],'Carga norte':[[4.8,0],[4.8,-7.12]],'Andén':[[-11.3,-7.12],[11.3,-7.12]],
        'Patio a almacén':[[0,10.38],[0,0]],'Oficina':[[-7.2,0],[-7.2,5.092],[0,5.092]]}}
def pisada(q,p):
 # Interpolación baricéntrica del plano de la cara solo sobre el interior del triángulo.
 def area(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
 a,b,c=np.swapaxes(np.asarray(q),0,1)
 det=area(b-a,c-a);ok=abs(det)>1.e-9
 a,b,c,det=(t[ok]for t in (a,b,c,det))
 d=p[:,None]-a[:,:2]
 s=area(d,c-a)/det
 t=area(b-a,d)/det
 mask=(s>=-1.e-5)&(t>=-1.e-5)&(s+t<=1+1.e-5)
 z=a[:,2]+s*(b-a)[:,2]+t*(c-a)[:,2]
 return np.where(mask,z,-np.inf).max(axis=1)
def recortar(tr,h,arriba):
 if len(tr)<1:return []
 v=[]
 for a,b in zip(tr,[*tr[1:],tr[0]]):
  if (a[2]-h)*arriba>=0:v.append(a)
  if (a[2]-h)*(b[2]-h)<0:v.append(a+(b-a)*((h-a[2])/(b[2]-a[2])))
 return v
def vecino(q,n,p,h,r=.72):
 # De tobillo a cabeza, descontando el radio cuesta arriba.
 mn,mx=q.min(axis=1),q.max(axis=1)
 margen=np.full(len(p),r);cara=[None]*len(p)
 for i,(xy,z)in enumerate(zip(p,h)):
  a=np.r_[xy-r,z+.245];b=np.r_[xy+r,z+1.966]
  sub=np.flatnonzero(((mx>a)&(mn<b)).all(axis=1))
  if not len(sub):continue
  pt=Point(xy)
  for j in sub:
   v=recortar(recortar(list(q[j]),a[2],1),b[2],-1)
   if not len(v):continue
   pol=MultiPoint(np.array(v)[:,:2]).convex_hull
   d=pol.distance(pt)
   if d<margen[i]:
    margen[i]=d;cara[i]=n[j]
 return margen,cara
def pistas(obra):
 assert firma(obra/'caras.npz')==read(obra/'obra.json')['geometria']
 data=dict(np.load(obra/'caras.npz'))
 for n,t in np.load(DAT/'rail.npz').items():
  if n.startswith('19399463_'):data[n]=t
 # Las cotas del WRP y las de circulación del ODOL difieren en la cuesta de entrada.
 with np.load(DAT/'calzada_k.npz')as calle_real:
  for n,a in calle_real.items():
   if n.endswith(('_paso','_geo')):
    a[:,:,:2]=calle('K01',a[:,:,:2])
    data[n]=a
 d={n:q for n,q in data.items() if n.endswith('_geo')and not n.startswith('P')}
 w={n:q for n,q in data.items() if n.endswith('_paso')and not n.startswith('P')}
 return d,w
def muestra(xy,ds=.049):
 return np.concatenate([np.linspace(p,b,max(2,1+int(np.ceil(np.linalg.norm(np.subtract(p,b))/ds))),endpoint=False)for p,b in pairwise(xy)]+[np.array(xy[-1:])])
def revisar(root):
 d,w=pistas(root);informe=[]
 ge=np.concatenate(list(d.values()));nom=np.repeat(list(d),[len(v)for v in d.values()])
 suelo=np.concatenate(list(w.values()))
 for k,rec in RUT.items():
  for n,s in rec.items():
   local=muestra(s);p=calle(k,local)
   h=np.maximum(cota(p),pisada(suelo,p));ds=np.linalg.norm(np.diff(p,axis=0),axis=1)
   delta=abs(np.diff(h));g=delta/ds
   m,f=vecino(ge,nom,p,h)
   i=np.argmin(m);j=np.argmax(delta)
   print(n,'margen',round(m[i],3),f[i],local[i].round(2),'salto',round(delta[j],4),local[j].round(2),'pendiente p99',round(np.percentile(g,99),3),flush=True)
   informe.append(dict(sitio=k,ruta=n,puntos=s,muestras=len(p),metros=ds.sum(),radio=m[i],altura=1.966,desde=.245,elemento=f[i],punto=local[i],delta=delta[j],p99=np.percentile(g,99)))
 # Testigos negativos, una pared de cada una de las fachadas. Ambos cortan un cilindro de radio 0,38.
 for k,xy in [('K01',[-9.6,-6.12]),('K02',[-9.6,-4.12])]:
  p=calle(k,[xy]);m,f=vecino(ge,nom,p,[POSE[k][2]])
  print('pared',k,f[0],m[0])
  assert m[0]<.19 and f[0]==k+'_geo',(k,f,m)
 assert all(r['radio']>.384 and r['delta']<.065 for r in informe)
 # Releer la junta comparando las dos superficies finales con coordenadas de mundo.
 labio=np.array(read(E/'replanteo.json')['labio'])
 # Usar los extremos reales de la malla ODOL, que pueden diferir unas décimas de mm en X.
 nodos=np.unique(w['K02_paso'].reshape(-1,3),axis=0)
 x=taller('K02',nodos[:,:2]);s=x[x[:,1]<-5]
 s=s[np.argsort(s[:,0])]
 print(len(s),'nodos de borde. Desviación X máxima',abs(labio[:,0]-s[:,0]).max())
 assert s.shape==labio[:,:2].shape and abs(labio[:,0]-s[:,0]).max()<.0007
 assert np.min(labio[:,1]-s[:,1])>.023
 puntos=calle('K02',muestra(s,.062)+[0,.011])
 dif=pisada(w['K02_paso'],puntos)-pisada(w['19399463_paso'],puntos)
 assert np.isfinite(dif).all()and abs(dif).max()<.011
 print(len(dif),'vértices de control, unión min/max',np.round([dif.min(),dif.max()],6))
 save(root/'recorridos.json',dict(rutas=informe,geometria=firma(root/'caras.npz'),junta=dict(id=19399463,n=len(dif),min_m=dif.min(),max_m=dif.max()),control_paredes=2))
if __name__=='__main__':revisar(Z/sys.argv[1])
