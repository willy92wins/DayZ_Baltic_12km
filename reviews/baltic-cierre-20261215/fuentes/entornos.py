from bordes import *
from shapely.ops import nearest_points
areas={'T':(11420,6780,106),'A':(11374,6747,45),'B':(11464,6807,49),'S':(8431,7565,36),'Z':(1433,1157,16),'L':(5664,5394,32),'V':(4762,5628,38),'Y':(3358,3209,38)}
def extent(p):return [round(float(z),2)for z in p.bounds]
def analyse(n,h=grid,ds=dbs):
 box=areas[n]
 result=[]
 for j in (1,0):
  a=ds[j];xy=box[:2]
  plan(a,h,*box,680).save(P/(n+str(j)+'.png'))
  if n=='T':continue
  w=river(a,'Z1',h,box)
  p=components(w)
  print(n,j,len(p),[(round(v.area,3),extent(v)) for v in p[:5]])
  (P/(n+str(j)+'.wkb')).write_bytes(sh.to_wkb(w))
  for i,t in enumerate(p[:4]):
   q=components(t.buffer(-.25))
   if t.area>=3:print(' .25',[(round(u.area,2),extent(u))for u in q[:4]if u.area>2])
  result.append(w)
 return result
if __name__=='__main__':
 for n in sys.argv[1:]:analyse(n)
