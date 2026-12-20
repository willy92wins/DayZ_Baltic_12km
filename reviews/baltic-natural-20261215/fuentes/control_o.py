from control_s import *
def prueba(serie,i):
 cat=catalog(serie);a=obR(i);b=objnew(i,cat[i])
 adj=[obR(j)for j in (range(16820623,16820633)if i==OR else [16830418])]
 def lin(x,z):return np.meshgrid(np.arange(*x,.053),np.arange(*z,.053))
 xx,zz=lin([7504.,7511.55],[6641.8,6648])if i==OR else lin([3465.,3478.],[3028.75,3044.23])
 q=np.c_[xx.ravel(),zz.ravel()]
 res={}
 for w,g in [('vista','gravaV'),('agua','grava')]:
  r={}
  if i==OR:
   assert np.max(abs(a[w][:,:,::2]-b[w][:,:,::2]))<.0001
   assert np.max(np.abs((a[w][:,:,1]-b[w][:,:,1])-(a['vista'][:,:,1]-b['vista'][:,:,1])))<.0001
  else:assert np.max(abs(a[w]-b[w]))<.0001
  for s,v in [('antes',a),('despues',b)]:
   agua=multi([v]+adj,w);bed=multi([v]+adj,g)
   d=lamina(agua,q)-np.maximum(lamina(bed,q),suelo1(q))
   ok=d.reshape(xx.shape)>.035
   et,n=label(ok if i==OR else ok.T)
   via=(set(et[:,0])&set(et[:,-1]))-{0}
   print(i,w,s,len(via),np.sum(ok),np.min(.053*np.sum(ok,axis=0 if i==OR else 1)))
   borde=lados(v[w],agua,bed,G)
   r[s]=dict(borde=borde,pasos=len(via),mojado=int(ok.sum()))
  res[w]=r
 save(D/serie/'control.json',res)
 assert all(r['despues']['pasos']>0 and r['despues']['borde']['expuestos']<=r['antes']['borde']['expuestos'] for r in res.values())
if __name__=='__main__':prueba(sys.argv[1],int(sys.argv[2]))
