from lente_v import *
def ray(o,d,vs):
 a=vs[:,0]
 e1=vs[:,1]-a;e2=vs[:,2]-a
 q=np.cross(d,e2)
 det=(e1*q).sum(1)
 inv=np.zeros_like(det)
 valid=np.abs(det)>1.e-10
 inv[valid]=1./det[valid]
 u=((o-a)*q).sum(1)*inv
 r=np.cross(o-a,e1)
 v=(r*d).sum(1)*inv
 dd=(r*e2).sum(1)*inv
 return np.where((u>=-1.e-7)&(v>=-1.e-7)&(u+v<=1.0000001)&valid&(dd>.008),dd,np.inf)
def interceptar(k,vista):
 vis=Visor(k)
 tx={u:n for n,u in vis.M.items()}
 vs=vis.q[vis.tris[:,:3]]
 for n in vista:
  o,x,_=read(F/'camaras.json')[k][n]
  d=unit(np.subtract(x,o));dep=ray(o,d,vs[:,:,:3])
  print(n,'cam',o,'dest',x)
  for j in np.argsort(dep)[:5]:
   if np.isfinite(dep[j]):print(round(dep[j],2),tx[vis.tris[j,3]].split('/')[-1],np.round(o+d*dep[j],2),np.round(vs[j,:,3:5].flatten(),2))
if __name__=='__main__':interceptar(sys.argv[1],sys.argv[2:])
