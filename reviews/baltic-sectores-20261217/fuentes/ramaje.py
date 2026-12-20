from paso_limpio import *
@lru_cache(75)
def ramilla(m):
 a=od.ODOL.from_bytes(recurso(ns[m]),strict=True)
 lod=a.lods[0]
 v=np.array([xyz(q)for q in lod.vertices])+centros[m]
 # Reducir el coste conservando las siluetas a varias alturas.
 from scipy.spatial import ConvexHull
 b=[]
 for l,u in zip([-.3,.2,.6,1.,1.45,1.9,2.4,3.1,3.7],[.2,.6,1.,1.45,1.9,2.4,3.1,3.7,5.]):
  w=v[(v[:,1]>=l)&(v[:,1]<u)]
  if len(w)>5 and np.linalg.matrix_rank(w-w[:1])>=2:w=w[ConvexHull(w[:,::2],qhull_options='QJ').vertices]
  if len(w):b.append(w)
 return np.vstack(b)if b else np.zeros((1,3))
def bajo(jj,alt=2.35):
 out=np.empty(len(jj),object);loc=mi[jj]
 for m in np.unique(loc):
  v=ramilla(int(m));w=np.flatnonzero(loc==m)
  for j0 in range(0,len(w),1000):
   ix=w[j0:j0+1000];j=jj[ix]
   r=ob['matrix'][sel[j],:9].reshape(-1,3,3).astype(float)
   pf=np.einsum('ij,kjl->kil',v,r)
   pf=np.concatenate([np.zeros((len(pf),1,3)),pf],axis=1)
   idx,iu=np.where((pf[:,:,1]<=alt)&(pf[:,:,1]>=-.2))
   samples=pf[idx,iu,::2]+xz[j[idx]]
   out[ix]=sh.convex_hull(sh.multipoints(samples,indices=idx))
 return out
def aproximar():
 gs=peatonal();tr=grupo_lineas(gs.values());road=obras()
 old=ejes_arbol()
 pp=np.vstack([equi(p,1.6)for p in gs.values()]);ix=objetos_cerca(np.array_split(pp,12),2.7)
 print('sendero',len(ix),flush=True)
 a=distancias(tr,bajo(ix),.6)
 va=ix[a<.41]
 pe=np.vstack([equi(p,1.7)for p in ejes.values()]);ie=objetos_cerca(np.array_split(pe,18),2.76)
 print('legado',len(ie),flush=True)
 b=distancias(old,bajo(ie),1.25)
 vb=ie[b<1.04]
 maskv=mascara2()['vial'];wf=ndi.maximum_filter(maskv,11)
 ir=np.flatnonzero(wf[grid(*xz.T)]);print('vías',len(ir),flush=True)
 c=distancias(road,bajo(ir,3.4),.84)
 ptas=ir[c<.028]
 u=asfaltos()
 tx,z=u.tree.query_nearest(sh.points(xz[ptas]),all_matches=False)
 new=ptas[(u.t[z,:,1].mean(1)-raices[ptas[tx],1])<2.8]
 print('bajo',len(va),len(vb),len(new),Counter(tipos[new].tolist()),flush=True)
 np.savez_compressed(C/'ramas.npz',senda=va,tierra=vb,firme=new)
if __name__=='__main__':aproximar()
