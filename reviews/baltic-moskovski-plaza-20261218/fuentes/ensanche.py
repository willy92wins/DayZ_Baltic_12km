"""Superponer la plaza sobre el WRP de producción y verificar por separado el testigo y el resultado."""
from parcela import *
from sumar import simbolos
def confrontar(a,b,c,esc):
 radio=ens.expandir(esc['toca'],3)
 nuevos={q['id']:q for q in esc['nuevos']}
 assert len(nuevos)==23 and min(nuevos)>int(a.obj['ids'].max()) and max(nuevos)==19402535
 assert len(b.obj)==len(c.obj)+len(nuevos)
 assert set(b.obj['ids'])==set(c.obj['ids'])|set(nuevos)
 assert a.imagen()==c.imagen()==b.imagen()and a.s['subdivision']==c.s['subdivision']==b.s['subdivision']
 assert np.array_equal(a.h,b.h)and np.array_equal(a.h,c.h)
 assert np.array_equal(b.s['tiles'][1],c.s['tiles'][1])
 assert np.array_equal(np.array(c.s['peaks']),np.array(b.s['peaks']))
 adiciones=[];tipos=Counter();reordenados=0;conservar={}
 for i in np.flatnonzero(radio[ens.orden]):
  base,actual,testigo=[simbolos(t.trozo(i),t.grupo(i))for t in [a,b,c]]
  if base!=testigo:
   # Al rehacer la estación con su ODOL exterior cambian sólo los bytes de color
   # del icono. Fijar exactamente el registro distribuido antes de la intervención.
   orig,=(base-testigo).elements();ctrl,=(testigo-base).elements()
   assert orig[:40]==ctrl[:40]and len(orig)==len(ctrl)==44
   assert struct.unpack_from('<II',orig)==(3,19402512)and actual[ctrl]==testigo[ctrl]==1 and actual[orig]==0
   assert orig[-4:].hex()=='5e7482f5' and ctrl[-4:].hex()=='60767ff5'
   conservar[i]=(ctrl,orig)
  assert not testigo-actual,(i,testigo-actual)
  filas=set(a.grupo(i)['ids'])
  assert filas==set(c.grupo(i)['ids'])
  propias={u for u,q in nuevos.items()if ens.tile(np.asarray(q['matrix']))==ens.orden[i]}
  assert set(b.grupo(i)['ids'])==filas|propias
  for s in (actual-testigo).elements():
   tipo,uid=struct.unpack_from('<II',s)
   assert uid in propias,(i,tipo,uid)
   adiciones.append(dict(id=uid,tipo=tipo,bytes=len(s),tesela=int(ens.orden[i])))
  if c.trozo(i)!=a.trozo(i):reordenados+=1
  for s,n in base.items():tipos[struct.unpack_from('<I',s)[0]]+=n
 def diferencia(x,y,z):
  cambio=y!=z
  assert not np.any(cambio&~ens.expandir(esc['toca'],1))and np.array_equal(x[cambio],z[cambio])
  return np.where(cambio,y,x)
 pr=diferencia(*[t.s['tiles'][0].ravel()for t in (a,b,c)]).reshape(256,256)
 per=diferencia(a.per,b.per,c.per)
 print('Anotaciones',tipos,'altas',len(adiciones),'Δ control',reordenados,flush=True)
 assert len(conservar)==1 and sorted(u['id'] for u in adiciones)==sorted(nuevos)
 return pr,per,conservar,dict(m01_inalterado=True,nuevos=adiciones,entorno=int(radio.sum()),anteriores=tipos,permutaciones_en_testigo=reordenados)
