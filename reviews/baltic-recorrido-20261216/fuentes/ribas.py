from perfilar import *
from scipy.ndimage import gaussian_filter as ga,maximum_filter as ma
def tocar():
 l=limites();g=rastros();p=marea()
 fijo=barreras()
 w=np.maximum(p['agua'],p['vista'])
 borde=g['orilla']>0;dist=ndi.distance_transform_edt(~borde)
 cur,s=escarpes(G0)
 indice=ma(np.maximum(fade((cur-.68)/1.82),fade((s-.89)/1.30))*(dist<=2.1),5)
 efecto=ga(indice,.87)*fade((6-dist)/3.35)
 nivel=ma(w,3)
 suelo=((G0<.96)|((nivel<1.10)&(G0<1.6)))|fijo
 efecto[suelo]=0
 # Interpolar la forma del cauce en torno a un fondo continuo. La lámina que está tierra adentro sigue enterrada.
 prox=ndi.distance_transform_edt(w<-70,return_distances=False,return_indices=True)
 y=w[tuple(prox)];h=G0-y
 wet=(w>-70)&(h<0)
 profundidad=np.where(wet,np.maximum(.16,-h),0)
 brazo=ga(np.clip(profundidad*2,0,1.0),1.10)
 profundo=ma(profundidad,3)
 loma=ga(np.clip(h,-2.5,2.1),.98)
 ancho=ga(np.clip((.3-h)/.72,0,1)*(w>-70),.9)
 # Mezclar una sección casi lineal en torno a la orilla con una ladera más tendida fuera del agua.
 gor=fade((profundo-.43)/.94)
 zg=(.41-ancho)*3.95+(.33-brazo)*2.1
 controlada=.46*loma+.54*zg
 estimada=np.maximum(-.82,controlada-.13-.49*gor)
 cambio=np.maximum(0,(h-estimada))*efecto*fade((2.26-dist)/1.42)
 cambio*=np.where(estimada>0,.72,.98)
 cambio=np.minimum(cambio, np.maximum(0,h+np.where(w>-70,.83,-.18)))
 cambio[wet|suelo]=0
 # Eliminar el diente de celdas que sobresale en los meandros. No cerrar ningún perfil.
 H1=np.minimum(np.maximum(0,h-.19),np.maximum(0,1.1*(G0-ga(G0,1.56))))
 cambio=np.maximum(cambio,efecto*H1)
 cambio=np.minimum(cambio,4.92)
 cambio=margen(cambio)
 minimo=G0-cambio
 K=np.array([[.73,1.,.51],[1.,0,1.],[.51,1.,.73]],'f4');K/=K.sum()
 a=minimo.copy()
 for j in range(10):
  suave=ndi.convolve(a,K)
  objetivo=suave+.215*(minimo-suave)
  if j<3:objetivo=suave
  bajar=np.maximum(a-objetivo,0)
  nxt=np.minimum((G0-a)+bajar*.79*efecto,5.08)
  nxt=np.minimum(nxt,np.maximum(cambio,np.maximum(0,h-.24+.26*gor)))
  nxt[wet|suelo]=0.
  if j in [0,2,5,9]:nxt=margen(nxt)
  a=G0-nxt
 a=np.minimum(G0,a);a[(G0-a)<.026]=G0[(G0-a)<.026]
 assert (G0[suelo]==a[suelo]).all()
 return a
if __name__=='__main__':
 t=tocar();np.save(D/'t2.npy',t);balance(t);grupo(pts,'segundo',T=t)
