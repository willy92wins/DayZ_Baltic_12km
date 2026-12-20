from lecturaS import *
import editaN
from finoN import enlace
from trias import points
from taller51 import emit
Pub=Path(r'E:\codex-tmp\baltic-51-1612\publicar\R')
catR=read(root/'Riberas51-R.json')
assert catR['sha256']=='999ba29d0e22f01c6cd53bbab35d75a8d53299d68a489629c4c55cc27cf1c8ec'
def entrada(i):
 rec=catR['modelos'][str(i)]
 assert rec['modelo']==model(i)
 path=S/'base'/Path(model(i)).name
 if not path.is_file():
  with zipfile.ZipFile(Pub/'Riberas51-R.zip')as f:
   b=f.read('mlod/'+model(i))
   assert code(b)==rec['fuente']
   put(path,b)
 assert sha(path)==rec['fuente']
 return py.P3D(io.BytesIO(path.read_bytes()))
if __name__=='__main__':
 cambiar(bajo)
 for i in [iT,16831520]:
  m=entrada(i)
  for j,l in enumerate(m.lods):
   print('lod',j,l.resolution,len(l.points),len(l.faces),len(l.selections))
   print(' '.join(f'{q}/{e}={n}'for (q,e),n in collections.Counter((f.texture.split(chr(92))[-1],f.material.split(chr(92))[-1])for f in l.faces).items()))
   if j==0:
    for pred,group in __import__('itertools').groupby(enumerate(l.faces),lambda u:u[1].material.split(chr(92))[-1]):
     group=list(group)
     if len(group)<50:continue
     pts=points(l)[[v.point_index for _,f in group for v in f.vertices]]+pose(i)[-1]
     print('range',group[0][0],group[-1][0],pred,pts.min(0).round(2),pts.max(0).round(2))
 print('prev',len(prim(iT)[0]),len(terrenoN(iT)),len(editaN.basepatch(iT)),len(np.load(D/'Nfino/19400239.npy')))
 print('xyz',pos(iT),pose(iT),xyz(odol(iT).model_info.bounding_center))
 print('T rutas',[(i,model(i).split('/')[-1]) for i in reach(11275,6553,16.)])
