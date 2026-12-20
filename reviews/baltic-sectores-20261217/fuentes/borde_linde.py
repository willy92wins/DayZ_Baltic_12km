from linea_margen import *
from scipy.sparse import coo_matrix
def calar(o,t,r):
 # Reemplazar la parte alta del faldón de grava por la orilla del terreno cuando éste ya está seco.
 # Mantener una ceja de altura irregular junto al hilo de agua y una repisa de grava en los interiores.
 p,ix=np.unique(r.reshape(-1,3),axis=0,return_inverse=True)
 q=p[:,::2];s,e=o.localizar(q);d=abs(e);w=o.agua(s);h=p[:,1];g=suelo(q,t);j=ix.reshape(-1,3)
 curva=np.sum(o.eje(s,2)*perp(unit(o.eje(s,1))),axis=1)
 radio=np.sin(s*.37+.56*e)*.26+.26*np.cos(s*.63-.71*e)+.19*np.sin(s*1.52+.46*e)
 ancho=d-ancho0(o,s,np.sign(e))
 lengua=.68*np.tanh(curva*e*1.95)+.36*radio
 # Transición irregular y ancha en la tierra seca. Dejamos la grava real en la playa interior.
 entrada=.41+np.maximum(0.,lengua)+.25*radio
 salida=2.61+lengua+.57*radio
 peso=mix(ancho,entrada,salida)*mix(g-w,.052,.328)*mix(h-w,.178,.426)
 piedra=np.vstack([u[:,::2]for _,u,_ in o.piedra.values()])
 dist=cKDTree(piedra).query(q)[0]
 ra,nn=cKDTree(o.plantas[:,::2]).query(q)
 apartar=mix(ra-o.rad[nn],1.53,2.4)*mix(dist,1.57,2.38)
 protegidas=hum|rv|campo['navegable']|campo['apoyos']|campo['firme']|campo['tren']|campo['isla']
 m=ndi.maximum_filter(protegidas,3)[celda(*q.T)]
 apartar[m]=0.
 libre=mix(s,1.22,5.63)*(1.-mix(s,o.L-6.72,o.L-1.42))*apartar
 # Congelar la zona húmeda completa, las caras que forman el borde de la grava y los encuentros.
 base=arista(r).reshape(-1,3)
 nod=cKDTree(q).query(base[:,::2])[1]
 libre[nod]=0.
 # Bloquear también los tres vértices colindantes con los cantos de cada afloramiento.
 libre[j[np.min(dist[j],axis=1)<.64].ravel()]=0.
 libre[j[np.min(h[j]-w[j],axis=1)<.127].ravel()]=0.
 # Si la altura real de la celda alcanza el perfil de la ladera, solapar por debajo.
 # Donde la curva deja tierra vista muy inclinada, redondear antes de empalmar.
 ideal=g-.073-.011*np.cos(e*1.61+s*.96)
 meseta=mix(e,2.18,3.49)*(1.-mix(e,5.44,6.52))*mix(s,125.,130.)*(1.-mix(s,137.6,141.))
 oblicua=np.exp(-((e-4.18)/1.46)**2)
 ideal=ideal+meseta*(.095+oblicua*.165)
 bajar=libre*peso*np.maximum(0.,h-ideal)
 nuevo=h-bajar
 # Promediar la altura útil de los vecinos sólo en el reborde seco, manteniendo el desagüe original.
 u,v=np.unique(np.vstack([np.c_[j.ravel(),np.roll(j,1,1).ravel()],np.c_[j.ravel(),np.roll(j,-1,1).ravel()]]),axis=0).T
 wt=1./(np.sum((q[u]-q[v])**2,1)+.0125);wt/=np.bincount(u,wt)[u]
 adj=coo_matrix((wt,(u,v)),(len(p),len(p))).tocsr()
 ajust=libre*mix(h-w,.204,.512)*mix(h-g,-.042,.125)
 for i in range(4):
  efectivo=np.maximum(g,nuevo)
  delta=adj@efectivo-efectivo
  nuevo=np.minimum(h,np.maximum(nuevo+ajust*.49*np.minimum(.071,np.maximum(delta,-.075)),np.minimum(h,g-.11)))
 nuevo=np.maximum(np.minimum(h,w+.151),nuevo)
 nuevo[libre==0]=h[libre==0]
 obj=p.copy();obj[:,1]=nuevo
 res=obj[j]
 assert np.array_equal(res[:,:,::2],r[:,:,::2])and (res[:,:,1]<=r[:,:,1]).all()
 assert np.array_equal(base,arista(res).reshape(-1,3))
 return res
