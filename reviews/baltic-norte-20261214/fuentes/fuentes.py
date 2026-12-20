from fuente import *
from insumos import py
from lecho import points,xyz
from itertools import pairwise
from functools import lru_cache
import io,time
P=Path(os.environ['PAS_HOME']);orig=P/'origen';PR=Path(os.environ['BALTIC_BASE'])
m0=read(O/'Baltic-Zhelcha-Agua.json')
grid=np.load(orig/'alturas.npy'); names=read(orig/'nombres.json');fijos=np.load(orig/'fijos.npy');local=np.load(orig/'local.npy');pool={int(m['ids']):m for m in local}
def where(x,z):return 2047-np.rint(np.asarray(z)/6).astype(int),np.rint(np.asarray(x)/6).astype(int)
src=[orig/q for q in m0['archivos']];namespaces=['baltic_water_v30','baltic_stream_pilot',world]
@lru_cache(None)
def tables(i):
 with src[i].open('rb') as f:return pbo_table(f,src[i].stat().st_size)[1]
def data(n):
 if n.startswith('dz/'):return (V/'proyecto04'/n).read_bytes()
 i=next(i for i,s in enumerate(namespaces)if n.startswith(s+'/'))
 name=n[len(namespaces[i])+1:]
 row=tables(i)[name]
 with src[i].open('rb')as f:f.seek(row.offset);return f.read(row.size)
def model(i):return names[pool[i]['model']]
def pose(i):return pool[i]['matrix'].reshape(4,3).astype(float)
@lru_cache(120)
def obj(i):
 o=od.ODOL.from_bytes(data(model(i)),strict=True)
 assert not o.lod_errors
 return o
def tri(l,m):
 v=np.array([xyz(q) for q in l.vertices])@m[:3]+m[3]
 return np.array([v[[f.vertex_indices[0],x,y]]for f in l.faces for x,y in pairwise(f.vertex_indices[1:])])
def printmeta(i):
 o=obj(i);m=pose(i)
 print(i,model(i),m[3].round(3),xyz(o.model_info.bounding_center).round(3),len(o.lods))
 for j,l in enumerate(o.lods):
  if not l.faces or (j!=0 and l.resolution<1e10):continue
  t=tri(l,m)
  print(j,round(l.resolution,2),len(t),t.min((0,1)).round(2),t.max((0,1)).round(2),[n.split(chr(92))[-1]for n in l.textures][:5])
R=W.parents[2]/'tests'

