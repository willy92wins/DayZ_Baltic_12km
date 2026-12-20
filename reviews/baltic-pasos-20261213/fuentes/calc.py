from fuente import *
import zipfile,shutil
P=Path(os.environ['PAS_HOME'])
refm=read(O/'Baltic-Riberas.json')
assert sha(O/'Baltic-Riberas.zip')==refm['mapa']=='6c95813e183e4f8e33119abc68f83fef87264e35873272a8aaa13a009c54056a'
ventanas={'Z1':(1428,1158,44),'SU':(8430,7566,66),'SA':(5988,4482,66),'LE':(5652,5394,66),'VR':(5112,5820,66),'P':(2041,5273,66)}

def stage():
 root=P/'origen';root.mkdir(exist_ok=True)
 with zipfile.ZipFile(O/'Baltic-Riberas.zip') as ar:
  for key in [pbos[0].name,pbos[-1].name]:
   f=root/key
   if not f.exists():
    with ar.open('@BalticPondShore/Addons/'+key) as i,f.open('xb') as o:shutil.copyfileobj(i,o,4*1024**2)
   assert sha(f)==refm['archivos'][key]
   print(key,f.stat().st_size)
 assert sha(pbos[1])==refm['archivos'][pbos[1].name]
 pp=root/pbos[-1].name
 certified=root/'certified.wrp'
 with pp.open('rb') as f:
  table=pbo_table(f,pp.stat().st_size)[1];row=table['baltic_trial.wrp']
  if not certified.exists():
   f.seek(row.offset)
   with certified.open('xb') as dst:dst.write(f.read(row.size))
 assert sha(certified)==refm['mundo']
 d,m,_,_,_=escena(certified)
 baseg=d['heights']
 assert hashlib.sha256(baseg.tobytes()).hexdigest()==refm['controles']['altura_sha']
 prev=baseg.copy()
 with np.load(Path(os.environ['BALTIC_DEST'])/'evidencia/cambios.npz')as diff:
  assert np.array_equal(prev.flat[diff['nodo']],diff['ahora'])
  prev.flat[diff['nodo']]=diff['antes']
 np.save('definitivo.npy',prev)
 
 np.save(root/'alturas.npy',baseg)
 trees=np.array([n.startswith('dz/plants')and 'phragmites'not in n and 'typha'not in n for n in d['names']])
 wood=m[trees[m['model']]]; q=wood['matrix'][:,[9,11]]
 ids=np.unique(np.concatenate([np.flatnonzero((abs(q[:,0]-x)<162)&(abs(q[:,1]-z)<162))for x,z,r in ventanas.values()]))
 np.save(root/'plantas.npy',wood[ids])
 save(root/'catalogo.json',d['names'])
 print('lectura',len(m),len(ids))
if __name__=='__main__':stage()

import datos
datos.escena=lambda:escena(P/'origen/certified.wrp')
datos.pbos=[P/'origen'/pbos[0].name,pbos[1],P/'origen'/pbos[2].name]
datos.wrp=P/'origen/certified.wrp'
datos.cargar()
import soporte
soporte.build()