def control(o,t,r,e):
 lo=np.floor(r[:,:,::2].min((0,1)));hi=np.ceil(r[:,:,::2].max((0,1)))
 q,_=red(lo[0],hi[0],lo[1],hi[1],.125)
 def comparar(x):
  p=Plano(x)
  return np.hstack([p.top(y)for y in np.array_split(q,17)])
 g=suelo(q,t);u=comparar(r);v=comparar(e);ant=np.maximum(u,g);nuevo=np.maximum(g,v)
 delta=ant-nuevo;assert delta.min()>-.00001
 k=delta>.0001
 s,d=o.localizar(q[k]);seco=nuevo[k]-o.agua(s)
 piedra=np.vstack([u[:,::2]for _,u,_ in o.piedra.values()])
 dist=cKDTree(piedra).query(q[k])[0]
 ra,nn=cKDTree(o.plantas[:,::2]).query(q[k])
 pt=celda(*q[k].T)
 ctrl={x:int(campo[x][pt].sum())for x in ('humedal','reserva','navegable','apoyos','firme','tren','isla')}
 img=dict(expuesta_antes_m2=int(sum(u>g))/64.,expuesta_luego_m2=int(sum(v>g))/64.,altura_rebajada_m=np.percentile(delta[k],[0,50,95,100]),
   contacto_cambiado_m2=k.sum()/64.,margen_al_agua_m=seco.min(),dist_plantas_m=(ra-o.rad[nn]).min(),dist_roca_m=dist.min(),protecciones=ctrl,
   al_agua=(abs(d)-ancho0(o,s,np.sign(d))).min())
 print(img,flush=True)
 with np.load(D/'vuelta/Pliussa-fuente.npz')as raw:
  for key in ['v','a']:
   y=Plano(raw[key]).top(q[k])
   assert (nuevo[k]>y+.061).all(),(k.sum(),min(nuevo[k]-y))
 assert seco.min()>.10 and dist.min()>.34 and not sum(ctrl.values())
 ss,dd=np.meshgrid(np.arange(128.,141.,.095),np.arange(2.,8.,.08))
 xx=o.xyz(ss,dd).reshape(-1,2)
 gg=suelo(xx,t)
 def leer(z):
  alto=Plano(z).top(xx);p=np.maximum(gg,alto).reshape(ss.shape)
  return dict(altura_extra=float(np.max(p-gg.reshape(ss.shape))),resto_cima=float(np.max((p-gg.reshape(ss.shape))[dd>6.])),pico_perfil=np.percentile(abs(np.diff(p,axis=0)/.08),[50,95,100]),contracuesta_m=np.max(np.maximum.accumulate(p,0)-p))
 img.update(cima_antes=leer(r),cima_ahora=leer(e));print(img['cima_antes'],img['cima_ahora'],flush=True)
 return img
def muestra():
 o=Vuelta()
 root=D/'vuelta'
 with np.load(root/'Pliussa-fuente.npz')as src:
  r=src['r'];t=np.load(root/'altura_prueba.npy');nuevo=calar(o,t,r)
  ctl=control(o,t,r,nuevo)
 return o,t,r,nuevo,ctl
if __name__=='__main__':muestra()
