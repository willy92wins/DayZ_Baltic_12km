from linea_margen import *
from scipy.optimize import lsq_linear
# Coordenadas de las aristas de los tres lomos. Trazado de poniente a levante.
nodos=np.array([[5934,1434],[5940,1428],[5946,1422],
 [5958,1434],[5964,1428],[5970,1422],[5976,1416],[5982,1410],[5988,1404],
 [5982,1386],[5988,1380],[5994,1374],[6006,1362]],int)
objetivo=np.array([3.514,3.126,3.058,3.68,3.72,3.67,3.47,3.19,3.43,3.16,3.39,3.48,2.95])
def bordes():
 q,it=red(5910,6036,1332,1464,6.)
 # Cada par de caras comparte un lado. La segunda diferencia en su diagonal múltiplo de 6 mide la discontinuidad.
 ed=defaultdict(list)
 for a,b,c in it:
  ed[tuple(sorted([a,b]))].append(c)
  ed[tuple(sorted([a,c]))].append(b)
  ed[tuple(sorted([b,c]))].append(a)
 ids=np.array([[a,b,c,d]for (a,b),l in ed.items()if len(l)==2 for c,d in [l]],int)
 dist=cKDTree(nodos).query(q)[0]
 s=(dist[ids]==0).any(1)
 return q,ids[s]
def cambio(q,m,t):
 v=q[m];p=np.concatenate((v[:,:,:1],suelo(q,t)[m,None],v[:,:,1:]),2)
 w,y,z=[p[:,j]-p[:,0]for j in [1,2,3]]
 def n(a):
  x=np.cross(w,a)
  return x/np.linalg.norm(x,axis=1)[:,None]*np.sign(x[:,1])[:,None]
 return np.degrees(np.arccos(np.clip(np.sum(n(y)*n(z),axis=1),-1.,1.)))
def cotas(t,log=True):
 q,ids=bordes()
 a,b,c,d=ids.T
 W=np.where((abs(q[a]-q[b])>0).all(1),2.,1.)
 g=suelo(q,t)
 # Si la arista parte dos triángulos coplanares, las altitudes extremas tienen la misma suma.
 E=(np.eye(len(q))[a]+np.eye(len(q))[b]-np.eye(len(q))[c]-np.eye(len(q))[d])
 I=cKDTree(q).query(nodos)[1];assert np.array_equal(q[I],nodos)
 h0=g[I]
 assert np.all(h0>objetivo)
 A=E[:,I];b=-(E@g)
 alto=np.minimum(objetivo+.257,h0-.11)
 bajo=objetivo-.234
 def calc(w):
  x=lsq_linear(np.vstack([A*w[:,None],np.eye(len(I))*.73]),np.r_[b*w,.73*(objetivo-h0)],bounds=(bajo-h0,alto-h0),tol=1.e-12)
  assert x.success
  return x.x
 y=calc(np.sqrt(W))
 for j in range(10):
  peso=np.sqrt(W*(1.+W*(A@y-b)**2*.38))
  y=.55*y+.45*calc(peso)
 final=t.copy();final[celda(*nodos.T)]=h0+y
 assert np.sum(final!=t)==len(nodos)
 p=cambio(q,ids,t);u=cambio(q,ids,final)
 def angles(a):return np.percentile(a,[50.,75.,90.,95.,100.])
 if log:
  print(np.c_[nodos,h0,h0+y,y].round(3))
  print('Ángulos',len(p),angles(p).round(2),angles(u).round(2),'de 27º',sum(p>27.),sum(u>27.),flush=True)
  for k in np.argsort(-u)[:6]:print(q[ids[k,:2]].tolist(),round(p[k],2),round(u[k],2))
 calidad=dict(aristas=len(p),puntos=nodos,antes=h0,ahora=suelo(nodos,final),pendientes_iniciales=angles(p),pendientes_finales=angles(u),
  aristas_27=[int(sum(z>27.))for z in [p,u]],lomos=[dict(lado=q[ids[k,:2]],antes=p[k],despues=u[k])for k in np.argsort(-p) if p[k]>27])
 return final,calidad
