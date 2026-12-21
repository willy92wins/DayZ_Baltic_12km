"""Incorporar únicamente los objetos y los cambios de los 61 sectores verificados."""
from union_n import *
# Los cambios previstos de posición se calculan antes de la compilación, contra el WRP ya validado.
WRP_FIJO='ce5cc6bd63bfb14546068eff2db21d3f61fc2fb2b37100f42e9030f1b934af81'
ORDEN_FIJO='a557d7c573d459be905251e26b0e3671af3af70fe39366b2850daece7ccc1b80'
OBJ_FIJO='1d958c1702b31fe1d2be7a5cf05b0ce7e93e5fd2a75b5a255c3a565b7344047b'
def conservar_orden(df,esc,root,datos,off,lim):
 # Se exige la misma colección de objetos en las teselas de destino. La única operación es ordenar por ID de referencia.
 # El registro de cambios de posición contiene únicamente las raíces de las orillas.
 src=T/'datos/orden-siverski.bin'
 reg=read(T/'datos/ajustes-siverski.json')
 assert reg['referencia']==WRP_FIJO and reg['verificados']==OBJ_FIJO and reg['orden']==ORDEN_FIJO
 assert sha(src)==ORDEN_FIJO and sha(T/'datos/ajustes-siverski.json')=='57ec39e0ef34cef4b51da851b0afea72564df3a0b6d9c35b24c5f7d5e03573b6'
 a={u['id']:u for u in esc['cambios']}
 for d in reg['cambios']:
  u=a[d['id']]
  assert u['k']=='SV'and u['motivo']=='ribera'and u['tesela']==d['actual']and u['matrix']==d['ahora']
 ids=np.fromfile(src,dtype='<u4')
 sel=np.flatnonzero(np.repeat(ens.expandir(esc['toca'],0)[ens.orden],np.diff(lim)))
 assert len(ids)==len(sel)==len(np.unique(ids))==reg['activos']
 ix=np.argsort(ids);tipos=df['ids'][sel];iy=np.argsort(tipos)
 assert np.array_equal(ids[ix],tipos[iy])
 nuevo=sel[ix];origen=sel[iy]
 assert np.array_equal(np.searchsorted(lim,nuevo,side='right'),np.searchsorted(lim,origen,side='right'))
 bruto=code(datos)
 igual=int(np.sum(nuevo==origen))
 df[nuevo]=df[origen]
 assert code(df[sel].tobytes())==OBJ_FIJO
 datos[off:off+df.nbytes]=memoryview(df).cast('B')
 r=dict(referencia=WRP_FIJO,antes=bruto,mundo=code(datos),orden=ORDEN_FIJO,activos=len(ids),verificados=OBJ_FIJO,indices_distintos=len(sel)-igual,ajustes=sha(T/'datos/ajustes-siverski.json'))
 print('Mismas instancias por tesela',len(sel),'cambios de orden',len(sel)-igual,flush=True)
 save(root/'orden.json',r)
def par_de_cauce(base,local):
 # Dos registros puntuales de un arroyo ajeno al tramo de Síverski pueden salir permutados.
 # Fijar su orden relativo al del padre. Las coordenadas y los identificadores deben ser los mismos.
 nd=96
 for v in (base,local):
  assert len(v)>=nd+32
  assert {struct.unpack_from('<II',v,q)for q in (nd,nd+16)}=={(22,16831567),(22,16831566)}
 a,b=base[nd:nd+16],base[nd+16:nd+32]
 assert struct.unpack_from('<II',a)==(22,16831567)
 assert local[nd:nd+32]in (a+b,b+a)
 if local[nd:nd+32]==b+a:local=local[:nd]+local[nd+16:nd+32]+local[nd:nd+16]+local[nd+32:]
 assert code(local)=='23494b02058ce3ed998568cd1e2f3474ee64fac90b9c593c7609edad393ee8fe'
 return local
def respetar_simbolos(a,b,esc):
 j=40273
 assert ens.orden[j]==46165 and int(ens.orden[j])in esc['toca']
 base,local=bytes(a.trozo(j)),bytes(b.trozo(j))
 orden=par_de_cauce(base,local)
 assert simbolos(orden,b.grupo(j))==simbolos(local,b.grupo(j))
 if orden!=local:
  m=bytearray(b.mapa)
  m[b.limmap[j]:b.limmap[j+1]]=orden
  b.mapa=memoryview(m)
 assert bytes(b.trozo(j))==orden
 return dict(tesela=46165,ids=[16831567,16831566],antes=code(local),despues=code(orden))
