from patasC import *
import shapely as sh
@lru_cache(None)
def parts(k):
 R,ids,p,q=localroads(k,60.)
 rr={};b={}
 for i in ids:
  o=odol(i)
  if not len(o.lods[0].faces):continue
  if '/pavement/'not in model(i):continue
  a=triangles(i,o.lods[0],grava);rd=triangles(i,o.lods[-1],lambda t:'asphalt'in t)
  solid=triangles(i,o.lods[0],lambda t: not grava(t))
  if len(rd)or len(solid):rr[i]=(solid,rd,a)
 print('activos',len(rr),flush=True)
 tr=[np.vstack(x)for x in zip(*rr.values())]
 return R,p,q,rr,tr
def roads(k):
 R,p,q,rr,tr=parts(k)
 solid,rd,a=tr
 street=sh.union_all(sh.polygons(rd[:,:,::2])).buffer(.012)
 print(k,'area',street.area)
 V=[v for v in R if ('/plants' in names[v['model']] or '/vegetation/'in names[v['model']])]
 s=[]
 for v in V:
  x,h,z=v['matrix'][9:12];loc=sh.Point(x,z)
  dist=loc.distance(street)
  if loc.intersects(street):dist=-loc.distance(street.exterior)if street.geom_type=='Polygon'else -loc.distance(street.boundary)
  if dist<.96:s.append([int(v['ids']),Path(names[v['model']]).name[:18],round(dist,2),np.round([x,z],1).astype(float).round(1).tolist()])
 print('plantas',len(V),len(s),sorted(s,key=lambda r:r[2])[:9])
 for i,(road,contact,slope)in rr.items():
  if not len(slope):continue
  wh=lens(slope.mean(1)[:,::2]-q[::2])<19
  if not wh.any():continue
  g=slope[wh];vec=np.cross(g[:,1]-g[:,0],g[:,2]-g[:,0])
  print(i,len(slope),np.round(pos(i),2).tolist(),np.round(g.min((0,1)),2).tolist(),np.round(g.max((0,1)),2).tolist(),np.round(np.percentile(lens(vec[:,::2])/np.maximum(.00001,abs(vec[:,1])),[50,95]),2).tolist(),max(abs(slope[:,:,1]-alturas(slope[:,:,0],slope[:,:,2])).ravel()).round(2))
 return street
if __name__=='__main__':aplicar();roads('COMUNA');roads('A120')
