"""Control complementario de las dos celdas que vienen con distinto byte alto en el padre.

Se acepta únicamente el valor absoluto generado por Binarize en ambos radios y solo
para celdas cuyo contenido ha cambiado. Sin inferir el significado de bits aislados.
"""
from sector20 import *
def comparar(a,b,c,esc,dir7):
 x,y,z=[t.s['tiles'][0].ravel()for t in (a,b,c)]
 activo=y!=z
 assert not np.any(activo&~ens.expandir(esc['toca'],1))
 diferencias=np.flatnonzero(activo&(x!=z))
 if not len(diferencias):return np.where(activo,y,x).reshape(256,256),[]
 assert set(diferencias)<={48347,55265}and CONTEXTO==4
 assert read(dir7/'seleccion.json')==esc
 def obtener(sub,w):
  p=dir7/sub;r=read(p/'recibo.json');m=read(p/'sector.json')
  assert m['entorno']==7 and m['toca']==esc['toca'] and m['original']==ANT['mundo']
  assert r['codigo']==0 and r['entrada']==sha(p/WRP) and r['registro']==sha(p/'binarize.log')
  assert read(p/'entrada.json')['exe']==sec.PINBIN
  q=ens.Mundo(p/'nativo/output'/WRP)
  assert r['salida']==code(q.buf)and np.array_equal(q.h,w.h)
  assert len(q.obj)>len(w.obj)*1.5
  return q
 cp=obtener('testigo',c);bp=obtener('intervencion',b)
 yy,zz=[w.s['tiles'][0].ravel()for w in (bp,cp)]
 assert np.array_equal(yy^zz,y^z)and np.array_equal(bp.per^cp.per,b.per^c.per)
 assert np.array_equal(yy[activo],y[activo]) and np.array_equal(zz[activo],z[activo])
 actas=[]
 for i in diferencias:
  i=int(i);u,v,w=map(int,(x[i],z[i],y[i]))
  assert (u,v,w)=={48347:(0x8604,0x8e04,0xce04),55265:(0xcc04,0xca04,0xce04)}[i]
  assert (u|w)==w and u&255==v&255==w&255
  assert i in esc['toca']
  j=np.flatnonzero(ens.orden==i)[0]
  assert a.per[i]==c.per[i]==cp.per[i]and bp.per[i]==b.per[i] and int(b.per[i])==int(a.per[i])|0x10
  assert set(a.grupo(j)['ids'])==set(c.grupo(j)['ids'])==set(cp.grupo(j)['ids'])
  assert set(b.grupo(j)['ids'])==set(bp.grupo(j)['ids'])
  nuevos=[o['id']for o in esc['nuevos']if ens.tile(o['matrix'])==i]
  assert len(nuevos)>=14 and set(nuevos)==set(b.grupo(j)['ids'])-set(c.grupo(j)['ids'])-{q['id']for q in esc['cambios']}
  assert sum(x==w)>0 and sum(zz==w)>0
  actas.append(dict(celda=i,padre=hex(u),testigo=hex(v),nativo=hex(w),radios=[4,7],equivalencias=int(sum(x==w)),nuevos=nuevos,originales=[code(c.buf),code(cp.buf)],actuales=[code(b.buf),code(bp.buf)]))
 print('Recompilación ampliada',len(cp.obj),len(bp.obj),diferencias,flush=True)
 return np.where(activo,y,x).reshape(256,256),actas
