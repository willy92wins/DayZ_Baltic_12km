from tramo import *
o=obj(oid)
l=o.lods[0];prox,=l.proxies
k=prox.model.replace(chr(92),'/').lower().strip('/')+'.p3d'
child=od.ODOL.from_bytes(data(k),strict=True)
for mod in [o,child]:
 info=mod.model_info
 print('ctr',xyz(info.bounding_center),xyz(info.bbox_min),xyz(info.bbox_max),info.auto_center)
 for ll in [mod.lods[0],mod.lods[-1]]:
  v=np.array([xyz(q)for q in ll.vertices])
  if len(v):print('v',v.min(0),v.max(0),len(v))
print(k,xyz(prox.transformation.position),[(n,xyz(getattr(prox.transformation.orientation,n)).tolist())for n in ('aside','up','dir')])
print('registry',[(i,x[0]['name'])for i,x in registry.items() if i in (19397490,19397491,16817669,16817667,16817686)])
print('dims',[(x,round(suelo(grid,x,1153.36).item(),3))for x in np.arange(1424.,1431.1,.5)])
print('trees',near(wood,1428,1147,9)[:12])
