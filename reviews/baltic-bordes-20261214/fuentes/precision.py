from arcos import *
from revisar import dbcompiled
db,_,_=dbcompiled(P/'bordes')
k='Z1';i=ids0[k]
for j,d in enumerate(db):
 o=initial(k,j)
 w0=river(dbs[j],k)
 q=river(d,k)
 cover=sh.union_all(sh.polygons(np.load(P/'bordes'/(str(i)+'.npy'))[:,:,::2]))
 def report(old,new):
  real=old.difference(new.buffer(.00015)).union(new.difference(old.buffer(.00015)))
  out=real.difference(cover.buffer(.0001))
  print('residuo',j,old.symmetric_difference(new).area,out.area,out.bounds,out.distance(cover))
  if out.area:print(out.wkt[:330])
 report(o,w0);report(o,q)
 a,b=crop(k,d)
 idx=sh.distance(sh.points(b[:,:,::2].mean(1)),cover)
 # Existing order preserved, only the newly added triangles are removed.
 v=np.load(P/'bordes'/(str(i)+'.npy'))
 hits=cKDTree(v[:,:,::2].mean(1)).query(b[:,:,::2].mean(1))[0]<.00001
 print('nuevos',hits.sum(),len(v));assert hits.sum()==len(v)
 identical=wet(a,grid,b[~hits],win[k])
 report(o,identical);report(identical,q)
