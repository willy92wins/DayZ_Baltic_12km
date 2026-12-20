from huella import *
from caras import Visual
import shapely.ops as ops
# Visually followed reaches. Tuple indices refer to decreasing wetted area, not to the nearest pond.
cases={5:[0,1],17:[0,2],19:[0,2],20:[1,4,0],27:[1,0],43:[2,0],44:[2,1],53:[1,0],54:[0,2],66:[1,0],73:[0,1],82:[1,2,3,0],83:[1,0],86:[0,1],100:[1,0],101:[4,1,5,0],105:[0,1]}
def nearest(a,b,v,w,t):
 p,q=ops.nearest_points(a,b)
 xy=np.array([p.coords[0],q.coords[0]])
 ds=lamina(t,xy)
 for i,c in enumerate([a,b]):
  if ds[i]<0:
   p1=ops.nearest_points([p,q][i],c.buffer(-.018))[1]
   if not p1.is_empty:ds[i]=lamina(t,np.array([p1.coords[0]]))[0]
 def val(h):
  cand=components(h)
  return [min(cand,key=lambda g:-g.intersection(g0).area)for g0 in [a,b]]
 x,y=val(v)
 return a.distance(b),x.distance(y),xy,ds
def tabla():
 db=Visual('contacto')
 for n,ids in cases.items():
  g=next(p for p in zones1 if p[0]['n']==n)
  a=components(readw(n)[0]);v,s=readw(n,'vista')
  bb=bounds(g,96)
  t=db.local('laminas',*bb);tc=area(t)
  for i,j in pairwise(ids):
   c,d,xy,z=nearest(a[i],a[j],v,None,t)
   print(n,i,j, 'h/v',round(c,3),round(d,3),'cotas',z.round(2),'de',xy.round(1).ravel(),'sin lam',round(sh.LineString(xy).difference(tc).length,2))
if __name__=='__main__':tabla()
