"""Comparar por esquina todas las caras. Comprobar la variante LZO de los vértices sin editar el lector compartido."""
from base_o import *
import bis_reader as br,odol_reader as od,control20
from contextlib import contextmanager
from collections import Counter
from scipy.spatial import cKDTree
@contextmanager
def lectura_estandar(usar,raw):
 assert raw[:8]==b'ODOL'+struct.pack('<I',56)
 # bis_reader.py:26,241 y odol_reader.py: read_compressed(n_verts * 12, stream="vertex").
 prev=br.lzo_variant_for
 if usar:
  assert br is sys.modules[od.BisReader.__module__]
  def variante(stream,version):
   return True if stream=='vertex' else prev(stream,version)
  br.lzo_variant_for=variante
 try:yield
 finally:
  if usar:br.lzo_variant_for=prev
def comprobar(ml,odl):
 a=odl.model_info.bounding_center;c=np.array([a.x,a.y,a.z])
 tabla=[]
 for level in odl.lods:
  if not level.faces:continue
  l,=[u for u in ml.lods if abs(u.resolution-level.resolution)<1e-5*max(1.,level.resolution)]
  v=np.asarray([q.coords for q in l.points],float)
  assert len(v)and np.isfinite(v).all()
  w=np.array([[p.x,p.y,p.z]for p in level.vertices])+c
  assert np.isfinite(w).all()
  delta,match=cKDTree(v).query(w)
  def ident(p):
   # Llevar las dos representaciones al mismo índice incluso con duplicados por costura UV.
   return np.unique(np.round(p,6),axis=0,return_inverse=True)[1].reshape(-1).tolist()
  ind=ident(v)
  reverse=[ind[i]for i in match]
  src=Counter(tuple(sorted(ind[q.point_index]for q in t.vertices))for t in l.faces)
  dst=Counter(tuple(sorted(reverse[q]for q in t.vertex_indices))for t in level.faces)
  # Los puntos con menos de 1 micra de separación pueden intercambiarse en compilación.
  fallo=sum((src-dst).values())+sum((dst-src).values())
  if fallo and delta.max()<2.e-5:
   close=cKDTree(v).query_pairs(2.e-5,output_type='ndarray')
   for i,j in close:
    z=min(ind[i],ind[j]);ind[i]=ind[j]=z
   reverse=[ind[i]for i in match]
   src=Counter(tuple(sorted(ind[q.point_index]for q in t.vertices))for t in l.faces)
   dst=Counter(tuple(sorted(reverse[q]for q in t.vertex_indices))for t in level.faces)
   fallo=sum((src-dst).values())+sum((dst-src).values())
  tabla.append(dict(nivel=level.resolution,caras=len(level.faces),maximo=float(delta.max()),vertices_fuera=int((delta>=2.e-5).sum()),caras_sin_par=int(fallo)))
 return tabla
def cotejo(ref,src,raw):
 ml=control20.pie.py.P3D(io.BytesIO(src))
 casos=[]
 assert raw[:8]==b'ODOL'+struct.pack('<I',56)
 for usar in (False,True):
  try:
   with lectura_estandar(usar,raw):
    odol=od.ODOL.from_bytes(raw,strict=True)
    assert not odol.lod_errors
    tab=comprobar(ml,odol)
    x=dict(modo='estandar'if usar else 'base',detalles=tab)
    casos.append(x)
    if len(tab)>=3 and not any(l['vertices_fuera']or l['caras_sin_par']for l in tab):
     return dict(ref=ref,mlod=code(src),odol=code(raw),variante=x['modo'],pruebas=casos)
  except (ValueError,RuntimeError,IndexError)as err:
   casos.append(dict(modo='estandar'if usar else'base',error=type(err).__name__))
 raise AssertionError((ref,casos))
def revisar(k):
 from modelos_o import carpeta
 root=carpeta(k);p=modelo(k)
 comp=cotejo(k,(root/'Fuente'/p).read_bytes(),(root/'project'/p).read_bytes())
 print(k,comp['variante'],sum(r['caras']for r in comp['pruebas'][-1]['detalles']),flush=True)
 guardar(root/'caras.json',comp)
 return comp
if __name__=='__main__':
 for k in sys.argv[1:]:revisar(k)
