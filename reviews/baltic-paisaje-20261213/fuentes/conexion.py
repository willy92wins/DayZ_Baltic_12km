from nuevoagua import *
from shapely.geometry import Polygon, Point
def terr(g,x,z):
 rows=[]
 for j in range((x-47)//6,(x+47)//6+1):
  for i in range((z-51)//6,(z+51)//6+1):
   a,b,c,d=[[u*6,float(g[2047-v,u]),v*6] for u,v in [(j,i+1),(j+1,i+1),(j,i),(j+1,i)]]
   rows.extend([[a,b,d],[a,c,d]])
 return np.array(rows)
def eq(t):
 x=t[:,:,0];z=t[:,:,2]
 return np.linalg.solve(np.stack([x,z,np.ones_like(x)],axis=2),t[:,:,1,None])[:,:,0]
def wetfaces(t,g,center):
 # Exact intersection in XZ of each pair of water/terrain triangles, then clip to the positive water column.
 terrain=terr(g,*center)
 water=sh.polygons(t[:,:,::2]);sel=sh.area(water)>1.e-7
 water=water[sel];t=t[sel]
 floor=sh.polygons(terrain[:,:,::2]);ai,bi=sh.STRtree(floor).query(water,predicate='intersects')
 shapes=sh.intersection(water[ai],floor[bi])
 plane=eq(t)[ai]-eq(terrain)[bi]
 regions=[]
 for k in np.flatnonzero(sh.area(shapes)>1.e-8):
  q=sh.get_coordinates(shapes[k])[:-1]
  sig=q@plane[k,:2]+plane[k,2]
  if sig.max()<=0:continue
  if sig.min()>=0:regions.append(shapes[k]);continue
  vertices=[]
  for j in range(len(q)):
   if (sig[j-1]>0)!=(sig[j]>0):vertices.append(q[j-1]+(q[j]-q[j-1])*sig[j-1]/(sig[j-1]-sig[j]))
   if sig[j]>0:vertices.append(q[j])
  if len(vertices)>=3:regions.append(Polygon(vertices))
 return sh.union_all(regions,grid_size=.00001)
def connected(wet,p,q,margin=0):
 if margin:wet=wet.buffer(-margin,quad_segs=12)
 return any(v.covers(Point(p)) and v.covers(Point(q))for v in sh.get_parts(wet))
def lengths(g):
 report={}
 for k,(x,z) in enumerate(markers):
  t,t2,bed=capas(Q,x,z)
  name=['Pliussa','Tosna'][k]
  p,q=[((2004.,5104.),(2022.,5157.)),((10042.,8606.),(10068.,8576.))][k]
  old=wetfaces(t,base,(x,z));new=wetfaces(t2,g,(x,z))
  print(name,'conectado',connected(old,p,q),connected(new,p,q),[new.distance(Point(s))for s in (p,q)])
  extra=new.difference(old)
  assert connected(new,p,q)and not connected(old,p,q)
  # Lower bound on geometric width from isotropic erosions. Not a boat path or a physics claim.
  clear=max(float(d) for d in np.arange(0.,2.55,.05) if connected(new,p,q,d))
  assert clear>.20
  body=area(t2)
  change=new.symmetric_difference(old)
  outer=body.boundary.intersection(sh.box(x-30,z-33,x+30,z+28))
  exposed=new.intersection(outer).difference(old.buffer(.001))
  print('ensanche',round(extra.area,2),'radio',clear,'orilla expuesta nueva',exposed.length,'pérdida',old.difference(new).area)
  data=dict(origen=p,destino=q,antes=False,ahora=True,radio_geometrico_m=round(clear,2),ganancia_local_m2=round(extra.area,3),perdida_m2=round(old.difference(new).area,6),borde_expuesto_m=round(exposed.length,6))
  if k:
   a,b=finales();s=np.linspace(0,1,1201)
   seam=a[None,:]+s[:,None]*(b-a)[None,:]
   ds=seam[:,1]-suelo(g,seam[:,0],seam[:,2])
   lip=(ds>0)
   tip=seam[lip];width=np.linalg.norm(tip[0,::2]-tip[-1,::2])
   print('canto sumergido',width,'prof. contra terreno',ds.max())
   # Contact with still-covered outer edges at the sides, deep toe of the old gravel resp. kept buried.
   assert width>1.2 and ds[0]<0 and ds[-1]<0
   strip=bed[(bed[:,:,2].max(1)<8609)&(bed[:,:,2].min(1)>8596)]
   boundary=area(strip).boundary
   points=sh.get_coordinates(sh.segmentize(boundary,.02))
   hw=lamina(strip,points)
   gap=suelo(g,points[:,0],points[:,1])-hw
   outside=np.linalg.norm(points-a[::2],axis=1)<.01
   toe=(hw<1.01)&(hw>0)
   print('pie',len(strip),toe.sum(),np.min(gap[toe]))
   assert np.min(gap[toe])>0
   data.update(ancho_mojado_en_union=round(width,3),pie_grava_enterrado_m=round(float(np.min(gap[toe])),3),cotas=[1.40,1.45])
  else:data.update(cotas=[2.45,2.45])
  report[name]=data
 save('conexion.json',report)
if __name__=='__main__':lengths(np.load('definitivo.npy'))
