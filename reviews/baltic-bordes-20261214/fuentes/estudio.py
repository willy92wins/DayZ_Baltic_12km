from medidas import *
from shapely.ops import nearest_points
mPrev=Path(os.environ['PREV_M'])
ev=R.parent/'evidence/regional-foundation-v1'
fairlines=[shape(f['geometry'])for f in read(ev/'fairways-main-game.json')['features']]
fair=sh.union_all(fairlines)
if __name__=='__main__':
 for k,x,z,r in [('LE',5668.,5372.,8),('Z1',1427.,1158.,5)]:
  pt=Point(x,z)
  print(k,win[k],round(fair.distance(pt),3),[p.wkt for p in nearest_points(pt,fair)],land.distance(pt),near(wood,x,z,r+2)[:10])
  row=[]
  for tag,mask in fixed.items():
   lock=blocked(win[k],mask)
   if not lock.is_empty and lock.distance(pt)<16:print(tag,lock.distance(pt),lock.intersection(sh.box(x-r,z-r,x+r,z+r)).simplify(.01).wkt[:392])
  for i,d in enumerate(dbs):
   w=initial(k,i);core=components(w)[0]
   print(k,i,core.exterior.intersection(sh.box(x-r,z-r,x+r,z+r)).simplify(.029).wkt[:1000])
   for tag in ['laminas','lechos']:
    h,ids=d.local(tag,x,z,r,ids=True)
    for j in np.unique(ids):
     t=h[ids==j]
     if not len(t):continue
     print(tag,j,model(j),*[round(v,2)for v in [t[:,:,1].min(),t[:,:,1].max()]])
  maskgrid(k,int(x-10)//6*6,int(x+11),int(z-9)//6*6,int(z+12)//6*6)
  show(k,grid,x,z,r,412,dbs[1],True).save(P/(k+'a.png'))