def armar(root):
 testigo=Z/'testigo'
 a,b,c=[ens.Mundo(p)for p in (MAPA,root/'nativo/output'/WRP,testigo/'nativo/output'/WRP)]
 assert code(a.buf)==MADRE['mundo']
 assert code(c.buf)==read(testigo/'recibo.json')['salida']and code(b.buf)==read(root/'recibo.json')['salida']
 esc=read(root/'sector.json')
 assert esc['original']==code(a.buf)and esc['toca']==zona()
 primary,per,conservar,audit=confrontar(a,b,c,esc)
 ns,cat=ens.nombres_finales(a,b,esc)
 cs=ens.clase_final(a,b,c,esc)
 assert ns[:len(a.n)]==a.n and len(ns)==len(a.n)+2 and cs==a.atributos
 df,iconos,arboles=ens.objetos(a,b,c,esc,{},ns)
 for ct,org in conservar.values():
  assert iconos.count(ct)==1 and iconos.count(org)==0
  iconos=iconos.replace(ct,org)
 sec=a.secciones.copy()
 if not np.array_equal(primary,a.s['tiles'][0]):sec['first']=ens.arbol(primary)
 data=bytearray(b''.join(sec.values()))
 data+=cat+ens.u32(len(cs))+b''.join(x[-1]for x in cs)
 data+=arboles+ens.bloque(per.tobytes())+ens.bloque(a.s['subdivision'])
 data+=ens.u32(df['ids'].max())+ens.u32(len(a.carretera))+a.carretera
 off=len(data)
 data.extend(memoryview(df).cast('B'));data+=iconos
 print('WRP',len(data),'catálogo',len(ns),'clases',len(cs),'inicio',off,flush=True)
 f=grabar(root/'final'/WRP,data)
 w=ens.Mundo(f)
 assert code(w.buf)==code(data);del data
 assert w.s['offset']==off and np.array_equal(w.obj,df)and w.n==ns and w.atributos==cs
 assert w.s['max_id']==int(df['ids'].max())and w.carretera==a.carretera
 assert w.s['materials']==a.s['materials']and w.s['subdivision']==a.s['subdivision']
 assert np.array_equal(w.h,a.h)and np.array_equal(w.s['tiles'][0],primary)
 assert np.array_equal(w.s['tiles'][1],a.s['tiles'][1])and np.array_equal(w.per,per)
 assert all(v==w.secciones[m]for m,v in a.secciones.items()if m!='first')
 assert len(w.obj)==len(a.obj)+len(esc['nuevos'])
 afuera=~ens.expandir(esc['toca'],0)[ens.orden]
 for u,v in [(a.limobj,w.limobj),(a.limmap,w.limmap)]:assert np.array_equal(np.diff(u)[afuera],np.diff(v)[afuera])
 # Verificar bloques sin tocar, luego comparar por ID en cada tesela reordenada.
 inicio=0;registro=[]
 for j in [*np.flatnonzero(~afuera),65536]:
  assert memoryview(a.obj[a.limobj[inicio]:a.limobj[j]]).cast('B')==memoryview(w.obj[w.limobj[inicio]:w.limobj[j]]).cast('B')
  assert a.mapa[a.limmap[inicio]:a.limmap[j]]==w.mapa[w.limmap[inicio]:w.limmap[j]]
  if j==65536:break
  esperado=bytes(b.trozo(j))
  if j in conservar:esperado=esperado.replace(*conservar[j])
  assert w.trozo(j)==esperado
  ant=simbolos(a.trozo(j),a.grupo(j));actual=simbolos(w.trozo(j),w.grupo(j))
  assert not ant-actual and all(struct.unpack_from('<II',s)[1]>=19402513 for s in (actual-ant))
  ins={int(o['ids']):(o,k)for k,o in enumerate(w.grupo(j),int(w.limobj[j]))}
  assert len(ins)==len(w.grupo(j))
  for o in a.grupo(j):assert ins.pop(o['ids'])[0].tobytes()==o.tobytes()
  for uid,(o,k)in ins.items():
   q,=[q for q in esc['nuevos'] if q['id']==uid]
   assert ns[o['model']]==q['path']and o['reserved']==0 and o['shape']==2
   assert np.max(abs(o['matrix']-q['matrix']))<.00005 and np.array_equal(o['matrix'][9::2],q['matrix'][9::2])
   registro.append(dict(q,matrix=o['matrix'],modelo=int(o['model']),indice=k,tesela=int(ens.orden[j])))
  inicio=j+1
 registro.sort(key=lambda q:q['id'])
 assert [u['id']for u in registro]==list(range(19402513,19402536))
 roads=vv.roadnet.parse(w.buf[w.ini:off],(256,256,2048,2048,48.),time.monotonic()+120.)
 vv.roadnet.verify_serialized(roads,w.buf[w.ini:off])
 assert w.ini+roads['road_start']==w.pr
 save(root/'registro.json',registro)
 meta=dict(base=code(a.buf),wrp=code(w.buf),bytes=len(w.buf),offset=off,objetos=len(w.obj),altas=len(registro),vegetacion=MADRE['terreno']['vegetacion']+sum(x['uso']=='verde'for x in registro),xyz=0,movidos=0,nodos=0,alturas=code(w.h.tobytes()),catalogo=len(ns),inventario=ens.inventario(ns),clases=len(cs),clases_nuevas=0,vias=len(roads['roads']),red=code(w.carretera),simbolos=dict(antes=code(a.mapa),despues=code(w.mapa),**audit),teselas=esc['toca'],exteriores=int(afuera.sum()),banderas=dict(local=np.where(primary.ravel()!=a.s['tiles'][0].ravel())[0].tolist(),persistente=np.where(per!=a.per)[0].tolist()),testigo=code(c.buf),zona=code(b.buf))
 assert all(meta[k]==MADRE['terreno'][k] for k in ('alturas','red','vias'))
 print('WRP',meta['wrp'],meta['objetos'],meta['clases'],meta['banderas'],flush=True)
 return save(root/'wrp.json',meta)
if __name__=='__main__':armar(Z/sys.argv[1])
