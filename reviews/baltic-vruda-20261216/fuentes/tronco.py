from comuna import *
def medir(i):
 a=read(D/'comuna.json')
 x,y,z=pose(i)[3];o=odol(i)
 roads=[]
 for j in a['modelos']:
  t=triangles(j,odol(j).lods[0],lambda q:'concrete' in q)
  ll=t.min(1);hh=t.max(1);sel=(ll[:,0]<x+2)&(ll[:,2]<z+2)&(hh[:,0]>x-2)&(hh[:,2]>z-2)
  if sel.any():
   print(j,t[sel][:,:,1].min(),t[sel][:,:,1].max(),t[sel].shape)
   roads.append(t[sel])
 t=np.vstack(roads)
 poly=sh.polygons(t[:,:,::2])
 footprint=sh.union_all(poly[sh.area(poly)>1e-8],grid_size=.00001)
 p=sh.Point(x,z)
 near=sh.shortest_line(p,footprint)
 print('modelo',model(i),'origen',near)
 a,b=near.coords;direction=np.subtract(a,b);direction/=np.linalg.norm(direction)
 print('vector exterior',direction)
 vis=triangles(i,o.lods[0],lambda q:'trunk' in q)
 geo=triangles(i,o.lods[4],lambda q:True)
 def d0(f):
  if sh.is_empty(f):return None
  return [round(float(np.min(np.subtract(np.asarray(sh.get_coordinates(f)),b)@direction)),3),round(float(sh.distance(f,footprint)),3),round(float(sh.area(sh.intersection(f,footprint))),4)]
 info=[]
 for level in np.unique(np.round(np.r_[np.arange(2.1,3.8,.1),np.quantile(t[:,:,1],[0.,.05,.5,.95,1.])],4)):
  v=section(vis,level);g=section(geo,level)
  row=dict(y=float(level),visible=d0(v),contacto=d0(g))
  print(row['y'],row['visible'],row['contacto']);info.append(row)
 save(D/'tronco.json',dict(id=i,origen=[x,y,z],vector=direction.tolist(),secciones=info))
if __name__=='__main__':medir(17008414)
