from contacto import *
from itertools import pairwise
from insumos import py
import io
sys.modules['py3d']=py
import pond_author_v31 as p31
names=read('nombres.json');fijos=np.load('fijos.npy')
base=np.load('definitivo.npy')
markers=[(2017,5135),(10053,8595)]
def odol(name):
 if name.startswith('dz/'):return od.ODOL.from_bytes((V/'proyecto04'/name).read_bytes(),strict=True)
 for i,top in enumerate(('baltic_water_v30','baltic_stream_pilot',world)):
  if name.startswith(top+'/'):
   p=pbos[i]
   with p.open('rb') as f:
    _,t,_=pbo_table(f,p.stat().st_size)
    rec=t[name[len(top)+1:]];f.seek(rec.offset)
    return od.ODOL.from_bytes(f.read(rec.size),strict=True)
 raise ValueError(name)
def ondisk(oid):
 where=fijos[fijos['ids']==oid][0]
 n=names[where['model']]
 return n,where['matrix'].reshape(4,3),odol(n)
def trid(level,pose,wet=False):
 p=np.array([(e.x,e.y,e.z)for e in level.vertices])@pose[:3]+pose[3]
 idx=[]
 for group in level.sections:
  if wet and 'water' not in level.textures[group.texture_index]:continue
  for i in group.get_face_indices(level.faces):
   k=level.faces[i].vertex_indices
   idx.extend([[k[0],a,b]for a,b in pairwise(k[1:])])
 return p[np.array(idx,dtype='i4')]
def nearby(k,x,z,r=65):
 t=np.load(k+'.npy',mmap_mode='r')
 ok=(abs(t[:,0,0]-x)<r)&(abs(t[:,0,2]-z)<r)
 ids=np.load(k+'Id.npy',mmap_mode='r')
 return t[ok],ids[ok]
def area(tri):
 return sh.union_all(sh.polygons(tri[:,:,::2]))
if __name__=='__main__':
 for x,z in markers:
  t,ids=nearby('laminas',x,z,44);print('Zona',x,z)
  for oid in np.unique(ids):
   part=t[ids==oid]
   lo=part.min((0,1));hi=part.max((0,1))
   if (np.max(np.maximum([x,z]-hi[::2],lo[::2]-[x,z]))>18):continue
   name=names[fijos[fijos['ids']==oid]['model'][0]]
   print(oid,name.split('/')[-1],len(part),np.round(lo,3).tolist(),np.round(hi,3).tolist())
  q=area(t)
  print('contorno',str(q.intersection(sh.box(x-13,z-11,x+13,z+11)))[:348])
 for oid in [16817940,16822599]:
  n,m,o=ondisk(oid)
  print(n,m.tolist(),[(round(l.resolution),len(l.vertices),len(l.faces))for l in o.lods])
  print(str(area(trid(o.lods[-1],m)))[:326])
  print('visual',list(np.unique(np.round(trid(o.lods[0],m)[:,:,1],4)))[:6])
