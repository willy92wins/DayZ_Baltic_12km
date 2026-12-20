from rio import *
from aforo import rawscene
from package_approach_terrain import pbo_table
import shutil
r=Path(os.environ['NATURAL'])
j=read(O/'Baltic-Natural.json');arz=O/'Baltic-Natural.zip'
edit=r/'edicion/Natural-W.zip'
assert sha(arz)==j['mapa']=='76a3f91df80666803a066a581600b504da612cb24bb70a37ce91029ed5d7fce9'
assert sha(edit)=='c95553cbdf86a3ac84b7cf4bdbfc171588fa4aa8c3cd62c33402fa731810d7a7'
a=D/'origen';a.mkdir(exist_ok=True)
with zipfile.ZipFile(arz)as z:
 for k,h in j['archivos'].items():
  f=a/k
  if not f.exists():
   with f.open('xb')as g,z.open('@BalticPondShore/Addons/'+k)as t:shutil.copyfileobj(t,g,4*1024**2)
  assert sha(f)==h
  print(k,h[:8])
  if k=='narva_trial.pbo':
   with f.open('rb') as s:
    table=pbo_table(s,f.stat().st_size)[1];v=table['baltic_trial.wrp']
    s.seek(v.offset);b=s.read(v.size)
    assert code(b)==j['mundo'];(a/'baltic_trial.wrp').write_bytes(b)
    v=table['navmesh/baltic_trial.nm'];s.seek(v.offset);assert code(s.read(v.size))==j['malla']
old,records,*_=rawscene(a/'baltic_trial.wrp',names+j['terreno']['catalogo'])
assert np.array_equal(G!=old['heights'],np.not_equal(G,old['heights'])) and np.sum(old['heights']!=G)==len(j['terreno']['alturas'])
for x,z,src,dst,_ in j['terreno']['alturas']:assert G[where(x,z)]==src and old['heights'][where(x,z)]==dst
np.save(a/'W.npy',old['heights'])
print('WRP',len(records),len(old['names']))
