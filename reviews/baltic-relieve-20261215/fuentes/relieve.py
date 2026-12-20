"""Delta localizado del mundo de Unión. No cambia índices espaciales o de clase."""
from mapa import *
from micros import lzokay
import struct
from aforo import rawscene
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
import shapely as sh
from shapely.geometry import LineString,Polygon
G=grid.copy()
M=dict(np.load(P/'limites.npz'))
patches={}
def suelo1(q):return suelo(G,q[:,0],q[:,1])
def change(x,z,y,reason):
 key=where(x,z);assert x%6==z%6==0
 assert not any(M[k][key] for k in ('humedal','reserva','navegable','nucleo','firme','tren','apoyos')),(reason,x,z)
 patches[(x,z)]=(float(grid[key]),float(np.float32(y)),reason)
 G[key]=y
def preparo(root):
 box=root/'project/tramos';box.mkdir(parents=True)
 for q in ['grava13.rvmat','grava13_mask.paa']:
  s=world+'/streams/data/'+q
  f=root/'project'/s;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(data(s))
 return box
def save_model(root,i,m,**kw):
 name=kw['path'] if 'path'in kw else model(i)
 path=root/'project/tramos'/Path(name).name
 assert not path.exists(),(name,root)
 assert max(len(l.points)for l in m.lods)<32500,i
 with path.open('xb') as f:m.write(f)
 kw.update(id=int(i),name=name,sha=sha(path),original=model(i),n=[len(l.faces)for l in m.lods])
 return kw
def nuevo(i):return 'baltic_water_v30/rl_'+str(i)+'.p3d'
def wrp(out,updates):
 live=P/'origen/certified.wrp';assert sha(live)==nmeta['mundo']
 old,original,head,start,roads=rawscene(live,names)
 assert old['names']==names and np.array_equal(grid,old['heights'])and np.array_equal(todo,original)
 paths=sorted({r['name']for r in updates.values() if 'path'in r})
 assert not set(paths).intersection(names)
 # El nuevo catálogo conserva los índices de todos los modelos compartidos.
 idx=head.index(names[0].replace('/',chr(92)).encode()+b'\0')-4
 assert struct.unpack_from('<I',head,idx)[0]==len(names)
 added=b''.join(p.replace('/',chr(92)).encode()+b'\0'for p in paths)
 height=lzokay.compress(G[::-1].tobytes())
 assert lzokay.decompress(height,grid.nbytes)==G[::-1].tobytes()
 parts=old['sections'];assert list(parts)[-1]=='height'
 top=b''.join(list(parts.values())[:-1])+height+head[sum(map(len,parts.values())):idx]+struct.pack('<I',len(names)+len(paths))+head[idx+4:start]+added+head[start:old['offset']]
 a=original.copy();unique=np.unique(a['ids']);assert len(unique)==len(a)
 pos=np.full(int(unique[-1]-unique[0]+1),-1,dtype='i4');pos[a['ids']-unique[0]]=np.arange(len(a))
 for i,r in updates.items():
  if 'path'not in r:continue
  j=pos[i-int(unique[0])];assert j>=0 and int(a[j]['ids'])==i and names[a[j]['model']]==model(i)
  a[j]['model']=len(names)+paths.index(r['name'])
  if r.get('world_space'):a[j]['matrix'][:9]=np.eye(3).ravel()
 # Preservar el apoyo de cada planta, sin introducir ejemplares en mitad del río.
 ids=np.array([v.startswith('dz/plants')for v in names+paths]);p=np.flatnonzero(ids[a['model']])
 x,z=a['matrix'][p,9::2].astype(float).T;d=suelo(G-grid,x,z)
 q=p[d!=0]
 a['matrix'][q,10]+=d[d!=0]
 assert np.all(a['matrix'][:,9::2]==original['matrix'][:,9::2])
 assert np.all(np.abs(d)<.53)
 target=out/'baltic_trial.wrp'
 with target.open('xb')as f,live.open('rb')as src0:
  f.write(top);f.write(a);src0.seek(old['offset']+a.nbytes);tail=src0.read();f.write(tail)
 b,check,bhead,first,last=rawscene(target,names+paths)
 assert np.array_equal(check,a)and b['names']==names+paths and b['materials']==old['materials']
 assert bhead[first:b['offset']]==head[start:old['offset']] and np.array_equal(G,b['heights'])
 assert all(b['sections'][k]==v for k,v in parts.items()if k!='height')
 with target.open('rb')as f:f.seek(b['offset']+a.nbytes);assert f.read()==tail
 assert np.sum(a['model']!=original['model'])==len(paths)
 rc=dict(base=sha(live),wrp=sha(target),alturas=[[int(x),int(z),*row]for (x,z),row in patches.items()],catalogo=paths,objetos=len(a),plantas=len(q),max_planta=float(abs(d).max()),ejes=code(head[roads:old['offset']]),clases=code(head[start:roads]),sin_desplazamientos_horizontales=True)
 print('WRP',rc['wrp'],len(paths),len(patches),len(q));save(out/'terreno.json',rc)
 return rc
