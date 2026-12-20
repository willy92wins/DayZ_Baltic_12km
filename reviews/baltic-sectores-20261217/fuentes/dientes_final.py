from biomas import *
from canales import *
from arcos import faces,encadenar,minimize
def local(inicial,mask,original,foco=False):
 # Ajustar la orilla a varias alturas. El mismo campo de alturas debe funcionar a lo largo de toda la ola.
 lista=[(v,w,faces(v,mask,inicial))for v,w in [(.65,1.25),(.7,1.1),(.75,1.7),(.8,1.1),(.85,1.22)]]
 grid=np.unique(np.concatenate([t[0].ravel()for v,w,t in lista]))
 x0=inicial.ravel()[grid].astype(float)
 xo=original.ravel()[grid].astype(float)
 datos=[]
 for cota,w,(t,a,b,pairs)in lista:
  addr=np.searchsorted(grid,t)
  extra=encadenar(grid,pairs,cota,x0)
  datos.append((w,addr,a,b,extra))
 cover=ndi.distance_transform_edt(mask).ravel()[grid]
 lim=np.minimum(.43,.201*cover)
 lim=np.where(x0>=.85,lim,np.minimum(lim,.294))
 lo=-lim;hi=lim.copy()
 # Fondo intacto en zonas profundas y sin pérdida de calado donde hay navegación.
 lo[x0<.75]=np.maximum(lo[x0<.75],np.minimum(0.,-.25-x0[x0<.75]))
 hi[x0<.75]=np.minimum(hi[x0<.75],np.minimum(.238,np.maximum(.0,.43-x0[x0<.75])))
 for v in [.65,.70,.75,.80,.85,1.]:
  lo=np.where(x0>=v,np.maximum(lo,np.minimum(0.,v+.014-x0)),lo)
  hi=np.where(x0<v,np.minimum(hi,np.maximum(0.,v-.014-x0)),hi)
 lock=~mask.ravel()[grid]|(x0<-.9)
 lo[lock]=0;hi[lock]=0
 reg=1.77
 def calcular(delta):
  q=x0+delta;valor=reg*np.sum(delta*delta);vec=reg*delta
  for w,u,a,b,extra in datos:
   g=np.stack([q[u[:,1]]-q[u[:,0]],q[u[:,3]]-q[u[:,2]]],1)
   norm=np.sqrt(np.sum(g*g,1)+1.e-14)
   n=g/norm[:,None];diff=n[a]-n[b]
   d2=np.sum(diff*diff,1)
   # Penalidad casi lineal en puntas muy cerradas para no transmitir un diente al siguiente sector.
   omega=.027
   delta_n=g[a]-g[b]
   recorte=np.maximum(d2-.397,0)if foco else np.zeros_like(d2)
   adjusted=diff*(1.+123.*recorte[:,None])
   def redu(x):return np.stack([np.bincount(a,weights=v,minlength=len(n))-np.bincount(b,weights=v,minlength=len(n)) for v in x.T],axis=-1)
   A=redu(adjusted)
   gg=(A-n*np.sum(n*A,axis=1)[:,None])/norm[:,None]+omega*redu(delta_n)
   total,der=extra(q)
   valor+=w*(total*1.7+d2.sum()+61.5*np.sum(recorte*recorte)+omega*np.sum(delta_n*delta_n))
   partida=np.bincount(u.ravel(),weights=np.stack([-gg[:,0],gg[:,0],-gg[:,1],gg[:,1]],1).ravel(),minlength=len(q))
   vec+=w*(der*1.7+partida)
  return valor*.5,vec
 s=np.maximum(.047,np.minimum(.53,.19+abs(x0-.75)))
 def function(x):
  val,g=calcular(x*s);return val,g*s
 area=np.stack([lo,hi],1)
 res=minimize(function,np.zeros(len(grid)),jac=True,method='L-BFGS-B',bounds=area/s[:,None],options={'maxiter':245,'ftol':1.e-10,'maxcor':11})
 delta=res.x*s;pre=calcular(np.zeros(len(grid)))[0]
 print('grad',round(pre,2),round(res.fun,2),len(grid),res.nit,flush=True)
 assert res.fun<=pre
 dst=inicial.copy();dst.ravel()[grid]+=delta
 assert np.all(dst[~mask]==inicial[~mask])
 for y in [.65,.75,.85,1.]:assert np.all((dst>=y)==(inicial>=y))
 return dst

polos=[[4252,5936],[4796,5386],[2381,6949],[4178,5746]]
def cambios():
 t=terreno_final();sel,todo,dc,zona,nivel,real=seleccion()
 mask=sel&(real==.75)&(nivel==.75)&~campo['isla']&~campo['nucleo']&~rv&~hum&~campo['apoyos']&~campo['navegable']
 mb=np.flatnonzero(mask);mask.ravel()[mb]=cKDTree(polos).query(nodos(mb))[0]<27.
 # No tocar el pie de la presa ni la cota del embalse en Narva.
 mask[:,398:410]=False
 fin=local(t,mask,t,True);fin[abs(fin-t)<.0006]=t[abs(fin-t)<.0006]
 print('cambios',np.sum(fin!=t),np.max(abs(fin-t)))
 for lev in [.65,.7,.75,.8,.85]:
  assert np.all((fin>=lev)==(t>=lev))
  for q in (t,fin):
   tr,a,b,pairs=faces(lev,mask,q)
   z=q.ravel()[tr];g=np.c_[z[:,1]-z[:,0],z[:,3]-z[:,2]]
   giros=np.degrees(np.arccos(np.clip(np.sum(unit(g)[a]*unit(g)[b],1),-1.,1.)))
   print(lev,'tras'if q is fin else 'antes',np.percentile(giros,[80,90,95,100]).round(1),[int(sum(giros>n))for n in [30,45,60]],flush=True)
 a=litoral_total(fin);save(D/'ht_litoral.json',a);np.save(C/'ht.npy',fin)
 for p in polos:print(p,[(int(g['giro']),np.asarray(g['xz']).round(1))for g in a['picos']if leng(np.asarray(g['xz'])-p)<5][:4])
if __name__=='__main__':cambios()
