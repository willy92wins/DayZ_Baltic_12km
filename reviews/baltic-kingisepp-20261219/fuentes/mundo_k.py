"""Fusión limitada a las teselas de Kingisepp. Validar todas las demás por su contenido binario."""
from sector_k import *
from delta_k import portada
from collections import Counter
def simbolos(d,grupo):
 otros,pt=ens.separa(d,grupo);i=0
 anchos={3:44,4:44,20:44,23:16,24:40,29:44,32:40,35:33,40:16,42:44}
 while i<len(otros):
  k,uid=struct.unpack_from('<II',otros,i);n=anchos[k]
  row,=grupo[grupo['ids']==uid]
  reg=otros[i:i+n]
  if n==16:assert reg[8:]==row['matrix'][9::2].tobytes()
  pt[reg]+=1;i+=n
 assert sum(len(s)*n for s,n in pt.items())==len(d)
 return pt
def confrontar(a,b,c,esc):
 radio=ens.expandir(esc['toca'],CONTEXTO)
 nuevos={q['id']for q in esc['nuevos']};viejos={q['id']for q in esc['cambios']}
 assert nuevos==set(range(ALTA0,ALTA0+len(esc['nuevos']))) and min(nuevos)>int(a.obj['ids'].max()) and not nuevos&viejos
 assert len(b.obj)==len(c.obj)+len(nuevos)
 assert set(b.obj['ids'])==set(c.obj['ids'])|nuevos
 assert a.imagen()==c.imagen()==b.imagen()and a.s['subdivision']==c.s['subdivision']==b.s['subdivision']
 assert np.array_equal(a.h,c.h) and code(b.h.tobytes())==esc['terreno']
 assert np.array_equal(b.s['tiles'][1],c.s['tiles'][1])
 for w in [b,c]:
  assert np.array_equal(vv.Reader(w.secciones['materials'],time.monotonic()+15).tree(2,256,256),vv.Reader(a.secciones['materials'],time.monotonic()+15).tree(2,256,256))
 salen=[];entran=[];reordenados=0
 for i in np.flatnonzero(radio[ens.orden]):
  base,actual,testigo=[simbolos(t.trozo(i),t.grupo(i))for t in [a,b,c]]
  # El orden interno de los símbolos puede variar, su contenido no.
  assert base==testigo,(i,(base-testigo).most_common(1),(testigo-base).most_common(1))
  assert set(a.grupo(i)['ids'])==set(c.grupo(i)['ids'])
  if c.trozo(i)!=a.trozo(i):reordenados+=1
  if ens.orden[i]not in esc['toca']:assert base==actual
  salen.extend(struct.unpack_from('<II',o)for o in (base-actual).elements())
  entran.extend(struct.unpack_from('<II',o)for o in (actual-base).elements())
 assert {uid for tipo,uid in salen}<=viejos
 assert Counter(salen)==Counter(q for q in entran if q[1]not in nuevos)
 adiciones=[(tipo,uid)for tipo,uid in entran if uid in nuevos]
 regs={u['id']:u for u in esc['nuevos']}
 print('Diferencias de símbolos:',len(salen),len(adiciones),Counter(t for t,u in adiciones),flush=True)
 # Cada objeto produce un registro. Las tiras sin Geometry son puntos de tipo 22.
 mapa={uid:tipo for tipo,uid in adiciones}
 assert len(mapa)==len(adiciones) and set(mapa)==nuevos
 for i,o in regs.items():
  if o['ref']in KM:assert mapa[i]in (3,4)
  if o['ref']in RUTAS:assert mapa[i]==22
 def diferencia(x,y,z):
  cambio=y!=z
  assert not np.any(cambio&~ens.expandir(esc['toca'],1))and np.array_equal(x[cambio],z[cambio])
  return np.where(cambio,y,x)
 pr,acta=portada(a,b,c,esc)
 per=diferencia(a.per,b.per,c.per)
 return pr,per,dict(nuevos=adiciones,marcas=acta,entorno=int(radio.sum()),reubicados=len(salen),permutaciones_en_testigo=reordenados)
