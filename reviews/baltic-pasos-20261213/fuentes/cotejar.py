from lecho import *
from scipy.spatial import cKDTree
def gtris(l,grav=True):
 v=np.array([xyz(q) for q in l.vertices])
 ids=[]
 for section in l.sections:
  if section.texture_index>=0 and grav!=('gravel' in l.textures[section.texture_index]):continue
  for i in section.get_face_indices(l.faces):ids.append(l.faces[i].vertex_indices)
 return v[np.array(ids)]
def rows(a):
 return np.array([sorted(s.tolist(),key=lambda x: (round(x[0],4),round(x[2],4),round(x[1],5)))for s in a]).reshape(len(a),9)
def comp(a,b):
 x,y=rows(a),rows(b);d,j=cKDTree(y).query(x)
 return np.round(d.max(),6),len(a),len(set(j)),len(b)
def original(i):
 fixes=np.load('fijos.npy')
 m=fixes[fixes['ids']==i][0]
 n=read('nombres.json')[m['model']]
 tr=m['matrix'].reshape(4,3)
 path=V/'proyecto04'/n
 data=path.read_bytes()
 pack=P/'origen'/pbos[-1].name if n.startswith(world) else pbos[1]
 with pack.open('rb') as src:
  a=pbo_table(src,pack.stat().st_size)[1]
  row=a[n[len(world)+1:] if n.startswith(world)else n.split('/')[1]]
  src.seek(row.offset);assert src.read(row.size)==data
 ob=od.ODOL.from_bytes(data,strict=True)
 return n,ob,tr
def compare(i):
 m=mlod(i);name,o,tr=original(i)
 print(name)
 for j in [0,1,3]:
  a=gtris(o.lods[j]);b=fac(m.lods[j])
  delta=a.mean((0,1))-b.mean((0,1))
  print(j,delta,comp(a,b+delta))
  if j!=1:print('aqua',comp(gtris(o.lods[j],False),fac(m.lods[j],True)+delta))
 print('pivot',xyz(o.model_info.bounding_center),tr[3])
 v=points(m.lods[1]).reshape(-1,6,3)
 print('col',comp(v[:,:3],fac(m.lods[0])),comp(v[:,:3],fac(m.lods[3])),np.max(abs((v[:,:3]-v[:,3:])[:,:,[0,2]])))
if __name__=='__main__':
 for i in mls:compare(i)
