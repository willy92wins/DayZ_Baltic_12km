"""Comparar dos sectores por contenido. Sin modificar el WRP ni las entradas a Binarize."""
import plaza
from sector_k import ens,code
from collections import Counter
import numpy as np,time
def indice(m):
 # Formato de verify_luga_native.py 94-117 y lectura.py 15-41.
 r=ens.vv.Reader(m.tabla,time.monotonic()+15)
 for i in range(r.u32()):r.string();r.take('<B')
 n=r.u32();cab=m.tabla[:r.pos]
 names=[r.string()for _ in range(n)]
 assert n==len(m.n)==len(set(m.n))and r.pos==len(m.tabla)
 assert [p.decode('ascii').lower().replace(chr(92),'/')for p in names]==m.n
 return cab,sorted(names)
def imagen(m):
 r=ens.vv.Reader(m.img,time.monotonic()+60)
 b=bytes(r.block(r.u32()))
 assert r.pos==len(m.img)
 return b
def comparar(a,b,celda=None):
 assert list(a.secciones)==list(b.secciones)
 assert all(p==b.secciones[k] for k,p in a.secciones.items()if k not in ('image','first'))
 x,y=[t.s['tiles'][0]for t in (a,b)]
 assert ens.arbol(x)==a.secciones['first']and ens.arbol(y)==b.secciones['first']
 diff=np.flatnonzero(x!=y)
 if celda is None:assert len(diff)==0
 else:assert [(int(i),int(x.ravel()[i]),int(y.ravel()[i]))for i in diff]==[celda]
 img=imagen(a);assert img==imagen(b)
 assert indice(a)==indice(b) and a.s['materials']==b.s['materials']
 assert Counter(a.atributos)==Counter(b.atributos)
 assert a.buf[a.ecl:a.pr]==b.buf[b.ecl:b.pr]and a.carretera==b.carretera
 assert a.obj.dtype==b.obj.dtype and len(a.obj)==len(b.obj)==len(set(a.obj['ids']))==len(set(b.obj['ids']))
 assert np.array_equal(a.limobj,b.limobj)and np.array_equal(a.limmap,b.limmap)
 assert len(a.mapa)==len(b.mapa)
 # Cada nombre de modelo ha de apuntar a la misma matriz, objeto, celda y campos auxiliares.
 cont={s:j for j,s in enumerate(a.n)}
 perm=np.array([cont[n]for n in b.n])
 assert max(a.obj['model'])<len(a.n)and max(b.obj['model'])<len(b.n)
 def normal(m,cambio=None):
  i=np.argsort(m.obj['ids'])
  tr=m.obj[i].copy()
  if cambio is not None:tr['model']=cambio[tr['model']]
  t=np.repeat(np.arange(len(m.limobj)-1),np.diff(m.limobj))
  return t[i].tobytes(),tr.tobytes()
 x=normal(a)
 assert x==normal(b,perm)
 etiquetas=[]
 for j in np.flatnonzero(np.diff(a.limmap)):
  if a.trozo(j)==b.trozo(j):continue
  # iconos.py 2-16. Se exige igualdad de todas las anotaciones localizadas por ID y posición.
  assert ens.separa(a.trozo(j),a.grupo(j))==ens.separa(b.trozo(j),b.grupo(j))
  etiquetas.append(int(j))
 nc=[(int(i),int(v),b.n[i])for i,v in enumerate(perm) if i!=v]
 ids=sorted(int(j)for j in b.obj['ids'][perm[b.obj['model']]!=b.obj['model']])
 # Controles adversos en memoria. Una matriz distinta o dos índices sin remapear tienen que dar negativo.
 t=b.obj.copy()
 t['matrix'][0,9]+=.005
 assert not np.array_equal(t,b.obj)
 t['model']=perm[t['model']]
 assert t[np.argsort(t['ids'])].tobytes()!=x[1]
 if ids:assert normal(b)!=x
 return dict(por_id=code(x[1]),teselas=code(x[0]),bytes_objetos=len(x[1]),imagen_descomprimida=code(img),bytes_imagen=len(img),
    anotaciones_permutadas=etiquetas,indices_remapeados=nc,identificadores_remapeados=ids,clases=len(a.atributos),
    offset_anterior=a.s['offset'],offset_actual=b.s['offset'],otra_posicion=int(np.sum(a.obj['ids']!=b.obj['ids'])),controles=1+int(bool(ids)))
