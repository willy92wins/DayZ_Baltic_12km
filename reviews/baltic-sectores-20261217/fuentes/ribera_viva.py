from lectura_corrientes import *
def raster(tipo):
 archivo=C/('rio_'+tipo+'.npz')
 t=np.load(archivo)['t']
 # Cierre conservador de celdas que contienen agua y gravas de apoyo.
 im=Image.new('L',(6144,6144),0);dr=ImageDraw.Draw(im)
 xz=np.rint(t[:,:,::2]/2).astype('i');xz[:,:,1]=6141-xz[:,:,1]
 for b in xz.reshape(-1,6):dr.polygon(b.tolist(),1)
 print(tipo,len(t),np.sum(np.asarray(im)),flush=True)
 return np.asarray(im)>0
def recalcular():
 p0=raster('vista');p1=raster('agua')
 c=np.load(C/'zonas2.npz')['agua']
 area=p0|p1
 lagos=area&~c
 total=c|area
 peq=(raster('gravaV')|raster('grava'))
 near=ndi.maximum_filter(peq|area,7)[::3,::3]
 tierras=np.load(C/'hi.npy')
 comp=np.load(C/'hd.npy')
 antena=np.count_nonzero((tierras!=comp)&near);base=np.count_nonzero((comp!=h)&near)
 print('anteriores m²',c.sum()*4,'extra m²',lagos.sum()*4,'afectaría',antena,base,flush=True)
 # Desvanecer la edición antes de las geometrías de arroyo o de una pieza de grava que soporta objetos.
 guard=ndi.distance_transform_edt(~near)
 w=np.clip((guard-1.10)/2.10,0.,1.);w=w*w*(3-2*w)
 hh=(h+(tierras-h)*w).astype('f')
 print('nodos retiro',int((hh!=tierras).sum()),round(np.max(abs(hh-tierras)),3))
 np.savez_compressed(C/'zonasv.npz',agua=total,real=area,orillas=peq,respeto=near)
 np.save(C/'hj.npy',hh)
@lru_cache(1)
def vigente():
 with np.load(C/'zonasv.npz')as r:return {k:r[k]for k in r.files}
def actualiza():
 mascara2()['agua']=vigente()['agua']
 g=vigente()['agua'];r=ndi.maximum_filter(g,3)[::3,::3]
 agua[:]=np.minimum(agua,ndi.distance_transform_edt(~r)*6)
 grilla.cache_clear();pistas.cache_clear();asfaltada.cache_clear()
def terreno():return np.load(C/'hj.npy')
if __name__=='__main__':recalcular()
