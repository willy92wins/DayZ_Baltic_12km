from punto import *
def west():
 g=grid.copy()
 for x,z,y in [(1422,1158,2.50),(1422,1164,2.34),(1428,1164,2.46)]:g[where(x,z)]=y
 return g
if __name__=='__main__':
 g=west()
 t,b=crop('Z1',dbs[0])
 sq=np.array([[1414,2.65,1158],[1428,2.65,1158],[1428,2.65,1169],[1414,2.65,1169]])
 empty=sh.box(1414,1158,1428,1169)
 u=np.vstack((t,sq[[[0,1,2],[0,2,3]]]))
 w=wet(u,g,b,win['Z1']);a=initial('Z1',0)
 dt=w.difference(a);wt=blocked(win['Z1'],fixed['humedal'])
 print('wet changes',dt.intersection(wt).simplify(.001).wkt[:490],dt.intersection(wt).area)
 print('new',dt.simplify(.04).wkt[:750])
 print('dist',sides(w,'Z1')[0].distance(sides(w,'Z1')[1]))
 print('ancho',[(d,sides(w.buffer(-d),'Z1')[0].distance(sides(w.buffer(-d),'Z1')[1])) for d in (.5,.65,.95,1.2)])
 for i in pool:
  if np.linalg.norm(pose(i)[3,::2]-[1428,1158])>64:continue
  if model(i).startswith('dz/'):continue
  if (fijos['model']==pool[i]['model']).sum()==1:print(i,model(i).split('/')[-1],pose(i)[3].round(2).tolist(),len(obj(i).lods[0].faces))
 print('wet-near',[(p.bounds,p.area)for p in sh.get_parts(wt.intersection(sh.box(1412,1145,1444,1174)))])
 print('listo')
