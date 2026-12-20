import numpy as np
import shapely as sh
from geometria import eq
import formas as fj
def parts(t,tol=1.e-6):
 above=np.ones(len(t),dtype=bool)
 loc=t-[8433,6,7560];p,ix=np.unique(loc.reshape(-1,3),axis=0,return_inverse=True)
 ix=ix.reshape(-1,3)
 coef=eq(loc);poly=sh.polygons(loc[:,:,::2])
 ar=sh.area(poly)
 def legal(group):
  vertices=p[ix[group].ravel()]
  if np.max(vertices[:,None,1]-vertices[:,::2]@coef[group,:2].T-coef[group,2])>tol:return False
  return sh.MultiPoint(vertices[:,::2]).convex_hull.area-sum(ar[group])<1.e-8
 # Greedy convex partition, no changes to any facet of the upper boundary.
 edge={};adj=[set() for _ in ix]
 for i,row in enumerate(ix):
  for a,b in zip(row,np.roll(row,1)):
   key=(min(a,b),max(a,b))
   if key in edge:
    j=edge[key]
    adj[i].add(j);adj[j].add(i)
   edge[key]=i
 def partition(order):
  used=set();ret=[]
  for i in order:
   if not above[i] or i in used:continue
   core=[i];neigh=adj[i].copy();used.add(i)
   while True:
    for j in sorted(neigh-used,key=lambda q:(not above[q],abs(q-i))):
     if legal(core+[j]):
      used.add(j);core.append(j);neigh.update(adj[j]);break
    else:break
   ret.append(core)
  return ret
 return min([partition(order)for order in [range(len(t)),range(len(t)-1,-1,-1),np.arange(len(t)).reshape(-1,6)[:,[0,5,4,1,2,3]].ravel()]],key=len)
def blocks(lod,faces,pos,depth=.19):
 groups=parts(faces,1.e-8)
 assert sorted(i for group in groups for i in group)==list(range(len(faces)))
 for group in groups:
  v,f=np.unique(faces[group].reshape(-1,3),axis=0,return_inverse=True)
  f=f.reshape(-1,3)
  m=len(v);low=v.copy();low[:,1]=v[:,1].min()-depth
  facets=[tuple(q)for q in f]+[tuple(q+m)for q in f]
  edges={}
  for row in f:
   for a,b in zip(row,np.roll(row,1)):
    key=min(a,b),max(a,b)
    edges[key]=edges.get(key,0)+1
  assert max(edges.values())<=2
  for (a,b),n in edges.items():
   if n==1:facets.append((a,b,b+m,a+m))
  pts=np.vstack([v,low])-pos
  # Each face is planar. Every vertex must be in the inner half-space, regardless of winding.
  for indices in facets:
   a,b,c=pts[list(indices[:3])]
   normal=np.cross(b-a,c-a);normal/=np.linalg.norm(normal)
   d=(pts-a)@normal
   assert abs(d[list(indices)]).max()<1.e-7 and min(d.max(),-d.min())<1.e-7
  fj.block(lod,pts,facets,'',component=True)
 print('componentes de grava',len(groups),'triángulos',len(faces))
