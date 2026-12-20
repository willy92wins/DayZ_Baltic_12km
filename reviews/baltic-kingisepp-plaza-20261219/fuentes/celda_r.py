"""Integrar la única marca cambiada por el compilador del sector. Conservar todo el resto del mundo."""
import plaza as pk
from sector_k import ens,code,read,save,WRP,grabar
import numpy as np
from time import monotonic
CAMBIO=(36427,61264,61008)
def aplicar(origen,previo,nuevo):
 i,antes,despues=CAMBIO
 assert np.flatnonzero(previo!=nuevo).tolist()==[i]
 assert antes==int(previo.ravel()[i])==int(origen.ravel()[i]) and int(nuevo.ravel()[i])==despues
 assert antes^despues==0x100
 z=origen.copy()
 z.ravel()[i]=nuevo.ravel()[i]
 assert np.array_equal(origen^z,previo^nuevo)
 return z
def calcular(root,a,b):
 cfg=read(root/'seleccion.json')
 assert CAMBIO[0]in cfg['toca']
 info=pk.A['terreno']
 assert ens.vv.LARGE_MODEL_INVENTORIES.setdefault(info['catalogo'],info['inventario'])==info['inventario']
 m=ens.Mundo(pk.VENTANA/'final'/WRP)
 assert code(m.buf)==info['wrp']==pk.A['mundo']==read(pk.EV/'base.json')['mundo']
 assert len(m.obj)==info['objetos']and m.s['offset']==info['offset']
 assert all(code(n.h.tobytes())==info['alturas']for n in (a,b,m))
 u,v,w=[n.s['tiles'][0]for n in (m,a,b)]
 y=aplicar(u,v,w)
 for extra in (CAMBIO[0]+1,CAMBIO[0]):
  inval=w.copy();inval.ravel()[extra]^=2
  try:aplicar(u,v,inval)
  except AssertionError:pass
  else:raise AssertionError('marca incorrecta aceptada')
 pref=m.secciones.copy()
 assert ens.arbol(u)==pref['first']
 pref['first']=ens.arbol(y)
 start=sum(len(q)for q in m.secciones.values())
 assert len(pref['first'])==len(m.secciones['first'])
 out=b''.join(pref.values())+m.buf[start:]
 # Certificado de cambio de un solo byte. No depende de una dirección constante en disco.
 change=np.flatnonzero(np.frombuffer(m.buf,'u1')!=np.frombuffer(out,'u1'))
 assert len(change)==1
 j=int(change[0])
 assert j<start and m.buf[j]^out[j]==1
 ruta=grabar(root/'final'/WRP,out)
 mapa=ens.Mundo(ruta)
 assert len(mapa.buf)==len(m.buf)and mapa.buf[:j]==m.buf[:j]and mapa.buf[j+1:]==m.buf[j+1:]
 assert mapa.buf[j]==out[j]
 assert np.array_equal(mapa.s['tiles'][0],y) and np.array_equal(mapa.s['tiles'][1],m.s['tiles'][1])
 assert np.array_equal(mapa.h,m.h) and np.array_equal(mapa.per,m.per)
 assert mapa.n==m.n and mapa.atributos==m.atributos and mapa.carretera==m.carretera and mapa.mapa==m.mapa
 assert mapa.s['offset']==m.s['offset']and np.array_equal(mapa.obj,m.obj)
 carreteras=ens.vv.roadnet.parse(mapa.buf[mapa.ini:mapa.s['offset']],(256,256,2048,2048,48.),monotonic()+120.)
 ens.vv.roadnet.verify_serialized(carreteras,mapa.buf[mapa.ini:mapa.s['offset']])
 assert len(carreteras['roads'])==info['vias']and code(mapa.carretera)==info['red']
 prueba=dict(indice=CAMBIO[0],x=75,y=142,antes=CAMBIO[1],despues=CAMBIO[2],byte=j,bytes_modificados=1,pruebas_negativas=2,
             terreno=code(mapa.h.tobytes()),red=code(mapa.carretera),objetos=len(mapa.obj),mismos_bytes_fuera_del_indice=True)
 meta=dict(info,wrp=code(mapa.buf),base=info['wrp'],testigo=code(a.buf),zona=code(b.buf),ajuste_plaza=prueba,
           banderas_kingisepp_previo=info['banderas'],banderas=dict(local=[CAMBIO[0]],persistente=[]))
 save(root/'wrp.json',meta)
 print('WRP nuevo',meta['wrp'],'un byte en',j,'tesela',CAMBIO[0],flush=True)
 return meta