def clases(a,b,c,esc):
 assert set(c.atributos)<=set(a.atributos)
 altas={q['id']%0x400000:q for q in esc['nuevos']}
 correccion={q['id']%0x400000:q for q in esc['cambios']}
 todo=altas|correccion
 assert len(todo)==len(esc['nuevos'])+len(esc['cambios'])
 lista=a.atributos.copy();antes=set(c.atributos)-set(b.atributos)
 pendiente=set(antes)
 neu=[]
 for it in b.atributos:
  if it in set(c.atributos):continue
  nom,path,xyz,i,aux,raw=it
  j=i%0x400000;ob=todo[j]
  assert path==ob['path']and np.max(abs(np.asarray(xyz)-ob['matrix'][9:]))<.00005
  if j in altas:
   if ob['ref']in KM:assert nom.lower()==CASAS[ob['ref']].lower()
   else:
    assert path.startswith('dz/') and nom.lower().startswith('land_'),(path,nom)
    assert (nom,path)in {(f,g)for f,g,*_ in a.atributos},(path,nom)
   neu.append(it)
  else:
   antiguo,=[q for q in antes if q[:2]==it[:2]and q[3:5]==it[3:5]]
   assert np.max(abs(np.asarray(antiguo[2])-ob['antes'][9:]))<.00005
   lista[lista.index(antiguo)]=it;pendiente.remove(antiguo)
 assert not pendiente and {FORMAS[k]for k in CASAS}<={q[1]for q in neu}
 print('Nuevas clases reales',len(neu),'ajustadas',len(antes),flush=True)
 assert len(set(q[3:5]for q in neu))==len(neu) and not set(q[3:5]for q in neu)&set(q[3:5]for q in lista)
 return lista+neu,[q[:-1]for q in antes]
def juntar(root,raiz):
 esc=read(root/'seleccion.json')
 assert esc==operacion(raiz)
 a,b,c=[ens.Mundo(p)for p in (MAPA,root/'intervencion/nativo/output'/WRP,root/'testigo/nativo/output'/WRP)]
 assert code(a.buf)==ANT['mundo']
 for w,n in [(b,'intervencion'),(c,'testigo')]:
  assert read(root/n/'sector.json')['entorno']==CONTEXTO
  r=read(root/n/'recibo.json')
  assert r['salida']==code(w.buf)and r['codigo']==0 and r['registro']==sha(root/n/'binarize.log')
 primary,per,audit=confrontar(a,b,c,esc)
 ns,cat=ens.nombres_finales(a,b,esc)
 cs,corr=clases(a,b,c,esc)
 assert ns[:len(a.n)]==a.n and len(ns)==len(a.n)+len(MODS)
 assert set(ns[len(a.n):])==set(FORMAS.values())
 assert np.array_equal(np.array(c.s['peaks']),np.array(b.s['peaks']))and np.array_equal(a.h,b.h)
 datos={q['id']:q for q in esc['cambios']};e={};viejos={}
 for j in np.flatnonzero(ens.expandir(esc['toca'],0)[ens.orden]):
  for row in a.grupo(j):
   uid=int(row['ids'])
   assert uid not in viejos
   viejos[uid]=row
   if uid in datos:
    q=datos[uid];o=row.copy()
    assert a.n[o['model']]==q['path'] and np.array_equal(o['matrix'],q['antes'])
    o['matrix']=q['matrix'];e[uid]=o
 assert set(e)==set(datos)
 df,iconos,arboles=ens.objetos(a,b,c,esc,e,ns)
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
 assert np.array_equal(w.s['peaks'],a.s['peaks'])
 inicio=0;registro=[];nuevos={q['id']:q for q in esc['nuevos']};vistos=set()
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
    registro.append(dict(q,matrix=o['matrix'],modelo=int(o['model']),indice=k,tesela=int(ens.orden[j])))
   else:assert o.tobytes()==e.get(uid,viejos[uid]).tobytes()
  inicio=j+1
 assert vistos==set(viejos)|set(nuevos)
 registro.sort(key=lambda q:q['id'])
 assert [u['id']for u in registro]==list(range(ALTA0,ALTA0+len(esc['nuevos'])))
 roads=vv.roadnet.parse(w.buf[w.ini:off],(256,256,2048,2048,48.),time.monotonic()+120.)
 vv.roadnet.verify_serialized(roads,w.buf[w.ini:off])
 assert w.ini+roads['road_start']==w.pr
 save(root/'registro.json',registro)
 meta=dict(base=code(a.buf),wrp=code(w.buf),bytes=len(w.buf),offset=off,objetos=len(w.obj),altas=len(registro),vegetacion=ANT['terreno']['vegetacion'],xyz=len(e),movidos=len(datos),nodos=0,alturas=code(w.h.tobytes()),catalogo=len(ns),inventario=ens.inventario(ns),clases=len(cs),clases_nuevas=len(cs)-len(a.atributos),clases_reubicadas=corr,picos_delta=0,vias=len(roads['roads']),red=code(w.carretera),simbolos=dict(antes=code(a.mapa),despues=code(w.mapa),**audit),teselas=esc['toca'],exteriores=int(afuera.sum()),banderas=dict(local=np.where(primary.ravel()!=a.s['tiles'][0].ravel())[0].tolist(),persistente=np.where(per!=a.per)[0].tolist()),testigo=code(c.buf),zona=code(b.buf))
 assert all(meta[k]==ANT['terreno'][k] for k in ('alturas','red','vias'))
 print('WRP',meta['wrp'],meta['objetos'],meta['clases'],meta['banderas'],flush=True)
 return save(root/'wrp.json',meta)
if __name__=='__main__':juntar(*(Z/p for p in sys.argv[1:]))
