from fuente import *
import zipfile,shutil
U=Path(os.environ['BALTIC_U'])
orig=read(O/'Baltic-Paisaje.json')
assert sha(O/'Baltic-Paisaje.zip')==orig['mapa']=='9dcc4fc26a242331ede2a007af941735633c63677a6ceca4b1f494445edd67ad'
q=A/'agua04';q.mkdir(exist_ok=True)
root=A/'relieve03';(root/'previa').mkdir(parents=True,exist_ok=True)
for old,new in [('agua.json',q/'agua.json'),('relectura.json',root/'relectura.json'),('pbo.json',q/'pbo.json')]:
 shutil.copyfile(A/old,new)
with zipfile.ZipFile(O/'Baltic-Paisaje.zip') as archive:
 for name,dest in [(pbos[0].name,q/pbos[0].name),(pbos[-1].name,root/'previa'/pbos[-1].name)]:
  if not dest.exists():
   with archive.open('@BalticPondShore/Addons/'+name)as f,dest.open('xb')as g:shutil.copyfileobj(f,g,2**20)
  assert sha(dest)==orig['archivos'][name]
  print(name,dest.stat().st_size)
with (root/'previa'/pbos[-1].name).open('rb') as f:
 row=pbo_table(f,(root/'previa'/pbos[-1].name).stat().st_size)[1]['baltic_trial.wrp']
 f.seek(row.offset);(root/'certified.wrp').write_bytes(f.read(row.size))
assert sha(root/'certified.wrp')==orig['mundo']
d,m,_,_,_=escena(root/'certified.wrp')
np.save('definitivo.npy',d['heights'])
assert sha(A/'definitivo.npy')==read(A/'autor.json')['origen']
np.save('nuevo.npy',d['heights'])
inc=np.array([not n.startswith('dz/plants')for n in d['names']])
np.save('fijos.npy',m[inc[m['model']]])
save('nombres.json',d['names'])
for row in read(q/'agua.json'):
 path=W/'reviews/baltic-paisaje-20261213/agua/odol'/Path(row['name']).name
 assert sha(path)==row['compiled']
 ob=od.ODOL.from_bytes(path.read_bytes(),strict=True)
 M=np.array(row['pose'])
 lod=ob.lods[-1];v=np.array([[p.x,p.y,p.z]for p in lod.vertices])@M[:3]+M[3]
 np.save(q/(str(row['oid'])+'.npy'),v[np.array([f.vertex_indices for f in lod.faces])])
print('padre íntegro')
