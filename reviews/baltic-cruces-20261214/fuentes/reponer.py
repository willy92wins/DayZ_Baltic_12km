from fuentes import *
import shutil
def recover():
 archive=Path(os.environ['PAS_DEST'])
 e=archive/'evidencia'
 expected=read(e/'Baltic-Cruces.json');assert expected['padre']==m0['mapa']
 assert sha(orig/'certified.wrp')==m0['mundo']
 patch=np.load(e/'cambios.npz');g=grid.copy()
 assert np.array_equal(g.flat[patch['nodo']],patch['antes'])
 g.flat[patch['nodo']]=patch['ahora']
 assert hashlib.sha256(g.tobytes()).hexdigest()==expected['controles']['altura_sha']
 target=P/'alturas_finales.npy'
 assert not target.exists()
 np.save(target,g)
 def restore(q,t):
  t.parent.mkdir(exist_ok=True,parents=True)
  if not t.exists():shutil.copyfile(q,t)
  assert sha(q)==sha(t)
 for n in ('cambios.npz','seleccion.json','cauce-LE.json','cauce-SA.json','hilo_base.json','anclajes.json','balance.json'):
  restore(e/n,P/n)
 for f in (e/'finales').iterdir():restore(f,P/'finales'/f.name)
 restore(e/'tramos02/models.json',P/'tramos02/models.json')
 for row in read(e/'finales/models.json'):
  n=Path(row['name']).name
  for a,b,key in [('mlod','project/tramos','source'),('odol','native/output','compiled')]:
   f=archive/'modelos'/a/n;assert sha(f)==row[key]
   restore(f,P/'finales'/b/n)
  assert hashlib.sha256(data(row['name'])).hexdigest()==row['original']
 print('restaurado',len(patch['nodo']),expected['mapa'][:8])
if __name__=='__main__':recover()