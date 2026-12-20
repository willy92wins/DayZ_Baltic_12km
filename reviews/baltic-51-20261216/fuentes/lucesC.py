from arbolN import *
from scipy.spatial import cKDTree
def plant(n):return '/plants' in n or '/vegetation/'in n
def obs(k):
 R,p,q,rr,(top,rd,slope)=parts(k)
 street=sh.union_all(sh.polygons(rd[:,:,::2])).buffer(.003)
 stock=[int(v['ids'])for v in R if plant(names[v['model']])]
 s=[]
 for i in stock:
  x,h,z=pose(i)[-1];dist=sh.Point(x,z).distance(street)
  if dist>6.3:continue
  o=odol(i)
  a=[]
  for t in (o.lods[0],next((l for l in o.lods if abs(l.resolution-1e13)<1e9),None)):
   if t is None or not len(t.vertices):a.append([0,0,0]);continue
   v=np.asarray([xyz(q)for q in t.vertices])@pose(i)[:3]+pose(i)[-1]
   m=(v[:,1]>min(rd[:,:,1].ravel())-.28)&(v[:,1]<max(rd[:,:,1].ravel())+3.45)
   if not m.any():a.append([0,0,0]);continue
   v=v[m];qx=v[:,::2];height=calc(rd,qx)
   obs=v[:,1]-height;hit=(obs>-.04)&(obs<3.36)
   depth=sh.distance(street.boundary,sh.points(qx[hit]))
   a.append([int(hit.sum()),round(float(depth.max(initial=0)),2),round(float(obs[hit].max(initial=0)),2)])
  if sum(w[0]for w in a) or dist<.94:
   x,z=root(i)[::2]
   loc=sh.Point(x,z);s.append([i,Path(model(i)).name[:19],round(loc.distance(street)-loc.distance(street.boundary)if loc.intersects(street)else loc.distance(street),2),*a])
 print('encuentros',len(s))
 for t in s:print(t)
if __name__=='__main__':aplicar();obs('COMUNA');obs('A120')
