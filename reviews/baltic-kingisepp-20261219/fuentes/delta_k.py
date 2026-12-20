"""Una celda con marca anterior. Solo el delta que comparten los dos pares nativos."""
from sector_k import *
def capas(base,antes,despues):
 propio=antes^despues
 externo=base^antes
 if externo&propio:raise ValueError('conflicto en las mismas marcas')
 resultado=base^propio
 assert resultado^base==propio and resultado^despues==externo
 assert (resultado&externo)==(base&externo)
 return resultado
def portada(a,b,c,esc):
 assert CONTEXTO==9
 x,y,z=[t.s['tiles'][0].ravel()for t in (a,b,c)]
 activo=y!=z
 assert not np.any(activo&~ens.expandir(esc['toca'],1))
 salida=x.copy();salida[activo]=y[activo]
 distintas=np.flatnonzero(activo&(x!=z))
 if not len(distintas):return salida.reshape(256,256),[]
 # No generalizar a otros terrenos ni sustituir un bloque de dos bytes completo.
 assert distintas.tolist()==[36941] and esc['origen']==ANT['mundo'] and code(a.buf)==ANT['mundo']
 anterior=Z/'ventana6'
 assert read(anterior/'seleccion.json')==esc
 def obtener(carpeta):
  p=anterior/carpeta
  rec=read(p/'recibo.json')
  doc=read(p/'sector.json')
  assert doc['entorno']==3 and doc['toca']==esc['toca'] and doc['original']==ANT['mundo']
  assert rec['codigo']==0 and rec['entrada']==sha(p/WRP) and rec['registro']==sha(p/'binarize.log')
  assert read(p/'entrada.json')['exe']==PINBIN
  m=ens.Mundo(p/'nativo/output'/WRP)
  assert rec['salida']==code(m.buf) and np.array_equal(m.h,a.h)
  return m
 cp=obtener('testigo');bp=obtener('intervencion')
 assert len(cp.obj)==5150 and len(c.obj)==24518 and len(bp.obj)-len(cp.obj)==len(b.obj)-len(c.obj)==len(esc['nuevos'])
 yy,zz=[w.s['tiles'][0].ravel()for w in (bp,cp)]
 # El par de radio 3 y el de radio 9 tienen que concordar en cada bit de cambio.
 assert np.array_equal(yy^zz,y^z)and np.array_equal(bp.per^cp.per,b.per^c.per)
 assert np.array_equal(yy[activo],y[activo]) and np.array_equal(zz[activo],z[activo])
 i=int(distintas[0]);f,h,j=map(int,(x[i],z[i],y[i]))
 assert (f,h,j)==(0xd410,0xcc10,0xce10)
 assert not any(ens.tile(o['matrix'])==i for o in esc['nuevos'])
 assert [o['id']for o in esc['cambios']if i in (ens.tile(o['matrix']),ens.tile(o['antes']))]==[17623767]
 assert [w.per[i]for w in (c,b,cp,bp)]==[a.per[i]]*4
 idx=np.where(ens.orden==i)[0].item()
 assert all(sorted(w.grupo(idx)['ids'])==sorted(a.grupo(idx)['ids'])for w in (c,b,cp,bp))
 origenes=[int(k)for k in np.flatnonzero((x==z)&(z==h)&(y==j))]
 assert origenes==[36684,36940]
 res=capas(f,h,j)
 # El resultado también está representado en las celdas del WRP original y en el compilado nativo.
 ejemplo=np.flatnonzero(x==res);assert len(ejemplo)>0
 assert sum(y==res)>0 and sum(z==res)>0
 assert res==0xd610 and int(x[i])^res==0x0200 and res^j==0x1800
 salida[i]=res
 assert np.array_equal(salida^x,y^z)
 log=dict(celda=i,anterior=hex(f),testigo=hex(h),nativo=hex(j),actual=hex(res),cambios=hex(h^j),heredado=hex(f^h),equivalentes=origenes,coincide_mundo=len(ejemplo),radios=[3,9],controles=[code(cp.buf),code(c.buf)],activos=[code(bp.buf),code(b.buf)],delta_igual=True)
 print('Control de marcas',i,hex(f),hex(res),origenes,len(ejemplo),flush=True)
 return salida.reshape(256,256),[log]
if __name__=='__main__':
 assert capas(0xd410,0xcc10,0xce10)==0xd610
 try:capas(0xd410,0xcc10,0xd410)
 except ValueError:pass
 else:raise AssertionError
 print('Se mantienen marcas separadas. Solape rechazado.')
