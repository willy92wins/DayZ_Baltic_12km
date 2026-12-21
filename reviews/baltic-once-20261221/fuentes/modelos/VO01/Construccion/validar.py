from juego import *
from collections import Counter
import math
def run():
 p=OUT/'Verificacion.json'
 rep=json.loads(p.read_text())
 with (SRC/(PRE+'.p3d')).open('rb') as f:model=py.P3D(f)
 shadow=next(l for l in model.lods if l.resolution==10000)
 edges=Counter()
 for face in shadow.faces:
  z=[v.point_index for v in face.vertices];assert len(z)==3
  edges.update(zip(z,z[1:]+z[:1]))
 assert all(n==1 and edges[(j,i)]==1 for (i,j),n in edges.items())
 rep['shadow_closed_triangles']=len(shadow.faces)
 for l in model.lods[:4]:
  for face in l.faces:
   a,b,c=np.array([v.uv for v in face.vertices])[:3]
   assert abs(np.linalg.det([a-b,a-c]))>1e-12
 src=BOX/'native/stage'/PRE/(PRE+'.p3d')
 od=ODOL.from_bytes(src.read_bytes(),strict=True)
 center=np.array(rep['bounding_center'])
 solid=next(l for h,l in zip(od.resolutions,od.lods) if np.isclose(h,GEOM))
 verts=np.array([(p.x,p.y,p.z) for p in solid.vertices])+center
 tris=[verts[np.array(f.vertex_indices)[[0,j,j+1]]] for f in solid.faces for j in range(1,len(f.vertex_indices)-1)]
 path=[(-1.8,-6),(-1.8,-2.36),(-.95,-.30),(1.54,.56),(2,2.4),(2,6)]
 samples=[]
 for a,b in zip(path,path[1:]):
  for t in np.linspace(0,1,1+math.ceil(math.dist(a,b)/.16)):
   samples.append(np.array(a)*(1-t)+np.array(b)*t)
 # Conservative axis-aligned per-triangle bounds with a 58 cm wide player.
 for x,z in samples:
  for t in tris:
   mn=t.min(0);mx=t.max(0)
   assert mx[1]<.04 or mn[1]>1.91 or x+.29<mn[0] or x-.29>mx[0] or z+.29<mn[2] or z-.29>mx[2],(x,z,t)
 for label,cx,cy,radius in [('plaza',-1.8,-5.15,.925),('servicio',2.,3.88,1.225)]:
  for t in tris:
   mn=t.min(0);mx=t.max(0)
   assert mx[1]<.04 or mn[1]>2.20 or mx[0]<cx-radius+.008 or mn[0]>cx+radius-.008 or cy+.042<mn[2] or cy-.042>mx[2],(label,mn,mx)
 rep['jambs_widths_checked_at_2m20']={'plaza':1.85,'servicio':2.45}
 assert max(l['vertices'] for l in rep['levels'])<32768
 rep['walk_sample_count']=len(samples);rep['walk_route_local_XZ']=path;rep['walk_clear_width']=.58;rep['walk_clear_top']=1.91
 rep['camera_local_XYZ']=[{'position':[-.30,1.55,-4.63],'target':[-2.16,1.43,-.60]},{'position':[5.98,1.55,3.34],'target':[6.89,1.50,1.14]}]
 for cam in rep['camera_local_XYZ']:
  x,cy,z=cam['position']
  for t in tris:
   mn=t.min(0);mx=t.max(0)
   assert mx[1]<.04 or mn[1]>1.91 or x+.29<mn[0] or x-.29>mx[0] or z+.29<mn[2] or z-.29>mx[2],(cam,t)
 p.write_text(json.dumps(rep,indent=2))
if __name__=='__main__':run()
