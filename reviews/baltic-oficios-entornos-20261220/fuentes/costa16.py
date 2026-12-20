"""Conservar la marca heredada de la costa y comprobar la nueva en dos ventanas independientes."""
from union16 import *
def distintas(original,referencia,revision):
 anterior=original^referencia
 nuevo=referencia^revision
 if nuevo&anterior:raise ValueError('marcas incompatibles')
 r=original^nuevo
 if r^original!=nuevo or (r^revision)!=anterior:raise ValueError('resultado')
 return r
def costa(root,a,b,c,esc):
 assert read(root/'intervencion/sector.json')['entorno']==read(root/'testigo/sector.json')['entorno']==7
 x,y,z=[w.s['tiles'][0].ravel()for w in (a,b,c)]
 activo=y!=z
 assert not np.any(activo&~ens.expandir(esc['toca'],1))
 excepciones=np.flatnonzero(activo&(x!=z))
 if not len(excepciones):return (*banderas(a,b,c,esc),[])
 assert excepciones.tolist()==[39207]
 i=int(excepciones[0])
 assert i not in esc['toca'] and code(a.buf)==WP and esc['origen']==WP
 menor=T/'sect03'
 assert read(menor/'intervencion/sector.json')['entorno']==read(menor/'testigo/sector.json')['entorno']==4
 ap,bp,cp,ab=cargar(menor)
 assert ab==esc and code(ap.buf)==WP
 del ap
 assert len(cp.obj)==58316 and len(c.obj)==158792
 assert len(b.obj)-len(c.obj)==len(bp.obj)-len(cp.obj)==len(esc['nuevos'])
 yy,zz=[w.s['tiles'][0].ravel()for w in (bp,cp)]
 assert np.array_equal(yy^zz,y^z)and np.array_equal(bp.per^cp.per,b.per^c.per)
 assert np.array_equal(yy[activo],y[activo]) and np.array_equal(zz[activo],z[activo])
 ca,cb,cc=map(int,(x[i],z[i],y[i]))
 assert (ca,cb,cc)==(0xa9e0,0xa1e0,0xa3e0)
 assert [w.per[i]for w in (a,c,b,cp,bp)]==[0]*5
 j=np.flatnonzero(ens.orden==i).item()
 assert len(a.grupo(j))==9
 for w in (b,c,bp,cp):
  assert sorted(w.grupo(j)['ids'])==sorted(a.grupo(j)['ids'])
  assert mu.simbolos(w.trozo(j),w.grupo(j))==mu.simbolos(a.trozo(j),a.grupo(j))
 r=distintas(ca,cb,cc)
 assert r==0xabe0 and ca^r==0x200 and r^cc==0x800
 ejemplos={k:np.flatnonzero(w==r).tolist()for k,w in zip(('base','corto','amplio','corto_con','amplio_con'),[x,zz,z,yy,y])}
 assert all(ejemplos.values())
 salida=np.where(activo,y,x)
 salida[i]=r
 assert np.array_equal(salida^x,y^z)
 afecta=b.per!=c.per
 assert np.array_equal((a.per!=c.per)&afecta,np.zeros_like(afecta))
 assert not np.any(afecta.ravel()&~ens.expandir(esc['toca'],1))
 per=np.where(afecta,b.per,a.per)
 assert np.array_equal(per^a.per,b.per^c.per)
 ac=dict(celda=i,anterior=hex(ca),testigo=hex(cb),nativo=hex(cc),actual=hex(r),cambios=hex(cb^cc),heredado=hex(ca^cb),radios=[4,7],objetos=[len(cp.obj),len(c.obj)],controles=[code(cp.buf),code(c.buf)],activos=[code(bp.buf),code(b.buf)],delta_igual=True,ejemplos=ejemplos)
 print('Costa',i,hex(ca),hex(r),'objetos intactos',len(a.grupo(j)),flush=True)
 return salida.reshape(a.s['tiles'][0].shape),per,[ac]
if __name__=='__main__':
 assert distintas(0xa9e0,0xa1e0,0xa3e0)==0xabe0
 try:distintas(0xa9e0,0xa1e0,0xabe0)
 except ValueError:pass
 else:raise AssertionError
 print('Control positivo y negativo de las marcas correcto.')
