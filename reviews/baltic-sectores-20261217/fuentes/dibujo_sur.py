from revisar_cauces import *
def lamina_terreno(root):
 base=np.load(root/'altura_prueba.npy');datos={}
 for k in (s13,s14):
  o=Curso(k)
  aux=np.load(root/(k+'-lectura.npz'))
  def modelo(n):return Plano(np.vstack([o.ts[n][~np.isin(o.ix[n],o.ids)],aux[n]]))
  gv=modelo('gravaV');av=modelo('vista')
  px,pz=np.floor(o.raw.min(0)/4).astype(int)-3
  hx,hz=np.ceil(o.raw.max(0)/4).astype(int)+3
  xx,zz=np.meshgrid(np.arange(px*4+.08,hx*4,.16),np.arange(pz*4+.08,hz*4,.16))
  q=np.stack((xx.ravel(),zz.ravel()),1)
  def top(pl):return np.hstack([pl.top(v)for v in np.array_split(q,7)])
  zonas=top(av)>np.maximum(top(gv),suelo(q,base))
  zona=zonas.reshape(hz-pz,25,hx-px,25).any((1,3))
  z,x=np.meshgrid(np.arange(pz,hz),np.arange(px,hx),indexing='ij')
  datos[k]=np.c_[3071-z.ravel(),x.ravel(),zona.ravel().astype(int)]
  print(k,len(q),np.sum(zona),flush=True)
 np.savez_compressed(root/'dibujo.npz',**datos)
if __name__=='__main__':lamina_terreno(D/sys.argv[1])
