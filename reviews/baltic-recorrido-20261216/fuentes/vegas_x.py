from perfilar import *
def raiz(cambio,arr,hol=.079):
 # Límite lineal exactamente sobre cada arista. Sin afectar al calado previo.
 x,y,z=arr.T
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
def hacer(root):
 root.mkdir(exist_ok=True)
 a=np.load(D/'t2.npy');b=np.load(D/'t4.npy')
 cur,s=escarpes(G0)
 peso=.84-.66*fade((ndi.maximum_filter(cur,3)-4.5)/4.)
 h=G0-(a+peso*(b-a))
 plt=np.load(a0/'proteger.npy');c=raiz(h.copy(),plt)
 # Distribuir el retorno a los apoyos forestales, sin excavarlos.
 for _ in range(3):
  S=G0-c
  recorte=ndi.gaussian_filter(S,.67)-S
  c-=np.minimum(c,.71*np.maximum(0,recorte-.24)*fade((ndi.maximum_filter(h-c,size=3)-.04)/.28))
 c[c<.028]=0
 T=(G0-c).astype('f4');assert np.all(T<=G0)
 x,y,z=plt.T
 v=suelo(G0,x,z);q=suelo(T,x,z)
 assert np.all(q>=np.minimum(v,y+.077)-.00002)
 print('raices que se mojarian sin ajuste',int(((v>=y)&(suelo(G0-h,x,z)<y)).sum()),'ahora',int(((v>=y)&(q<y)).sum()))
 assert np.array_equal(T[barreras()],G0[barreras()])
 # No añadir picos nuevos con el recorte de las raíces ni con la variación de pendiente.
 for j in range(4):
  n=escarpes(T)[0];bad=(n>np.maximum(cur+.17,3.8))
  if not bad.any():break
  S=ndi.maximum_filter(bad,3)
  T[S]+=(G0[S]-T[S])*.42
 T[G0-T<.019]=G0[G0-T<.019];control(T)
 np.save(root/'relieve.npy',T);balance(T)
 grupo(pts,'resultado',T=T)
if __name__=='__main__':hacer(D/sys.argv[1])
