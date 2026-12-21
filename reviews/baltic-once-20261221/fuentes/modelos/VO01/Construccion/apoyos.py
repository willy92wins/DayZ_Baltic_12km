from juego import *
import sys
from pathlib import Path
src=Path(sys.argv[1])
verts=[];terrain=[]
for line in src.read_text(encoding='utf-8-sig').splitlines():
 if line.startswith('o ') and not line.startswith('o Terreno'):break
 if line.startswith('v '):verts.append([float(x) for x in line.split()[1:]])
 if line.startswith('f '):
  idx=[int(x.split('/')[0])-1 for x in line.split()[1:]]
  terrain.extend([np.array([verts[idx[0]],verts[idx[j]],verts[idx[j+1]]])for j in range(1,len(idx)-1)])
def height(x,z):
 for t in terrain:
  a,b,c=t[:,[0,2]]
  u,v=np.linalg.solve(np.column_stack([b-a,c-a]),[x-a[0],z-a[1]])
  if min(u,v,1-u-v)>-.00001:return t[0,1]+u*(t[1,1]-t[0,1])+v*(t[2,1]-t[0,1])
 raise ValueError((x,z))
od=ODOL.from_bytes((BOX/'native/compiled'/(PRE+'.p3d')).read_bytes(),strict=True)
ce=od.model_info.bounding_center
solid=next(l for h,l in zip(od.resolutions,od.lods) if np.isclose(h,GEOM))
world=np.array([[p.x+ce.x,p.y+ce.y,p.z+ce.z] for p in solid.vertices])
rows=[]
for n,k,v,poly,phys,uv in build()[0]:
 if n not in ['Pie de marquesina','Cuna de ladrillo','Pata remachada'] or v[:,1].mean()<1.22 or n=='Pata remachada' and v[:,1].mean()<4.:continue
 z=v[:,2].min();foot=v[v[:,2]<=z+.0001]
 for x,y,z in foot:
  h=height(x,y);t=np.array([x,z,y]);j=np.linalg.norm(world-t,axis=1).argmin()
  assert np.linalg.norm(world[j]-t)<.002
  rows.append(dict(part=n,compiled=world[j].tolist(),terrain=float(h),buried=float(h-world[j,1])))
print(len(rows),min(r['buried'] for r in rows),max(r['buried']for r in rows))
assert min(r['buried'] for r in rows)>=-.0005
p=OUT/'Verificacion.json';q=json.loads(p.read_text());q['patio_terrain_contacts']=rows;p.write_text(json.dumps(q,indent=2))

