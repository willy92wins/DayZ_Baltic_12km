"""Determina la variante de lectura por paridad con los polígonos orientados del MLOD emitido."""
from taller_v import *
import bis_reader
from scipy.spatial import cKDTree
def odol56(path,estandar=False):
 lector=bis_reader.lzo_variant_for
 try:
  if estandar:bis_reader.lzo_variant_for=lambda stream,version:True if stream=='vertex' else lector(stream,version)
  return od.ODOL.from_bytes(path.read_bytes(),strict=True)
 finally:bis_reader.lzo_variant_for=lector
def tri(lista,ix):
 # Binarize permite otra esquina inicial conservando la orientación de la cara.
 def ciclo(f):
  v=tuple(ix[j]for j in f)
  return min(v[t:]+v[:t]for t in range(len(v)))
 return Counter(ciclo(f)for f in lista)
def iguales(l0,m,l):
 p=A([q.coords for q in l0.points])
 v=A([vec(q)for q in l.vertices])+vec(m.model_info.bounding_center)
 if not len(v):return dict(vertices=0,solo_nativo=0,solo_fuente=len(l0.faces),error=0)
 tree=cKDTree(p)
 dif,j=tree.query(v);d=float(dif.max())
 if d>5.e-5:return dict(vertices=len(v),solo_nativo=-1,solo_fuente=-1,error=d)
 ix=tree.query(p)[1].tolist()
 a=tri([[v.point_index for v in f.vertices] for f in l0.faces],ix)
 # Convención ODOL opuesta a MLOD. Se preserva el ciclo, incluso en caras de cuatro vértices.
 b=tri([f.vertex_indices[::-1] for f in l.faces],j.tolist())
 return dict(vertices=len(v),caras=sum(b.values()),triangulos=sum((len(a)-2)*n for a,n in b.items()),solo_nativo=sum((b-a).values()),solo_fuente=sum((a-b).values()),error=d,proxies=len(l.proxies))
def ejecutar(k,ver):
 r=T/'piezas'/k/ver
 n=pref(k);src=r/'obra/Fuente'/n/(n+'.p3d');pack=r/'nativo/stage'/n/(n+'.p3d')
 assert sha(src)==read(r/'edicion.json')['mlod']and sha(pack)==read(r/'nativo.json')['sha']
 with src.open('rb') as f:raw=py.P3D(f)
 datos=dict(mlod=sha(src),odol=sha(pack),alternativas={})
 for variant in (False,True):
  m=odol56(pack,variant)
  levels={}
  for l in m.lods:
   q=kind(l)
   if q==10000:continue
   levels[str(q)]=iguales(select_lod(raw,q),m,l)
  valido=all(x['solo_nativo']==0 and x['solo_fuente']==0 and x['error']<=5.e-5 for x in levels.values())
  datos['alternativas'][str(variant)]=levels
  if valido:datos['estandar']=variant
  print(k,ver,variant,'OK' if valido else [(r,x['solo_nativo'],x['solo_fuente'],round(x['error'],4))for r,x in levels.items()if x['solo_nativo']or x['solo_fuente']or x['error']>5.e-5],flush=True)
  if valido:break
 save(r/'paridad.json',datos)
 return 'estandar'in datos
if __name__=='__main__':
 vs=read(F/'versiones.json')
 for k in (sys.argv[1:]or KS):ejecutar(k,vs[k])
