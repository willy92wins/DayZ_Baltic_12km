from tramo_pliussa import *
import scipy.sparse as sparse
def principal(r):
 p,ix=np.unique(r.reshape(-1,3),axis=0,return_inverse=True)
 ed=ix.reshape(-1,3);a=ed.ravel();b=np.roll(ed,1,1).ravel()
 n,labels=sparse.csgraph.connected_components(sparse.csr_matrix((np.ones(len(a)),(a,b)),shape=(len(p),)*2),directed=False)
 sizes=Counter(labels[ed[:,0]]);main=sizes.most_common(1)[0][0]
 return (labels[ed[:,0]]==main),sizes
def reducir():
 src=D/'p_alto';dst=D/'p_cauce';dst.mkdir(exist_ok=True)
 o=Vuelta()
 prev=src/'Pliussa-fuente.npz';archivo=dst/prev.name
 old=read(src/'puntos.json');assert old['modelo']==sha(prev)
 with np.load(prev)as zz:
  data={k:zz[k]for k in zz.files}
  t=np.load(src/'altura_prueba.npy');r=data['r']
  ok,gr=principal(r)
  assert ok.sum()==11072 and (~ok).sum()==111 and len(gr)==6
  data['r']=r[ok]
  assert np.max(abs(r[ok][:,:,::2]-np.array([5977.,1399.])))<.475*160.
  # Sólo la banda continua del canal. No hornear islas de triángulos lejos del meandro.
  if not archivo.exists():np.savez_compressed(archivo,**data)
  with np.load(archivo)as n:assert all(np.array_equal(n[k],data[k])for k in data)
  # Verificar la línea mojada de la superficie y la máscara original de altas hierbas.
  ext=np.floor(o.raw.min(0)).astype(int)-10;mx=np.ceil(o.raw.max(0)).astype(int)+10
  eje=np.stack(np.meshgrid(*[np.arange(a,b) for a,b in zip(ext,mx)]),-1).reshape(-1,2)+.5
  g=suelo(eje,t);a=Plano(data['v']).top(eje)
  def agua(r):return a>np.maximum(g,Plano(r).top(eje))-.001
  assert np.array_equal(agua(r[ok]),agua(r))
  print(len(r),sum(ok),'muestras húmedas',sum(agua(r[ok])),flush=True)
 for f in ('texturas.json','altura_prueba.npy'):put(dst/f,(src/f).read_bytes())
 for k in ('project','pesos'):
  for p in (src/k).rglob('*'):
   if p.is_file():put(dst/p.relative_to(src),p.read_bytes())
 old.update(modelo=sha(archivo),sin_aislados=111,superficie_antes=sha(prev))
 save(dst/'puntos.json',old)
 calcular(D/'sol_cauce',patron,.00788,crudo=dst.name)
