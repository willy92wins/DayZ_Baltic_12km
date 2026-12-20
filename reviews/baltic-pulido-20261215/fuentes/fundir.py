from margenes import *
from entrega import check
import viaje
from zipfile import ZipFile
def validar(i,actual,old,z):
 n=model(i);info=srcset['modelos_leidos'].get(str(i))
 if old==actual:
  assert info and info['despues']==code(actual)
  return info
 a,b=[od.ODOL.from_bytes(t,strict=True)for t in (old,actual)]
 assert a.resolutions==b.resolutions and not b.lod_errors
 assert np.array_equal(xyz(a.model_info.bounding_center),xyz(b.model_info.bounding_center)),i
 cachea=lodblocks(old,a);cacheb=lodblocks(actual,b)
 # El material en el LOD de alta resolución debe enlazar el atlas existente.
 l=b.lods[0]
 assert any(q.material_name==rvname for q in l.materials)and len(l.uv_sets)==2
 tex=np.asarray(l.uv_sets[1].uv_data);assert np.isfinite(tex).all()
 if i==19400239:
  assert cachea[3:]==cacheb[3:]
  g,h=[materialize(m,pose(i),n)for m in (a,b)]
  assert all(np.array_equal(g[k],h[k])for k in g)
  return dict(modelo=n,antes=code(old),despues=code(actual),caras=len(l.faces),solido_binario=True,roadway_binario=True,bloques_fisicos_sha256=[code(j)for j in cacheb[3:]])
 if n.startswith('baltic_stream_pilot/') or i==16832289:
  row=check(i,actual)
  if i==16832289:
   assert any(q.material_name.endswith('pond_moss_1.rvmat')for q in l.materials)
  return row
 def contact(l):
  assert 1<=len(l.sections)<=2 and len(l.normals)==len(l.vertices)
  out={}
  for s in l.sections:
   key=l.textures[s.texture_index]
   ids=[l.faces[j].vertex_indices for j in s.get_face_indices(l.faces)]
   assert key not in out
   out[key]=code(np.hstack([np.array([xyz(q)for q in vs]) for vs in (l.vertices,l.normals)])[ids].tobytes())
  return out
 assert cachea[1:3]==cacheb[1:3] and contact(a.lods[-1])==contact(b.lods[-1]),i
 g,h=[materialize(m,pose(i),n) for m in (a,b)]
 for k in g:assert np.array_equal(g[k],h[k]),(i,k)
 assert info['despues']==code(old)
 return dict(info,despues=code(actual),caras=len(l.faces),bloques_fisicos_sha256=[code(t)for t in cacheb[1:]],roadway_binario=lodblocks(data(n),obj(i))[-1]==cacheb[-1])
def generate_final(home):
 srcs=read(home/'datos.json')
 groups=[home/'agua',home/'corriente',home/'mundo']
 for k,sub in enumerate(groups):
  (sub/'native/output').mkdir(parents=True,exist_ok=True)
 tables0=[read(P/tag/'datos.json') for tag in ['enlaces02','canal01','pilares01']]
 oldsets=[{}, {}, {}]
 with ZipFile(ref)as z:
  for j,rows in enumerate(tables0):
   if j==2:rows['19400239']=dict(modelo=Path(model(19400239)).name,cantos=0)
   for key,r in rows.items():
    i=int(key);n=model(i);old=inputbytes(z,i,'odol')
    if key in srcs:
     raw=(home/'native/output'/r['modelo']).read_bytes()
     r['cantos']=r.get('cantos',0)+srcs[key]['cantos'];r['mlod']=srcs[key]['mlod'];r['material']=rvname
    else:raw=old
    f=groups[j]/'native/output'/r['modelo']
    if f.exists():assert f.read_bytes()==raw
    else:f.write_bytes(raw)
    try:oldsets[j][i]=validar(i,raw,old,z)
    except Exception:print('fallo',key,n);raise
    if len(oldsets[j])%100==0:print(len(oldsets[j]),flush=True)
   save(groups[j]/'inspeccion.json',oldsets[j]);save(groups[j]/'datos.json',rows)
   print('relectura',groups[j],len(oldsets[j]),flush=True)
   if (groups[j]/'comparacion.json').exists():continue
   if j<2:
    payload,cert=water(groups[j],j,{i:(lambda a,b:oldsets[j][a]) for i in oldsets[j]})
    with (groups[j]/src[j].name).open('xb') as f:f.write(payload)
    save(groups[j]/'comparacion.json',cert)
   else:mundo(groups[j])
 join(*groups)
if __name__=='__main__':generate_final(E/sys.argv[1])
