from fuente import *
from lector_zhelcha import escena_zhelcha
import zipfile,shutil,time
P=Path(os.environ['PAS_HOME']);orig=P/'origen';orig.mkdir(exist_ok=True)
PR=Path(os.environ['BALTIC_BASE'])
m0=read(O/'Baltic-Zhelcha-Agua.json')
file=O/m0['fichero']
print('fuente',file)
assert sha(file)==m0['mapa']=='6bbc48d724ea7a0f3300f03177f17e25c66b572d63400f532f782daa6b0f3195'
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
for x,z,r in [(8430,7566,130),(1500,1220,205),(5664,5394,108),(6012,4482,175)]:
 b|=np.all(np.abs(a-[x,z])<r,axis=1)
np.save(orig/'local.npy',m[b])

print('ok',len(ms),b.sum())
