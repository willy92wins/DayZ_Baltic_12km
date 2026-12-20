from junta import *
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator
from package_approach_terrain import pbo_table
ref=Path(os.environ['RELIEVE']);ent=Path(os.environ['NATURAL'])
md=read(O/'Baltic-Relieve.json')
assert md['mapa']=='678e23dccb4eea89eed2b2b925d3ad0e18986267f2f5eb1dd4fe070a74ac710a'
a0=D/'origen';edit=ref/'edicion/Relieve-R.zip'
prec=read(ref/'edicion/Relieve-R.json')
previstos={int(i):r for i,r in prec['modelos'].items()}
rows0={int(i):r for i,r in read(ref/'evidencia/finalR/grupo.json').items()}
G[:]=grid
for _x,_z,_src,_dst,_n in md['terreno']['alturas']:G[where(_x,_z)]=_dst
if (a0/'G.npy').is_file():assert np.array_equal(G,np.load(a0/'G.npy'))
@lru_cache(None)
def editzip():
 z=zipfile.ZipFile(edit)
 return z,json.loads(z.read('sha256.json'))
def actualR(i,kind='odol'):
 z,idx=editzip();r=previstos[i];k=kind+'/'+r['modelo'];b=z.read(k)
 assert code(b)==idx[k]
 if kind=='odol':assert code(b)==r['despues']
 return b
def mR(i):return py.P3D(io.BytesIO(actualR(i,'mlod')))
def ubicR(i):
 return pose(i)[3] if 'path'in rows0.get(i,{}) else origen(i)
def usar(i,b):
 r=rows0.get(i,{})
 a=pose(i)
 if r.get('world_space'):a=np.vstack([np.eye(3),a[3]])
 return materialize(load(i,b),a,previstos[i]['modelo'])
@lru_cache(60)
def obR(i):
 return usar(i,actualR(i)) if i in previstos else original(i)
def prof(i):
 v=obR(i);m=mR(i)
 for j,h in enumerate(m.lods):
  print(j,len(h.points),len(h.faces),Counter(f.texture.split(chr(92))[-1]for f in h.faces))
 for k,t in v.items():
  if len(t):print(k,len(t),t.min((0,1)).round(2),t.max((0,1)).round(2))
def nmodelo(root,i,m,**info):
 r=rows0.get(i,{})
 info={k:r[k]for k in ('path','world_space','cauce')if k in r}|info
 info.setdefault('cauce','Natural')
 return save_model(root,i,m,**info)
OR=16820633
vado=sorted(i for i,r in rows0.items()if r['serie']=='vado2')
if __name__=='__main__':
 print(vado)
 for k in ('T105','T106','T106B','ORE1','ORE2','ORE3','LY3','T102','T104'):
  print(k, foto[k],next(s for s in lib if s['id']==k)['frames'][0]['feet'])
 for i in [OR,vado[6]]:
  print(i,ubicR(i),previstos[i]['modelo']);prof(i)
 print('tigoda situacion')
 for i in sorted(tig):
  t=obR(i)['vista'].reshape(-1,3)
  if len(t) and np.linalg.norm(t.mean(0)[::2]-foto['T106'])<42:
   print(i,'*'if i in vado else ' ',np.round(t.mean(0),1),np.round(np.ptp(t,0),1))
