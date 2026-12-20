from remateQ import *
def comp(i):
 p=D/'Q/geo'/f'{i}.npz'
 if not p.exists():return originalN(i)
 with np.load(p)as f:return [f[k]for k in f.files]
def disen(i):
 return geom(i,odol(i))if i==16828861 else [v for v in np.load(Q25/f'{i}.npz').values()]
def juntas(idx,details=False):
 seq=[id_prev,*newIds,id_next]
 stats=[]
 for i,j in zip(seq,seq[1:]):
  oldA,oldB=[disen(n)[idx].reshape(-1,3)for n in (i,j)]
  a,b=[comp(n)[idx].reshape(-1,3)for n in (i,j)]
  dist,c=cKDTree(a).query(oldA)
  guard=cKDTree(oldB).query(oldA)[0]<.000001
  d=cKDTree(b).query(a[c[guard]])[0]
  poly0,poly1=[sh.union_all(sh.polygons(comp(n)[idx][:,:,::2]))for n in (i,j)]
  q=poly0.distance(poly1)
  rec=dict(modelos=[i,j],salto_m=float(d.max(initial=0.)),vertices=int(len(np.unique(oldA[guard],axis=0))),separacion_m=q,solape_m2=poly0.intersection(poly1).area)
  if details:print(i,j,'max',rec['salto_m'],'v',rec['vertices'],'gap',q,'area',rec['solape_m2'])
  stats.append(rec)
 return stats
def test():
 for idx in (1,3):
  st=juntas(idx,True)
  t=np.vstack([comp(n)[idx]for n in [id_prev,*newIds,id_next]])
  poly=sh.union_all(sh.polygons(t[:,:,::2]))
  print(idx,'piezas',len(sh.get_parts(poly)),poly.length,'area',poly.area)
  for size in [.000001,.000002,.00001,.001]:
   a=sh.union_all(sh.polygons(t[:,:,::2]),grid_size=size)
   print(size,len(sh.get_parts(a)),a.length,a.area-poly.area)
if __name__=='__main__':test()
