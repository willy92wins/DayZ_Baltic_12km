from puertos import *
U=P
parent=refm
import time
def extract():
 db=Inventory(extras=layers0()[0].extra)
 cover=[(x,z,175 if k in ['SA','Z1']else 110) for k,(x,z,r) in ventanas.items()]
 keys=set()
 for x,z,r in cover:keys.update(db.local('laminas',x,z,r,True)[1])
 print('piezas',len(keys))
 src=[P/'origen'/pbos[0].name,pbos[1],P/'origen'/pbos[-1].name]
 assert all(sha(p)==parent['archivos'][p.name] for p in src)
 handle=[p.open('rb') for p in src]
 table=[pbo_table(f,p.stat().st_size)[1]for f,p in zip(handle,src)]
 sceneinfo,m,_,_,_=escena(P/'origen/certified.wrp')
 assert np.array_equal(sceneinfo['heights'],baseg)
 lookup={int(t['ids']):t for t in m[np.isin(m['ids'],list(keys))]}
 assert len(lookup)==len(keys)
 p3d={};count=Counter();seen=[]
 index={'vista':[],'contacto':[]};allids={k:[]for k in index}
 for num,oid in enumerate(sorted(keys)):
  ob=lookup[int(oid)];n=sceneinfo['names'][ob['model']];M=ob['matrix'].reshape(4,3)
  if num%300==0:print(num,n[-28:])
  if n in p3d:o=p3d[n]
  else:
   if n.startswith('dz/'):buf=(V/'proyecto04'/n).read_bytes()
   else:
    kind=0 if n.startswith('baltic_water')else 1 if n.startswith('baltic_stream')else 2
    name=n[len(('baltic_water_v30','baltic_stream_pilot',world)[kind])+1:]
    row=table[kind][name];h1=handle[kind];h1.seek(row.offset);buf=h1.read(row.size)
   o=od.ODOL.from_bytes(buf,strict=True)
   assert not o.lod_errors
   if n.startswith('dz/'):p3d[n]=o
  q=trid(o.lods[-1],M,True);assert len(q)
  index['contacto'].append(q);allids['contacto'].append(np.full(len(q),oid))
  lod=o.lods[0]
  assert lod.resolution<=1
  faces=[]
  for part in lod.sections:
   nm=lod.textures[part.texture_index].lower().split(chr(92))[-1] if part.texture_index>=0 else ''
   count[nm]+=1
   if 'flowmap' not in nm and 'normalmap1' not in nm:continue
   for j in part.get_face_indices(lod.faces):
    tri=lod.faces[j].vertex_indices
    for v,w in pairwise(tri[1:]):faces.append((tri[0],v,w))
  if lod.proxies:
   assert not faces and n.startswith('dz/water')
   proxy,=lod.proxies
   k=proxy.model.replace(chr(92),'/').lower().strip('/')+'.p3d'
   if k not in p3d:p3d[k]=od.ODOL.from_bytes((V/'proyecto04'/k).read_bytes(),strict=True)
   child=p3d[k];roof=child.lods[0]
   assert not roof.proxies and roof.materials and all(m.material_name.lower().endswith('water_streambed.rvmat') for m in roof.materials)
   xyz=lambda v:np.array([v.x,v.y,v.z])
   tr=proxy.transformation;a=tr.orientation
   rot=np.stack([xyz(a.aside),xyz(a.up),xyz(a.dir)])
   vs=(np.array([xyz(q) for q in roof.vertices])+xyz(child.model_info.bounding_center))@rot+xyz(tr.position)
   faces=[(f.vertex_indices[0],y,z) for f in roof.faces for y,z in pairwise(f.vertex_indices[1:])]
  if faces:
   if not lod.proxies:vs=np.array([[p.x,p.y,p.z]for p in lod.vertices])
   seen.append((int(oid),n,len(q),len(faces)))
   index['vista'].append(vs[np.array(faces)]@M[:3]+M[3])
   allids['vista'].append(np.full(len(faces),oid))
  else:
   assert not lod.faces,(n,list(lod.textures))
   seen.append((int(oid),n,len(q),0))
 for k in index:
  a=np.vstack(index[k]);b=np.concatenate(allids[k])
  np.save(U/(k+'.npy'),a);np.save(U/(k+'Id.npy'),b)
  print(k,len(a),len(np.unique(b)))
 print(len(count),count.most_common(24))
 save(U/'objetos.json',dict(fuentes=parent['archivos'],capas=seen,texturas=count))
 print('listo')
class Visual(Inventory):
 def __init__(self,k='vista',extras=None):
  super().__init__(extras=extras,kinds=['lechos'])
  t=np.load(U/(k+'.npy'),mmap_mode='r')
  ids=np.load(U/(k+'Id.npy'),mmap_mode='r')
  self.db['laminas']=(t,ids,cKDTree(t[:,0,::2]))
  self.extra=extras or {}
if __name__=='__main__':extract()
