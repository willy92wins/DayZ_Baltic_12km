from relectura_y import *
from geometria import xyz
from fuentes import tri
def rio_rail(i):
 root=O.parent/'work/ferrocarril/via01';path=model(i);src=root/'project'/path
 b=(root/'native/output'/Path(path).name).read_bytes()
 assert code(b)==code(actualW(i)),(code(b),code(actualW(i)))
 m=py.P3D(io.BytesIO(src.read_bytes()))
 return m
def datos(i):
 m=rio_rail(i);p=pose(i)[3]
 h=m.lods[0]
 print(i,[len(l.faces)for l in m.lods],centro(i))
 v=points(h)+p
 ctr=v[v[:,1]<4.25].mean(0)
 for j,f in enumerate(h.faces):
  if 'concrete' not in f.texture:continue
  ix=np.array([v0.point_index for v0 in f.vertices]);a=v[ix]
  if not np.any(a[:,1]<8.)or np.linalg.norm((a.mean(0)-ctr)[::2])>4.5:continue
  print(j,ix.tolist(),np.round(a-[8220,0,6684],2).tolist(),np.round([q.uv for q in f.vertices],2).tolist())
if __name__=='__main__':datos(19400221)