def acompanar(o,t,f,r):
 p,ix=np.unique(r.reshape(-1,3),axis=0,return_inverse=True)
 q=p[:,::2];s,e=o.localizar(q);d=abs(e);w=o.agua(s);h=p[:,1];g=suelo(q,t);ng=suelo(q,f);j=ix.reshape(-1,3)
 delta=g-ng;assert min(delta)>-.000001
 # La arena bajo el agua y todos los vértices de cada triángulo húmedo son fijos.
 no=j[np.min(h[j]-w[j],axis=1)<.127].ravel()
 externo=cKDTree(q).query(arista(r).reshape(-1,3)[:,::2])[1]
 margen=ancho0(o,s,np.sign(e))
 perfil=w+.198+.19*np.maximum(0.,d-margen-.725)
 perfil-=(.024*np.cos(.73*s+.3*e)+.018*np.sin(1.47*s+.6*e))*mix(d,1.91,2.76)
 # No formar un segundo filo de suelo. Dejar que desaparezca el lecho en cuanto pueda continuar la tierra.
 ideal=np.minimum(h,np.maximum(ng-.091,perfil))
 base=h-delta
 fase=(1.-mix(d,2.93,5.08))*mix(delta,.0,.38)
 nuevo=base+(ideal-base)*fase
 nuevo=np.maximum(nuevo,np.minimum(h,w+.156+.058*np.minimum(1.,np.maximum(d-1.6,0.))))
 nuevo[externo]=np.minimum(base[externo],h[externo])
 nuevo[no]=h[no]
 nuevo[delta<=.000001]=h[delta<=.000001]
 assert np.max(nuevo-h)<.000001
 obj=p.copy();obj[:,1]=nuevo
 return obj[j]
def revisar(o,t,ft,antes,ahora,vis,agua):
 # Comprobar la continuidad de verdad en la parte seca y en la suma de las dos superficies.
 q,it=red(5922,6018,1350,1446,.125)
 y=suelo(q,t);z=suelo(q,ft)
 def top(tr):
  cub=Plano(tr)
  return np.hstack([cub.top(x)for x in np.array_split(q,14)])
 r=top(antes);g=top(ahora)
 total=np.maximum(r,y);nuevo=np.maximum(g,z)
 v=top(vis);a=top(agua);cambio=total-nuevo
 assert min(cambio)>-.00001
 u=cambio>.00002
 hd=nuevo[u]-o.agua(o.localizar(q[u])[0])
 assert np.all((v>total)==(v>nuevo))and np.all((a>total)==(a>nuevo))
 print('Cambio',sum(u)/64.,'minimo seco',hd.min(),'altura',cambio.max(),'agua',np.max(cambio[v>total],initial=0),flush=True)
 assert max(cambio[v>total],default=0)<.00001
 assert min(hd)>.11
 c=celda(*q[u].T)
 estable={x:int(campo[x][c].sum())for x in ('humedal','reserva','apoyos','navegable','firme','tren','isla')}
 assert not sum(estable.values())
 movil=arista(ahora)
 ps=(movil[:,0:1]+(movil[:,1:]-movil[:,0:1])*np.linspace(0,1,97)[None,:,None]).reshape(-1,3)
 dy=suelo(ps[:,::2],ft)-ps[:,1]
 print('Cantos enterrados',dy.min(),'libres',sum(dy<.009),flush=True)
 if dy.min()<=.009:print('descubiertos',ps[dy<.009][::16][:8].round(4))
 roca=np.vstack([v[:,::2]for _,v,_ in o.piedra.values()])
 dis=cKDTree(roca).query(q[u])[0].min()
 assert dis>.23
 return dict(altura_seca_min=hd.min(),dist_rocosa=dis,cambios=sum(u),cambio_m2=sum(u)/64.,resguardo_canto_m=dy.min(),protecciones=estable)
def generar():
 o=Vuelta()
 root=D/'linde'
 with np.load(root/'Pliussa-fuente.npz')as u:datos={k:u[k]for k in u.files}
 t=np.load(root/'altura_prueba.npy');f,stat=cotas(t)
 r=datos['r'];nuevo=acompanar(o,t,f,r)
 stat['superficies']=revisar(o,t,f,r,nuevo,datos['v'],datos['a'])
 assert stat['superficies']['resguardo_canto_m']>.009
 return o,t,f,datos,nuevo,stat
if __name__=='__main__':generar()
