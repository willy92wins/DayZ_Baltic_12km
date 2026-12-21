"""Pruebas contra el ODOL extraído del PBO y contra la ficha topográfica."""
from juego import *
from collections import Counter
import math
def run():
 verify()
 pbo=OUT/('@'+PRE)/'Addons'/(PRE+'.pbo')
 data=(BOX/'native/compiled'/(PRE+'.p3d')).read_bytes()
 assert data in pbo.read_bytes()
 od=ODOL.from_bytes(data,strict=True)
 c=od.model_info.bounding_center
 center=np.array([c.x,c.y,c.z])
 rr=next(l for h,l in zip(od.resolutions,od.lods) if np.isclose(h,ROAD))
 v=np.array([[p.x,p.y,p.z]for p in rr.vertices])+center
 area=0.;triangles=set();edges=Counter();flats=[];rampmax=0
 for face in rr.faces:
  ix=face.vertex_indices
  for i in range(1,len(ix)-1):
   t=v[[ix[0],ix[i],ix[i+1]]]
   key=[tuple(p.round(5))for p in t];canon=tuple(sorted(key))
   assert canon not in triangles
   triangles.add(canon)
   for a,b in zip(key,key[1:]+key[:1]):edges[tuple(sorted([a,b]))]+=1
   n=np.cross(t[1]-t[0],t[2]-t[0])
   assert abs(n[1])>1e-8
   area+=abs(n[1])*.5
   if -3.60<t[:,0].mean()<3.60:
    flats.extend(t[:,1].tolist())
   else:rampmax=max(rampmax,np.hypot(n[0],n[2])/abs(n[1]))
 assert abs(area-32)<.0005 and max(abs(i)for i in flats)<.00001
 assert all(n==2 or n==1 and (all(abs(abs(p[0])-5)<.00001 for p in edge) or all(abs(abs(p[2])-1.6)<.00001 for p in edge)) for edge,n in edges.items())
 with (SRC/(PRE+'.p3d')).open('rb') as f:model=py.P3D(f)
 shadow=next(l for l in model.lods if l.resolution==10000)
 edges=Counter()
 for face in shadow.faces:
  idx=[v.point_index for v in face.vertices];assert len(idx)==3;edges.update(zip(idx,idx[1:]+idx[:1]))
 assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
 for l in model.lods[:4]:
  for face in l.faces:
   a,b,c=np.array([v.uv for v in face.vertices])[:3]
   assert abs(np.linalg.det([a-b,a-c]))>1e-13
 path=OUT/'Verificacion.json';q=json.loads(path.read_text())
 q.update(road_projection_m2=area,road_triangles=len(triangles),maximum_ramp_grade=rampmax,
  flat_max_error=max(abs(i) for i in flats),shadow_closed_triangles=len(shadow.faces),shadow_compiled=any(h==10000 for h in od.resolutions),
  camera_local_XYZ=[{'ojo':[-3.4,1.55,.42],'objetivo':[.2,.19,.75]},{'ojo':[-.49,1.55,.18],'objetivo':[0,.99,1.65]}])
 path.write_text(json.dumps(q,indent=2))
if __name__=='__main__':run()

