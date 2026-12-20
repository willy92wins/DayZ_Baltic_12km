from contacto_litoral import *
def medir(t,coord,escala=1,mostrar=True):
 ix=np.array([cel(np.array(p))for p in coord])
 jj=ix[:,1]+2048*ix[:,0]
 lvl=np.r_[.60,.63,.64,.65,.66,.68,.682,.688,.690,.70,.72,.75,.80,.85]
 for a in lvl:
  etiqueta,num=ndi.label(t<a,tri)
  t2,n2=ndi.label(t>=a,tri)
  sig=np.bincount(etiqueta.ravel());dry=np.bincount(t2.ravel())
  info=[]
  for i0 in jj:
   vec=i0+HX
   g=set(etiqueta.flat[vec])-{0};d=set(t2.flat[vec])-{0}
   info.append(([int(sig[i])for i in g],[int(dry[i])for i in d]))
  print(a,num,n2,info,flush=True)
def inspeccionar():
 t=np.load(D/'N1/altura_prueba.npy');a=np.load(RUTA/'altura_prueba.npy')
 medir(t,[[3144,7410],[4176,8946],[4206,9006]])
if __name__=='__main__':inspeccionar()
