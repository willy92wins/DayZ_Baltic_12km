from piloto import *
def material(i,file,types):
 f=Path(file);source=f.read_bytes()if f.suffix!='.gz'else gzip.decompress(f.read_bytes())
 m=py.P3D(io.BytesIO(source));h=m.lods[0]
 ctr=xyz(obj(i).model_info.bounding_center)
 offset=pose(i)[3]-ctr
 v=points(h)+offset
 tex=st31.BED_TEX;mat=st31.BED_MAT
 n=0
 # UV anclada en coordenadas mundiales. Retirar la segunda máscara (mantillo de otro objeto) sólo en la grava.
 uv=v[:,::2]/2.34-np.floor(offset[::2]/2.34)
 for t in h.faces:
  if t.texture==st31.WATER_TEX:continue
  assert t.texture==tex and t.material==mat,(i,t.texture,t.material)
  t.material=''
  for j in t.vertices:
   j.uv=tuple(uv[j.point_index]);j.uv_sets.clear()
  n+=1
 assert n>0
 # Redondear el canto del talud sólo en los tramos expuestos. Limos y pequeñas piedras a pie de margen.
 total=0
 if np.linalg.norm(offset[::2]-[11415,6777])<54 or np.linalg.norm(offset[::2]-[11452,6816])<54 or '/cs_65p0' in model(i):
  a=materialize(obj(i),pose(i),model(i))['gravaV']
  assert len(a)==n
  total=riverstones(h,i,offset,np.maximum(.01,np.minimum(v.max(0)-offset,offset-v.min(0)))-.01,a)
 path=types/Path(model(i)).name
 with path.open('xb') as fp:m.write(fp)
 return dict(mlod=sha(path),origen=code(source),antes=code(data(model(i))),modelo=path.name,cantos=total,grava=n)
def go(root):
 types=root/'project/tramos';types.mkdir(parents=True)
 lst=read(P/'piloto.json');assert len(lst)==516
 log={}
 for j,(k,file)in enumerate(lst.items()):
  log[k]=material(int(k),file,types)
  if j%100==0:print(j,flush=True)
 save(root/'datos.json',log);compile_models(root)
if __name__=='__main__':go(P/sys.argv[1])
