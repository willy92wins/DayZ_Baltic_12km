"""Lectura inmutable del mundo efectivamente empaquetado. Los centros locales usan X derecha y Z fondo."""
from base16 import *
DAT=T/'datos'
A=M['terreno']
def pin():
 assert q.vv.LARGE_MODEL_INVENTORIES.setdefault(A['catalogo'],A['inventario'])==A['inventario']
def mundo():
 pin();w=q.ens.Mundo(WPFILE)
 assert code(w.buf)==WP and code(w.carretera)==A['red'] and len(w.obj)==A['objetos'] and code(w.h.tobytes())==A['alturas']
 assert q.ens.inventario(w.n)==A['inventario'] and len(w.n)==A['catalogo']
 return w
@lru_cache(None)
def tabla(n):
 fn=BASE/n
 hd,ta,at=q.table(fn)
 t={k.lower():a for k,a in ta.items()};assert len(t)==len(ta)
 return t,at['prefix'].replace(chr(92),'/').lower().strip('/')
def fuente(p):
 if p.startswith(WORLD+'/'):return PBO,p[len(WORLD)+1:]
 pkg,fn=p.split('/',1)
 names=[n for n in M['archivos'] if Path(n).stem.lower()==pkg]
 if not names:names=[n for n in M['archivos']if tabla(n)[1]==pkg]
 n,=names
 return n,fn
def contenido(n,k):
 ta,prefix=tabla(n)
 with (BASE/n).open('rb') as f:return q.get(f,ta[k])
@lru_cache(None)
def forma(n):
 if n.startswith('dz/'):return fm.forma(n)
 return Forma(n,contenido(*fuente(n)))
def preparar():
 assert sha(WPFILE)==WP and code(contenido(PBO,WRP))==WP and code(contenido(PBO,q.NM))==M['malla']
 assert code(contenido(PBO,'config.bin'))==M['config']==sha(OT/'config10/config.bin')
 w=mundo()
 save(DAT/'nombres.json',w.n)
 b=io.BytesIO();np.save(b,w.h,allow_pickle=False);outdata(DAT/'alturas.npy',b.getvalue())
 assert all(w.n[k]==v['modelo']for k,v in ca.GR.items())
 a=w.obj;coords=a['matrix'][:,9::2].astype(float)
 tree=cKDTree(coords)
 sitios={}
 for d in M['oficios']:
  k=d['numero'];x,y,z=d['centro']
  ix=tree.query_ball_point([x,z],98.)
  ix=np.array(ix)[np.argsort(np.linalg.norm(coords[ix]-[x,z],axis=1))]
  assert set(d['objetos'])<=set(a[ix]['ids'])
  b=io.BytesIO();np.save(b,a[ix],allow_pickle=False);outdata(DAT/f'area{k:02d}.npy',b.getvalue())
  sitios[k]=dict(titular=d['nombre'],punto=d['centro'],vecinos=len(ix))
  print(k,len(ix),d['nombre'],[Path(w.n[o['model']]).stem for o in a[ix[:50]]if o['model']not in ca.GR][:8])
 conteo=np.bincount(a['model'],minlength=len(w.n)).tolist()
 save(DAT/'cantidad.json',conteo)
 save(E/'base.json',dict(mundo=WP,mapa=MP,malla=M['malla'],pbo=M['archivos'],objetos=len(a),ultimo=int(a['ids'].max()),catalogo=len(w.n),sitios=sitios))
 print('Punto de partida',len(a),int(a['ids'].max()),len(w.n),flush=True)
if __name__=='__main__':preparar()
