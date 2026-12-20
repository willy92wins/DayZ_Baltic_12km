from fuente import *
import time
def cargar():
 d,m,_,_,_=escena()
 lista=d['names']; valid=np.array([not n.startswith(('dz/plants','dz/structures')) for n in lista])
 keep=m[valid[m['model']]];keep.sort(order='model')
 support=m[~np.array([n.startswith('dz/plants') for n in lista])[m['model']]]
 np.save('fijos.npy',support)
 save('nombres.json',lista)
 g=[p.open('rb') for p in pbos]
 tables=[pbo_table(f,p.stat().st_size)[1] for f,p in zip(g,pbos)]
 groups=np.split(keep,np.flatnonzero(np.diff(keep['model']))+1)
 source=Counter();tris={k:[] for k in ['laminas','firme','lechos','rail']};ids={k:[] for k in tris}
 t0=time.monotonic()
 for j,rec in enumerate(groups):
  name=lista[rec[0]['model']]
  if j%1500==0:print(j,name[:48],round(time.monotonic()-t0))
  if name.startswith('dz/'):
   buf=(V/'proyecto04'/name).read_bytes()
  else:
   i=0 if name.startswith('baltic_water') else 1 if name.startswith('baltic_stream') else 2
   root=['baltic_water_v30','baltic_stream_pilot',world][i]
   assert name.startswith(root+'/')
   ent=tables[i][name[len(root)+1:]];g[i].seek(ent.offset);buf=g[i].read(ent.size)
  model=od.ODOL.from_bytes(buf,strict=True)
  assert not model.lod_errors
  for l in model.lods:
   if abs(l.resolution-3e15)>=1e9:continue
   vertices=np.array([[v.x,v.y,v.z] for v in l.vertices])
   for part in l.sections:
    if part.texture_index<0:continue
    water='water' in l.textures[part.texture_index].lower()
    target='laminas' if water else 'firme' if '/pavement/' in name or '/via/' in name else 'rail' if '/rail/' in name else 'lechos'
    faces=[]
    for i in part.get_face_indices(l.faces):
     idx=l.faces[i].vertex_indices
     if len(idx)==3:faces.append(idx)
     else:faces.extend([[idx[0],idx[j],idx[j+1]] for j in range(1,len(idx)-1)])
    if not faces:continue
    trunk=vertices[np.array(faces,dtype=np.int32)]
    for ob in rec:
     M=ob['matrix'].reshape(4,3);q=trunk@M[:3]+M[3]
     tris[target].append(q);ids[target].append(np.full(len(q),ob['ids'],dtype='u4'))
     source[(target,name.split('/')[0]if not name.startswith(world) else name.split('/')[3])]+=len(q)
 for k,v in tris.items():
  if v:
   np.save(k+'.npy',np.vstack(v));np.save(k+'Id.npy',np.concatenate(ids[k]))
   print(k,len(np.unique(np.concatenate(ids[k]))),sum(map(len,v)))
 print(source)
 save('origen.json',dict(fuentes={p.name:sha(p) for p in pbos},caras={str(k):v for k,v in source.items()},mundo=sha(wrp)))
if __name__=='__main__':cargar()
