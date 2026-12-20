from superficie import *
# Resolver el P3D hijo con su matriz de proxy, como en baltic-cruces-20261214/fuentes/geometria.py:129-163.
def face(lod,mat,key):
 v=np.array([xyz(q) for q in lod.vertices])
 ids=[]
 for part in lod.sections:
  if part.texture_index<0:continue
  name=lod.textures[part.texture_index].lower().split(chr(92))[-1]
  ok={'agua':'water' in name,'grava':'water' not in name,'vista':'normalmap1' in name or 'flowmap' in name,'gravaV':'gravel' in name,'rail':True}[key]
  if not ok:continue
  for i in part.get_face_indices(lod.faces):
   a=lod.faces[i].vertex_indices
   ids.extend([(a[0],x,y) for x,y in pairwise(a[1:])])
 if not ids:return np.empty((0,3,3))
 return v[np.array(ids)]@mat[:3]+mat[3]
def materialize(o,m,n):
 l=o.lods[0]
 if '/rail/' in n or '/via/'in n or '/pavement/'in n:
  return {'rail' if '/rail/'in n else 'firme':face(o.lods[-1],m,'rail')}
 rw=next((lod for lod in o.lods if abs(lod.resolution-3e15)<1e9),None)
 if not rw:return {}
 contact=face(rw,m,'agua');vis=face(l,m,'vista')
 ground=face(rw,m,'grava')
 vg=face(l,m,'gravaV')
 if l.proxies and len(contact):
  proxy,=l.proxies
  k=proxy.model.replace(chr(92),'/').lower().strip('/')+'.p3d'
  if k not in children:children[k]=od.ODOL.from_bytes(data(k),strict=True)
  child=children[k];roof=child.lods[0];tr=proxy.transformation;a=tr.orientation
  assert not roof.proxies and roof.materials and all(m.material_name.lower().endswith('water_streambed.rvmat') for m in roof.materials)
  rot=np.stack([xyz(a.aside),xyz(a.up),xyz(a.dir)])
  vs=(np.array([xyz(q)for q in roof.vertices])+xyz(child.model_info.bounding_center))@rot+xyz(tr.position)
  fs=[(f.vertex_indices[0],y,z) for f in roof.faces for y,z in pairwise(f.vertex_indices[1:])]
  vis=vs[np.array(fs)]@m[:3]+m[3]
 if len(ground) and not len(vg):vg=ground
 return {'agua':contact,'vista':vis,'grava':ground,'gravaV':vg}
children={}

@lru_cache(None)
def dz_load(n):return od.ODOL.from_bytes(data(n),strict=True)
def normal(i):
 m=dz_load(model(i));v=materialize(m,pose(i),model(i))
 empty=np.empty((0,3,3))
 return [v.get(key,empty) for key in ('gravaV','vista','grava','agua')]
def complete():
 from orillas import windows
 found={}
 allDZ=tab[np.array([n.startswith('dz/water/')for n in names])[tab['model']]]
 for k,x,z,width in windows():
  v=allDZ[np.max(abs(allDZ['matrix'][:,9::2]-[x,z]),axis=1)<width/2+16.]
  for p0 in v:found.setdefault(int(p0['ids']),[]).append(k)
 out={}
 for i,where in list(found.items())+[(16831837,['T104'])]:
  n=model(i);g,w,r,u=normal(i);a=np.vstack([g,w,r,u])
  if not len(a):continue
  out[str(i)]=dict(i=i,name=n,where=where,lo=a.min((0,1)).tolist(),hi=a.max((0,1)).tolist(),edit=False,axis=False,sha=code(data(n)))
  np.savez(D/'geo'/(str(i)+'-dv.npz'),g,w,r,u)
 save(D/'vanilla.json',out)
 print(len(found),len(out),len(children))
if __name__=='__main__':complete()
