from mapa import *
from aforo import rawscene
from package_approach_terrain import pbo_table
import shutil
r=Path(os.environ['RELIEVE'])
j=read(O/'Baltic-Relieve.json');arz=O/'Baltic-Relieve.zip'
edit=r/'edicion/Relieve-R.zip'
assert sha(arz)==j['mapa']=='678e23dccb4eea89eed2b2b925d3ad0e18986267f2f5eb1dd4fe070a74ac710a'
assert sha(edit)=='ce1746d13d178cc99c1b0d4f9dd8cd252f9c1760e54bb74eade0d26530914032'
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
assert np.array_equal(grid!=old['heights'],np.not_equal(grid,old['heights'])) and np.sum(old['heights']!=grid)==len(j['terreno']['alturas'])
for x,z,src,dst,_ in j['terreno']['alturas']:assert grid[where(x,z)]==src and old['heights'][where(x,z)]==dst
np.save(a/'G.npy',old['heights'])
print('WRP',len(records),len(old['names']))
