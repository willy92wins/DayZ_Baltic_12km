from estudio import *
import shapely.ops as ops
ref0=ev.parent/'v30-offline-followup-2026-10-02/corridors.geojson'
ref1=ev.parent/'v30-delta-fairways-2026-10-02/axes-corridors.geojson'
assert sha(ref0)=='28866a8cf6ff57f2f825228046164ef939bc22bca9948eb96fe2463da46af343'
def pieces(p):
 return [shape(f['geometry'])for f in read(p)['features']if f['properties'].get('kind','corridor24m')=='corridor24m']
channels=pieces(ref0)+pieces(ref1);p9=sh.union_all(channels)
def guard(k):
 return blocked(win[k],np.logical_or.reduce([v for s,v in fixed.items() if s!=('navegable' if k=='LE' else 'isla')]))
if __name__=='__main__':
 for k,x,z in [('LE',5667.708,5372.292),('Z1',1426.257,1158),('Z1',1428,1159.408)]:
  pt=Point(x,z);s=guard(k)
  print(k,len(channels),round(pt.distance(p9),3),[q.wkt for q in nearest_points(p9,pt)],'apoyo',round(pt.distance(land),3),'otros',round(pt.distance(s),3))
  print('contorno',p9.intersection(sh.box(x-6,z-6,x+6,z+6)).simplify(.01).wkt[:284])
  for d in dbs:
   a,b=crop(k,d)
   print('y',d.visible,heights(a,np.array([[x,z]])),heights(b,np.array([[x,z]])),suelo(grid,x,z))
