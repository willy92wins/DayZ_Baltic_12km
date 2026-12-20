from territorio_detalle import *
def grupo_lineas(ls0,k=12):
 # Trocear evita que una envolvente de 3 km convierta la consulta espacial en un producto cartesiano.
 todas=[]
 for l in ls0:
  t=np.asarray(l)
  if len(t)<2 or leng(np.diff(t,axis=0)).sum()<.01:continue
  for i in range(0,len(t)-1,k):
   p=t[i:i+k+1]
   if len(p)>1 and leng(np.diff(p,axis=0)).sum()>.00001:todas.append(sh.LineString(p))
 return sh.STRtree(todas)
@lru_cache(75)
def planta_modelo(m):
 a=od.ODOL.from_bytes(recurso(ns[m]),strict=True)
 p=next(l for l in a.lods if abs(l.resolution-1.e13)<1.e7)
 v=np.array([xyz(q)for q in p.vertices])+centros[m]
 return v
@lru_cache(1)
def arbol():return cKDTree(xz)
def objetos_cerca(paso,lado,xz0=None):
 d=catarr('radio')[mi]*np.linalg.norm(ob['matrix'][sel,:3],axis=1)
 mask=np.zeros(len(sel),bool)
 a0=arbol()if xz0 is None else cKDTree(xz0)
 for n,p in enumerate(paso):
  if not len(p):continue
  r=cKDTree(np.asarray(p)).sparse_distance_matrix(a0,lado+14,output_type='ndarray')
  idx=r['j']; mask[idx[r['v']<lado+1.6+d[idx]]]=True
 return np.flatnonzero(mask)
def silueta(jj,pts=None,max_alt=2.75):
 if pts is None:pts=raices[jj]
 out=np.empty(len(jj),object);loc=mi[jj]
 for m in np.unique(loc):
  v=planta_modelo(int(m));w=np.flatnonzero(loc==m)
  for j0 in range(0,len(w),1400):
   ix=w[j0:j0+1400];j=jj[ix]
   r=ob['matrix'][sel[j],:9].reshape(-1,3,3).astype(float)
   pf=np.einsum('ij,kjl->kil',v,r)
   # Orientación real y escala individual. Proyección conservadora desde la raíz hasta la altura de paso.
   idx,iu=np.where((pf[:,:,1]<=max_alt)&(pf[:,:,1]>=-1.6))
   if len(np.unique(idx))!=len(j):
    ks=np.setdiff1d(np.arange(len(j)),np.unique(idx))
    idx=np.r_[idx,ks];iu=np.r_[iu,np.argmin(abs(pf[ks,:,1]),axis=1)]
    s=np.argsort(idx);idx=idx[s];iu=iu[s]
   samples=pf[idx,iu,::2]+pts[ix[idx],::2]
   out[ix]=sh.convex_hull(sh.multipoints(samples,indices=idx))
 return out
def distancias(tree,geom,maxd):
 i,d=tree.query_nearest(geom,max_distance=maxd,return_distance=True,all_matches=False)
 dist=np.full(len(geom),999.);dist[i[0]]=d
 return dist
def buscar(casos,radio,tree,altura_y=2.75,border=.0):
 ix=objetos_cerca(casos,radio+border)
 huella=silueta(ix,max_alt=altura_y)
 a=distancias(tree,huella,radio+.7)
 b=distancias(tree,sh.points(xz[ix]),radio+1.)
 j=(a<radio)|(b<radio+.13)
 return dict(ix=ix[j],libre=a[j],centro=b[j])
@lru_cache(1)
def ejes_arbol():return grupo_lineas(ejes.values())
@lru_cache(1)
def ferro_arbol():return grupo_lineas(atlas['tracks'],3)
def examinar():
 lk=np.vstack([equi(p,1.3)for p in ejes.values()])
 asignados={}
 for nombre,gr,margen,sitio,altura_y,borde in [
  ('suelo',np.array_split(lk,24),1.85,ejes_arbol(),2.85,.0),
  ('ferrocarril',np.array_split(np.vstack([equi(p,1.4)for p in atlas['tracks']]),20),3.,ferro_arbol(),3.4,.0),
  ('firme',np.array_split(np.unique(fisico()[:,:,::2].reshape(-1,2),axis=0),32),.58,obras(),4.25,4.2)]:
  dato=buscar(gr,margen,sitio,altura_y,borde)
  ix=dato['ix'];zona=celda(*xz[ix].T)
  print(nombre,len(ix),Counter(tipos[ix].tolist()),'intersecta',int(np.count_nonzero(dato['libre']<.01)),'zona humeda',int(hum[zona].sum()),'toca agua',int((agua[zona]<3).sum()),'reser',int(rv[zona].sum()),flush=True)
  asignados.update({nombre+'_'+k:v for k,v in dato.items()})
 np.savez_compressed(C/'alertas.npz',**asignados)
if __name__=='__main__':examinar()
