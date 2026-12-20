from revisar import *
from dibujo import *
def forma():
 h1=np.load(P/'SA1.npy');h3=np.load(P/'SA3.npy')
 h=h3.copy()
 m=np.mgrid[0:2048,0:2048][1]*6
 # Maintain the width at the old fork and avoid the very narrow throat near the eastern roots.
 h[m>6102]=h1[m>6102]
 for z in range(4404,4423,6):
  for x in range(6114,6145,6):
   q=where(x,z)
   h[q]=h3[q]
 return h
def describir(k,h):
 a,b=[river(d,k,h)for d in dbs];w=a.intersection(b)
 for y in [0,.60]:
  q=w.buffer(-y);left,right=sides(q,k)
  print(k,y,[(np.round(v.bounds,2).tolist(),round(v.area,2))for v in components(q)[:4]],round(left.distance(right),3))
  if left.distance(right)>0:print('corte',[list(r.coords)for r in nearest_points(left,right)])
  print('ends',[round(Point(casos[k][t]).distance(p),2)for t,p in zip(('ini','fin'),[left,right])])
 print('giro',mark(k,h))
def remate():
 for k in ('SA','LE'):
  h=np.load(P/'LE3.npy')if k=='LE'else forma()
  if k=='SA':
   print('tercera');describir(k,np.load(P/'SA3.npy'))
   print('tercera suavizada');describir(k,h)
  result,w=gapsAll(k,h,dbs)
  print(k,'ok',wetcheck(k,w,.60))
  np.save(P/(k+'ok.npy'),h)
  save(P/(k+'ok.json'),result)
  print('medidas',k,mark(k,h))
if __name__=='__main__':remate()
