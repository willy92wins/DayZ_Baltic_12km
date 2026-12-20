from seccion import *
from pulido import compile_models
from entrega import tabla,lodblocks
from itertools import groupby
import io
nmeta=read(O/'Baltic-Union.json')
nref={int(j):v for j,v in (base['modelos_leidos']|nmeta['modelos_leidos']).items()}
fuente=R/'edicion/Union.zip'
assert nmeta['mapa']=='6db45bacefa4d7534e92ecd58c828004d50594bcc992fe06aabd5a855cfbe23c'
lib=read(O/'Baltic-Union-Fotos/indice.json')['items']
foto={a['id']:np.array(a['target'])[::2] for a in lib}
todo=np.load(P/'origen/todas.npy',mmap_mode='r')
@lru_cache(None)
def editables():
 z=zipfile.ZipFile(fuente);return z,json.loads(z.read('sha256.json'))
def raw(i,kind='odol'):
 name=model(i)
 if i in nref:
  a,p=editables();k=kind+'/'+name;b=a.read(k)
  assert code(b)==p[k]
  if kind=='odol':assert code(b)==nref[i]['despues']
  return b
 assert kind=='odol',name
 return data(name)
def ml(i):return py.P3D(io.BytesIO(raw(i,'mlod')))
@lru_cache(60)
def odol(i):return load(i,raw(i))
def centro(i):return xyz(odol(i).model_info.bounding_center)
def origen(i):return pose(i)[3]-centro(i)@pose(i)[:3]
def near(p,d,a=fijos):return a[np.sum((a['matrix'][:,9::2]-p)**2,axis=1)<=d**2]
def zona(n,d=32):return [int(j) for j in near(foto[n],d)['ids']]
if __name__=='__main__':
 print(len(nref),len(names),len(fijos),len(todo))
 print(Counter(r['modelo'].split('/')[0] for r in nref.values()))
 for n,c in foto.items():
  if n in ['ZPUNTA','ZLADO','ZGIRO','LECHO25','T106B']:continue
  t=zona(n)
  print(n,','.join(('*' if i in nref else '')+str(i)[-5:]+':'+Path(model(i)).stem[:11]for i in t[:14]))
 print([t for t in names if 'clutter' in t or 'reed' in t or 'grass' in t][:20])
