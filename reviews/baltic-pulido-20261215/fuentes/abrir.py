from fuente import *
from lector_zhelcha import escena_zhelcha
import zipfile,shutil,time
P=Path(os.environ['PAS_HOME']);orig=P/'origen';orig.mkdir(exist_ok=True)
PR=Path(os.environ['BALTIC_BASE'])
m0=read(O/'Baltic-Cauce.json')
file=O/m0['fichero']
print('fuente',file)
assert sha(file)==m0['mapa']=='bd4d9303f08299184caa3f179bf094c3d6b19030ac222506037060825bdb1dac'
with zipfile.ZipFile(file)as z:
 for name,dig in m0['archivos'].items():
  p=orig/name
  if not p.exists():
   with p.open('xb')as dst,z.open('@BalticPondShore/Addons/'+name)as s:shutil.copyfileobj(s,dst,4*1024**2)
  assert sha(p)==dig
  print(name,dig[:8])
p=orig/'narva_trial.pbo';target=orig/'certified.wrp'
if not target.exists():
 with p.open('rb') as f:
  row=pbo_table(f,p.stat().st_size)[1]['baltic_trial.wrp']
  f.seek(row.offset);target.write_bytes(f.read(row.size))
assert sha(target)==m0['mundo']
d,m,_,_,_=escena_zhelcha(target,m0['controles'])
gr=d['heights'];assert hashlib.sha256(gr.tobytes()).hexdigest()==m0['controles']['altura_sha']
np.save(orig/'alturas.npy',gr)
ms=m[~np.array([n.startswith('dz/plants')for n in d['names']])[m['model']]]
np.save(orig/'fijos.npy',ms);save(orig/'nombres.json',d['names'])
a=m['matrix'][:,[9,11]]
b=np.zeros(len(m),bool)
for x,z,r in [(11422,6780,238),(3358,3209,115),(4762,5628,133),(8430,7566,150),(1500,1220,205),(5664,5394,108),(6012,4482,175)]:
 b|=np.all(np.abs(a-[x,z])<r,axis=1)
np.save(orig/'local.npy',m[b]);np.save(orig/'todas.npy',m)

print('ok',len(ms),b.sum())

