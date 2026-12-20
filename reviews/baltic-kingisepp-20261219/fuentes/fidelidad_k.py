"""Lectura de los ODOL finales. Despiece de caras, sin estimar visibilidad ni FPS."""
from lote_k import *
from material_k import LIGA,pbr
from despiece_k import LOTE
def nombre(n):return n.lower().replace(chr(92),'/').lstrip('/')
def medicion(n,l,ref):
 t=np.array([len(f.vertex_indices)-2 for f in l.faces])
 assert t.min()==1 or t.min()==2
 assert t.max()<=2 and len(l.vertices)<32768
 assert len(l.faces)==ref['caras'] and t.sum()==ref['tris'],(n,len(l.faces),ref['caras'],t.sum(),ref['tris'])
 grupos={};falta=set(range(len(t)));rec=set()
 for s in l.sections:
  assert s.texture_index>=0 and s.material_index>=0,(n,s.texture_index,s.material_index)
  col=nombre(l.textures[s.texture_index]);m=l.materials[s.material_index]
  ruta=nombre(m.material_name)
  normal=[nombre(u.texture)for u in m.stage_textures if u.texture and not u.texture.startswith('#')]
  a=s.get_face_indices(l.faces)
  assert len(a)and set(a)<=falta
  falta.difference_update(a)
  key=Path(ruta).stem
  if col.startswith('dz/'):
   assert key in LIGA and col==pbr(key)[0]and set(pbr(key)[1:])<=set(normal),(key,col,normal)
   rec.update(pbr(key))
  else:assert col.startswith(WORLD+'/'),col
  assert ruta.startswith(WORLD+'/')and ruta.endswith('.rvmat'),ruta
  grupos.setdefault(col,[]).extend(a)
 assert not falta
 return dict(triangulos=int(t.sum()),vertices=len(l.vertices),secciones=len(l.sections),caras=len(l.faces),dz=sorted(rec),texturas={k:len(v)for k,v in grupos.items()})
def recuento(dst,build,ext,mat,piso):
 fichas={}
 for q in (build,ext):fichas.update(read(q/'pieza.json')['ficheros'])
 nas={};r=set()
 for k in MODS:
  n=PIEZAS[k]
  f=asignar(k,build,ext)/'native/output'/(n+'.p3d')
  src=fichas[n];data=f.read_bytes();assert code(data)==src['odol']
  model=od.ODOL.from_bytes(data,strict=True)
  nv=len(src['log'])
  assert not model.lod_errors and model.version==56
  assert list(model.resolutions[:nv])==list(range(1,nv+1))
  assert len(model.lods)>=nv
  vis=[medicion(n,l,a)for l,a in zip(model.lods,src['log'])]
  nas[k]=dict(nombre=n,odol=code(data),bytes=len(data),version=model.version,niveles=vis)
  r.update(x for q in vis for x in q['dz'])
  print(k,[s['triangulos']for s in vis],'secciones',[q['secciones']for q in vis],'texturas y normales',len(vis[0]['dz']),flush=True)
 a=read(mat/'materia.json');b=read(piso/'materia.json')
 assert r==set(a['referencias']),(sorted(set(a['referencias'])-r),sorted(r-set(a['referencias'])))
 total={}
 for k,piezas in LOTE.items():
  niveles=[dict(nivel=i+1,**{j:sum(nas[n]['niveles'][i][j]for n in piezas)for j in ('triangulos','vertices','secciones')})for i in range(5)]
  assert all(q['triangulos']>w['triangulos']for q,w in zip(niveles,niveles[1:]))
  total[k]=niveles
  print(k,[(q['triangulos'],q['secciones'])for q in niveles],flush=True)
 save(dst/'niveles.json',dict(obra=total,detalle=nas,vanilla=a['referencias'],capas=list(LIGA),paa=len(a['paa'])+len(b['paa']),rvmat=len(a['mat'])+len(b['mat']),lectura='Triángulos y secciones visibles por nivel en los ODOL del edificio y su interior, sin las capas técnicas ni las parcelas exteriores.'))
if __name__=='__main__':recuento(*(Z/k for k in sys.argv[1:]))