def fusion(root,otro):
 a,b,c,esc=cargar(root)
 ALTA0=int(a.obj['ids'].max())+1
 audit=iconos(a,b,c,esc)
 if 'margen'in esc.get('placa',{}):audit['orden_cauce']=respetar_simbolos(a,b,esc)
 primary,per,anotaciones,otras=banderas(root,a,b,c,esc,otro)
 cs,corr=clases(a,b,c,esc,otras)
 ns,cat=ens.nombres_finales(a,b,dict(esc,nuevos=esc['nuevos']+esc['cambios']))
 assert ns[:len(a.n)]==a.n and sorted(ns[len(a.n):])==esc['incorporados']
 t=b.h
 assert np.array_equal(t,ss.alturas(a,esc))and np.array_equal(c.h,a.h)
 datos={q['id']:q for q in esc['cambios']};e={};viejos={}
 for j in np.flatnonzero(ens.expandir(esc['toca'],0)[ens.orden]):
  for row in a.grupo(j):
   uid=int(row['ids'])
   assert uid not in viejos
   viejos[uid]=row
   if uid in datos:
    q=datos[uid];o=row.copy()
    assert a.n[o['model']]==q.get('prevpath',q['path']) and np.array_equal(o['matrix'],q['antes'])
    if 'prevpath'in q:o['model']=ns.index(q['path'])
    o['matrix']=q['matrix'];e[uid]=o
 assert set(e)==set(datos)
 df,simbolos,arboles=ens.objetos(a,b,c,esc,e,ns)
 sec=a.secciones.copy()
 if esc['nodos']:
  assert int((a.h!=t).sum())==len(esc['nodos'])
  # El compilador sectorial marca dos celdas ajenas de forma distinta al mapa completo.
  # El testigo y la propuesta deben coincidir entre sí. Se retiene la sección del padre íntegra.
  x,y,z=[w.s['tiles'][1].ravel()for w in (a,b,c)]
  assert np.array_equal(y,z)and not np.any((x!=z)&ens.expandir(esc['toca'],0))
  assert np.all(x[x!=z]==48)and np.all(z[x!=z]==3) and np.sum(x!=z)==2
  print('Se conserva la sección auxiliar',np.flatnonzero(x!=z),flush=True)
  sec['height']=b.secciones['height']
 if not np.array_equal(primary,a.s['tiles'][0]):sec['first']=ens.arbol(primary)
 va,vb,vc=[set(map(tuple,w.s['peaks']))for w in (a,b,c)]
 assert vb==vc
 data=bytearray(b''.join(sec.values()))
 data+=cat+ens.u32(len(cs))+b''.join(x[-1]for x in cs)
 data+=arboles+ens.bloque(per.tobytes())+ens.bloque(a.s['subdivision'])
 data+=ens.u32(df['ids'].max())+ens.u32(len(a.carretera))+a.carretera
 off=len(data)
 data.extend(memoryview(df).cast('B'));data+=simbolos
 if 'margen'in esc.get('placa',{}):
  local=ens.expandir(esc['toca'],0)[ens.orden]
  limites=np.r_[0,np.cumsum(np.where(local,np.diff(b.limobj),np.diff(a.limobj)))]
  assert limites[-1]==len(df)
  conservar_orden(df,esc,root,data,off,limites)
 print('WRP',len(data),'catálogo',len(ns),'clases',len(cs),'inicio',off,flush=True)
 f=ss.grabar(root/'final'/WRP,data)
 w=ens.Mundo(f)
 assert code(w.buf)==code(data);del data
 assert mu.icono_estacion(w)[1]==mu.icono_estacion(a)[1]
 assert w.s['offset']==off and np.array_equal(w.obj,df)and w.n==ns and w.atributos==cs
 assert w.s['max_id']==int(df['ids'].max())and w.carretera==a.carretera
 assert w.s['materials']==a.s['materials']and w.s['subdivision']==a.s['subdivision']
 assert np.array_equal(w.h,t)and np.array_equal(w.s['tiles'][0],primary)
 assert np.array_equal(w.s['tiles'][1],a.s['tiles'][1])and np.array_equal(w.per,per)
 assert all(v==w.secciones[m]for m,v in a.secciones.items()if m not in ('first','height','peaks'))
 assert len(w.obj)==len(a.obj)+len(esc['nuevos'])
 afuera=~ens.expandir(esc['toca'],0)[ens.orden]
 for u,v in [(a.limobj,w.limobj),(a.limmap,w.limmap)]:assert np.array_equal(np.diff(u)[afuera],np.diff(v)[afuera])
 assert set(map(tuple,w.s['peaks']))==(va-(vc-vb))|(vb-vc)
 inicio=0;registro=[];vias={};nuevos={q['id']:q for q in esc['nuevos']};vistos=set()
 for j in [*np.flatnonzero(~afuera),65536]:
  assert memoryview(a.obj[a.limobj[inicio]:a.limobj[j]]).cast('B')==memoryview(w.obj[w.limobj[inicio]:w.limobj[j]]).cast('B')
  assert a.mapa[a.limmap[inicio]:a.limmap[j]]==w.mapa[w.limmap[inicio]:w.limmap[j]]
  if j==65536:break
  assert w.trozo(j)==b.trozo(j)
  for k,o in enumerate(w.grupo(j),int(w.limobj[j])):
   uid=int(o['ids']);assert uid not in vistos;vistos.add(uid)
   if uid in nuevos:
    q=nuevos[uid]
    assert ns[o['model']]==q['path']and o['reserved']==0 and o['shape']==2
    assert np.max(abs(o['matrix']-q['matrix']))<.00005 and np.array_equal(o['matrix'][9::2],q['matrix'][9::2])
    vias[uid]=k
    registro.append(dict(q,matrix=o['matrix'],modelo=int(o['model']),indice=k,tesela=int(ens.orden[j])))
   else:
    vias[uid]=k
    assert o.tobytes()==e.get(uid,viejos[uid]).tobytes()
  inicio=j+1
 assert vistos==set(viejos)|set(nuevos)
 registro.sort(key=lambda q:q['id'])
 uids={d['id']%0x400000 for d in registro}
 clases_uid={u[3]%0x400000:u for u in w.atributos if u[3]%0x400000 in uids}
 for dato in registro:
  cat=clases_uid.get(dato['id']%0x400000)
  if cat and cat[1]==dato['path']and np.linalg.norm(dato['matrix'][9:]-cat[2])<.001:dato['clase']=cat[0]
 print('Clases de edificios por modelo',sorted({d['n']for d in registro if 'salidas'in d and 'clase'not in d}))
 assert [u['id']for u in registro]==list(range(ALTA0,ALTA0+len(esc['nuevos'])))
 roads=vv.roadnet.parse(w.buf[w.ini:off],(256,256,2048,2048,48.),time.monotonic()+120.)
 vv.roadnet.verify_serialized(roads,w.buf[w.ini:off])
 assert w.ini+roads['road_start']==w.pr
 save(root/'registro.json',registro)
 for ob in esc['cambios']:
  s=vias[ob['id']];o=w.obj[s];assert o['ids']==ob['id']
  ob['indice_antes']=ob['indice']
  assert ns[o['model']]==ob['path']and np.array_equal(o['matrix'],ob['matrix'])
  ob.update(indice=int(s),modelo=int(o['model']),tesela=int(ens.tile(o['matrix'])))
 save(root/'ajustes.json',esc['cambios'])
 meta=dict(base=code(a.buf),wrp=code(w.buf),bytes=len(w.buf),offset=off,objetos=len(w.obj),altas=len(registro),vegetacion=M['terreno']['vegetacion']+sum(q.get('uso')=='vegetación'for q in registro),xyz=len(e),movidos=len(e),nodos=int((t!=a.h).sum()),alturas=code(w.h.tobytes()),catalogo=len(ns),inventario=ens.inventario(ns),clases=len(cs),clases_nuevas=len(cs)-len(a.atributos),clases_reubicadas=corr,picos_delta=len(vb^vc),vias=len(roads['roads']),red=code(w.carretera),simbolos=dict(antes=code(a.mapa),despues=code(w.mapa),**audit),teselas=esc['toca'],exteriores=int(afuera.sum()),banderas=dict(costa=anotaciones,local=np.where(primary.ravel()!=a.s['tiles'][0].ravel())[0].tolist(),persistente=np.where(per!=a.per)[0].tolist()),testigo=code(c.buf),zona=code(b.buf))
 assert all(meta[k]==M['terreno'][k] for k in ('red','vias'))
 print('WRP',meta['wrp'],meta['objetos'],meta['clases'],meta['nodos'],flush=True)
 return save(root/'wrp.json',meta)
if __name__=='__main__':fusion(T/sys.argv[1],T/sys.argv[2])
