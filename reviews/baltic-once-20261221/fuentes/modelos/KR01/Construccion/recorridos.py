from juego import *
def verify_routes():
 o=ODOL.from_bytes((BOX/'native/compiled'/(PRE+'.p3d')).read_bytes(),strict=True)
 c=o.model_info.bounding_center;c=np.array([c.x,c.y,c.z])
 def level_at(h):return next(l for z,l in zip(o.resolutions,o.lods)if np.isclose(z,h))
 geo=level_at(GEOM);v=np.array([[p.x,p.y,p.z]for p in geo.vertices])+c
 parts=[]
 for s in geo.named_selections:
  if not s.name.lower().startswith('component'):continue
  idx=np.array(s.selected_vertices,int)
  if len(idx)<4:continue
  vv=v[idx];a,b=vv.min(0),vv.max(0);cent=vv.mean(0);planes=[]
  for i in s.selected_faces:
   q=v[geo.faces[i].vertex_indices];n=unit(np.cross(q[1]-q[0],q[2]-q[0]));n=n if n@(q[0]-cent)>0 else -n;planes.append([*n,n@q[0]])
  assert planes
  parts.append((a,b,np.array(planes)))
 assert len(parts)>60
 def blocked(q):
  return any((a<q+.0001).all() and (q-.0001<b).all() and (pl[:,:3]@q-pl[:,3]<.0001).all() for a,b,pl in parts)
 pts=level_at(ROAD);rv=np.array([[p.x,p.y,p.z]for p in pts.vertices])+c;tri=[rv[f.vertex_indices]for f in pts.faces]
 def floor(x,z,expected):
  hits=[]
  for q in tri:
   xy=q[:,[0,2]]
   st=np.linalg.solve((xy[1:]-xy[0]).T,[x-xy[0,0],z-xy[0,1]])
   if min(st)>=-.00002 and sum(st)<=1.00002:hits.append(q[0,1]+st@(q[1:,1]-q[0,1]))
  return min(hits,key=lambda y:abs(y-expected))
 path=np.array([(1.5,-5),(1.5,-.35),(1.5,.4),(-3,.97),(-3,2.57),(-3,5)])
 n=0
 for a,b in zip(path,path[1:]):
  for t in np.linspace(.002,.998,int(np.linalg.norm(b-a)/.10)+1):
   x,z=a+(b-a)*t;h=floor(x,z,0)
   for xo,zo in [(0,0),(.27,0),(-.27,0),(0,.22),(0,-.22)]:
    for ht in [.12,.72,1.63,1.88]:assert not blocked(np.array([x+xo,h+ht,z+zo])),(x,z,h,xo,zo,ht)
   n+=1
 # Occupied control inside the same rear facade.
 assert blocked(np.array([-4.15,1.14,4.49]))
 cams=[]
 for tag,x,z,target in [('paso',1.50,-2.43,(4.80,1.57,1.73)),('detalle_taller',3.31,.53,(5.62,1.07,.75))]:
  h=floor(x,z,0);p=np.array([x,h+1.55,z])
  for dx,dz in [(0,0),(.2,0),(-.2,0),(0,.2),(0,-.2)]:assert not blocked(p+[dx,0,dz])
  cams.append(dict(nombre=tag,local_XYZ=p.tolist(),objetivo_XYZ=target))
 dest=OUT/'Verificacion.json';q=json.loads(dest.read_text());q.update(camaras=cams,pasos_muestreados=n,cuerpos_convexos=len(parts),negativo='Punto dentro del muro de patio ha sido rechazado');dest.write_text(json.dumps(q,indent=2))
 print(n,len(parts),cams)
if __name__=='__main__':verify_routes()

