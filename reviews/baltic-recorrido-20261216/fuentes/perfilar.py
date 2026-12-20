from panelx import *
@lru_cache(1)
def marea():return dict(np.load(a0/'nod.npz'))
@lru_cache(1)
def barreras():return np.load(a0/'fixed.npy')
@lru_cache(1)
def rastros():return dict(np.load(a0/'rec.npz'))
@lru_cache(1)
def extremosagua():return np.vstack([np.load(a0/(k+'lim.npy'))for k in ('vista','agua')])
def margen(cambio,hol=.094):
 # Límite lineal exactamente sobre cada arista. Sin afectar al calado previo.
 arr=extremosagua();x,y,z=arr.T
 old=suelo(G0,x,z);permitido=np.maximum(0,old-y-hol)
 posible=suelo(cambio,x,z)
 bad=posible>permitido+1.e-7
 if bad.any():
  x=x[bad];z=z[bad];a=permitido[bad];b=posible[bad]
  fac=np.clip(a/b,0,1)
  u=np.clip(x/6.,0,2046.9999999);v=np.clip(2047.-z/6.,0,2046.9999999);i,j=v.astype(int),u.astype(int);v-=i;u-=j
  pad=np.ones_like(G0)
  for r,c,w in ((i,j,1-np.maximum(u,v)),(i+1,j+1,np.minimum(u,v)),(i+1,j,v-u),(i,j+1,u-v)):
   sel=w>1.e-9;np.minimum.at(pad,(r[sel],c[sel]),fac[sel])
  cambio*=pad
 return cambio
def control(T):
 arr=extremosagua();x,y,z=arr.T
 viejo=suelo(G0,x,z);nuevo=suelo(T,x,z)
 deficit=np.minimum(viejo,y+.090)-nuevo
 print('extremos',len(arr),np.round(deficit.max(),6),int((G0!=T).sum()),'ajuste',np.percentile((G0-T)[T!=G0],[0,50,95,100]).round(2))
 assert deficit.max()<2.e-5
def tallar():
 # Campo de altura de las piezas de agua vecinas, limitado a su franja seca.
 ma=lambda a,d:ndi.maximum_filter(a,d);ga=lambda a,d:ndi.gaussian_filter(a,d)
 p=marea();l=limites();g=rastros()
 w=np.maximum(p['agua'],p['vista'])
 borde=g['orilla']>0
 dist=ndi.distance_transform_edt(~borde)
 cur,s=escarpes(G0)
 mx=ma(cur,3)
 fr=fade((mx-.57)/1.95)
 nivel=ma(w,3)
 mar=(G0<.96)|((nivel<1.10)&(G0<1.6))
 soporte=barreras()|mar
 # Pendiente que cambia en uno o dos cuadrados en las dos orillas de un afluente.
 indice=ma(np.maximum(fr,fade((s-.85)/1.3))*(dist<=2.1),5)
 efecto=ga(indice,.87)*fade((6-dist)/3.35)
 efecto[soporte]=0
 # Evitar arrastrar estructuras y conservar la forma general de la ladera.
 a=G0.copy()
 limite=np.maximum(0,np.minimum(4.65,np.maximum((G0-nivel)*.82,0)+.46))
 limite=np.where(nivel<-50,np.minimum(3.2,limite),limite)
 # Los cauces expuestos no pierden fondo. Los lados dentados se abren al pie del talud.
 bajo=(w>-70)&(G0<w)
 limite[bajo]=0.
 nivelbase=np.where(w>-70,w,nivel)
 profundidad=np.where((w>-70)&(G0<w-.075),1.,0.).astype('f4')
 puente=ndi.convolve(profundidad,np.array([[.15,.85,.15],[.85,0,.85],[.15,.85,.15]]))
 punta=((puente>=1.55)&(w>-70)&(G0>w)&(dist<1.5))
 corte=fade((puente-1.10)/1.52)
 objetivo=np.minimum(G0,nivelbase+.47-.88*corte)
 ajuste=np.maximum(0,G0-objetivo)*corte*(dist<=1.5)*(nivelbase>-70)
 delta=np.minimum(limite,ajuste)*efecto
 delta=margen(delta)
 a=G0-delta
 # Flexión de ladera con difusión limitada. El peso diagonal sigue la triangulación del mapa.
 K=np.array([[.75,1.,.34],[1.,0,1.],[.34,1.,.75]],'f4');K/=K.sum()
 for j in range(10):
  suave=ndi.convolve(a,K)
  objetivo=suave+.24*(G0-suave)
  if j<3:objetivo=suave
  bajar=np.maximum(a-objetivo,0)
  nxt=np.minimum((G0-a)+bajar*.84*efecto,limite)
  if j in [0,2,5,9]:nxt=margen(nxt)
  a=G0-nxt
 a=np.minimum(G0,a);a[(G0-a)<.026]=G0[(G0-a)<.026]
 assert (G0[soporte]==a[soporte]).all()
 return a
def nombre(x,z):
 v,p,k=ref();d,j=v.query([x,z]);return p[int(k[j,2])] if d<56 else ('','')
@lru_cache(None)
def ref():
 k=capa('ejes');return cKDTree(k[:,:2]),read(a0/'rios.json'),k
def balance(T):
 control(T)
 a=G0-T;f=~barreras()&(rastros()['orilla']>0)
 for t in (G0,T):
  c,s=escarpes(t);print('aristas',[(q,int(((c>q)&f).sum())) for q in (2,4,6,9)],np.percentile(c[f],[90,99,100]).round(2))
 for x,z in pts:
  i,j=where(x,z);sub=np.s_[i-4:i+5,j-4:j+5]
  print(x,z,nombre(x,z),round(float(a[sub].max()),2))
if __name__=='__main__':
 t=tallar();np.save(D/'t1.npy',t);balance(t);grupo(pts,'primero',T=t)
