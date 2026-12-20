"""Fusión del sector con el WRP de Kingisepp. Todos los ID previos ajenos a la operación se conservan."""
from sector20 import *
from collections import Counter
ALTA0=19402633
def sustituciones(esc):
 q=[v for v in esc['cambios']if 'prevpath'in v]
 if q:
  assert len(q)==1 and q[0]['id']==19401527 and q[0]['prevpath']=='dz/structures/residential/stores/city_stand_news1.p3d' and q[0]['path']=='baltic_msk_press/baltic_msk_press.p3d'
 return q
def simbolos(d,grupo):
 otros,pt=ens.separa(d,grupo);i=0
 anchos={3:44,4:44,15:16,20:44,21:44,23:16,24:40,29:44,31:40,32:40,35:33,39:16,40:16,42:44}
 while i<len(otros):
  k,uid=struct.unpack_from('<II',otros,i);n=anchos[k]
  row,=grupo[grupo['ids']==uid]
  reg=otros[i:i+n]
  if n==16:assert reg[8:]==row['matrix'][9::2].tobytes()
  pt[reg]+=1;i+=n
 assert sum(len(s)*n for s,n in pt.items())==len(d)
 return pt
def icono_estacion(w):
 j=59162;uid=19402512
 fila,=w.grupo(j)[w.grupo(j)['ids']==uid]
 assert w.n[fila['model']]==WORLD+'/moskovski/baltic_moskovski_m01.p3d' and fila['shape']==2
 v,=[bytes(s)for s in simbolos(w.trozo(j),w.grupo(j)).elements() if s[:8]==struct.pack('<II',3,uid)]
 return fila['matrix'],v
def conservar_estacion(a,b,c,esc):
 # El área cambia por el quiosco. Aislamos el único símbolo heredado que Binarize
 # colorea de otra manera incluso en los dos testigos sin quiosco.
 if not sustituciones(esc):return {}
 assert not any(t['id']==19402512 for t in esc['cambios']+esc['nuevos'])
 matriz,original=icono_estacion(a)
 assert len(original)==44 and original[-4:]==bytes([94,116,130,245])
 generado=original[:40]+bytes([96,118,127,245])
 dir7=Z/esc['control_ampliado']
 assert read(dir7/'seleccion.json')==esc
 for modo,w in [('testigo',c),('intervencion',b)]:
  p=dir7/modo
  ext=ens.Mundo(p/'nativo/output'/WRP)
  r=read(p/'recibo.json')
  assert read(p/'sector.json')['entorno']==7 and r['salida']==code(ext.buf)and r['codigo']==0
  for u in (w,ext):
   m,s=icono_estacion(u)
   assert np.array_equal(m,matriz) and s==generado,(m-matriz,s.hex())
  # Nueva vista del bloque de símbolos. Nunca se reescriben los WRP nativos.
  buf=bytes(w.mapa)
  assert buf.count(generado)==1 and original not in buf
  w.mapa=memoryview(buf.replace(generado,original))
  assert icono_estacion(w)[1]==original
 return dict(id=19402512,antes=original.hex(),nativo_dos_radios=generado.hex(),conservado=original.hex())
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
 mapa={uid:tipo for tipo,uid in adiciones}
 assert len(mapa)==len(adiciones)and set(mapa)==nuevos,(set(mapa)-nuevos,nuevos-set(mapa))
 for i,o in regs.items():
  if o['nombre']=='Land_Koporie_Memorial':assert mapa[i]==39
  if o['nombre']=='Land_Koporie_Puente':assert mapa[i]==32
  if o['uso']=='ribera':assert mapa[i]in (0,1,2)
 def diferencia(x,y,z):
  cambio=y!=z
  dif=np.flatnonzero(cambio&(x!=z))
  assert not np.any(cambio&~ens.expandir(esc['toca'],1))and not len(dif),[(int(i),int(x[i]),int(z[i]),int(y[i]))for i in dif]
  return np.where(cambio,y,x)
 from casillas20 import comparar
 pr,acta=comparar(a,b,c,esc,Z/esc.get('control_ampliado','amplio02' if esc['piezas']=='piezas03' else 'entorno07'))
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
  assert path==ob['path'],(path,ob['path'])
  d=np.asarray(xyz)-ob['matrix'][9:]
  if np.max(abs(d))>=.00005:
   from formas20 import forma
   permitidos={'P10.005','P10.006','P06.N','N3G.12','N3G.13','N3G.17','N3G.18','N3G.19','N3G.20'}
   assert ob['ref']in permitidos and forma(path).pr.get('placement')in ('slopelandcontact','slopez','slope','landcontact'),(ob['ref'],d,path)
   assert np.max(abs(d[::2]))<.00005 and abs(d[1])<.17
   ampliado=ens.Mundo(Z/esc.get('control_ampliado','amplio02' if esc['piezas']=='piezas03' else 'entorno07')/'intervencion/nativo/output'/WRP)
   assert it in ampliado.atributos
   print('Cota de clase ajustada por Binarize',nom,round(d[1],5),flush=True)
  if 'prevpath'in ob:
   antiguo,=[q for q in antes if q[1]==ob['prevpath']and q[3]%0x400000==j]
   assert nom.lower()==ob['nombre'].lower() and np.max(abs(np.asarray(antiguo[2])-ob['antes'][9:]))<.00005
   assert not any(tt[3:5]==it[3:5]for tt in lista if tt!=antiguo)
   lista[lista.index(antiguo)]=it;pendiente.remove(antiguo)
  elif j in altas:
   if path in read(ORIG)['modelos'].values() and not path.startswith('dz/'):
    assert nom.lower()==ob['nombre'].lower(),(nom,path,ob['nombre'])
   else:assert path.startswith('dz/'),(path,nom)
   neu.append(it)
  else:
   antiguo,=[q for q in antes if q[:2]==it[:2]and q[3:5]==it[3:5]]
   assert np.max(abs(np.asarray(antiguo[2])-ob['antes'][9:]))<.00005
   lista[lista.index(antiguo)]=it;pendiente.remove(antiguo)
 reales={q['path']for q in esc['nuevos']if not q['path'].startswith(('dz/',WORLD+'/'))}
 assert not pendiente and reales<={q[1]for q in neu},(pendiente,reales-{q[1]for q in neu})
 print('Nuevas clases reales',len(neu),'ajustadas',len(antes),flush=True)
 assert len(set(q[3:5]for q in neu))==len(neu) and not set(q[3:5]for q in neu)&set(q[3:5]for q in lista)
 return lista+neu,[q[:-1]for q in antes]
def juntar(root,raiz):
 esc=read(root/'seleccion.json')
 assert esc==read(raiz/'obra.json')
 a,b,c=[ens.Mundo(p)for p in (MAPA,root/'intervencion/nativo/output'/WRP,root/'testigo/nativo/output'/WRP)]
 assert code(a.buf)==ANT['mundo']
 for w,n in [(b,'intervencion'),(c,'testigo')]:
  assert read(root/n/'sector.json')['entorno']==CONTEXTO
  r=read(root/n/'recibo.json')
  assert r['salida']==code(w.buf)and r['codigo']==0 and r['registro']==sha(root/n/'binarize.log')
 estacion=conservar_estacion(a,b,c,esc)
 primary,per,audit=confrontar(a,b,c,esc)
 if estacion:audit["simbolo_estacion"]=estacion
 cambios_modelo=sustituciones(esc)
 altas_catalogo=esc['nuevos']+cambios_modelo
 ns,cat=ens.nombres_finales(a,b,dict(esc,nuevos=altas_catalogo))
 cs,corr=clases(a,b,c,esc)
 assert ns[:len(a.n)]==a.n and set(ns[len(a.n):])==set(q['path']for q in altas_catalogo)-set(a.n)
 t=alturas(a,esc)
 assert np.array_equal(b.h,t)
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
 df,iconos,arboles=ens.objetos(a,b,c,esc,e,ns)
 sec=a.secciones.copy()
 if not np.array_equal(primary,a.s['tiles'][0]):sec['first']=ens.arbol(primary)
 sec['height']=b.secciones['height']
 va,vb,vc=[set(map(tuple,w.s['peaks']))for w in (a,b,c)]
 assert not (vb-vc)&va
 if vc-vb-va:
  # Con dos radios aparece en el testigo una cota que no existía en el mapa completo.
  # No hay nada que deshacer si el candidato también la omite y no ha variado ningún pico original.
  aislada=tuple(np.array([2328.,a.h[2047-6960//6,2328//6],6960.],dtype='<f4'))
  assert vc-vb=={aislada} and not vb-vc and aislada not in va
  for modo,v in [('testigo',vc),('intervencion',vb)]:
   ext=ens.Mundo(Z/esc['control_ampliado']/modo/'nativo/output'/WRP)
   assert set(map(tuple,ext.s['peaks']))==v
  from campo20 import cot
  xy=np.array(list(va)+[aislada])[:,::2]
  assert np.array_equal(cot(xy,a.h),cot(xy,b.h))
  assert ((va-(vc-vb))|(vb-vc))==va
  audit['referencia_solo_del_testigo']=[float(x)for x in aislada]
  print('Se mantienen las cotas originales',len(va),'sin variar su bloque',flush=True)
 elif vb!=vc:sec['peaks']=ens.cumbres(a,b,c,esc)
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
 if estacion:assert icono_estacion(w)[1].hex()==estacion["antes"]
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
 for q in cambios_modelo:
  s,=np.flatnonzero(w.obj['ids']==q['id']);o=w.obj[s]
  assert ns[o['model']]==q['path']and np.array_equal(o['matrix'],q['matrix'])
  assert sum(u[1]==q['path']and u[3]%0x400000==q['id']%0x400000 for u in w.atributos)==1
  assert not any(u[1]==q['prevpath'] and u[3]%0x400000==q['id']%0x400000 for u in w.atributos)
  q.update(indice=int(s),modelo=int(o['model']),tesela=int(ens.tile(o['matrix'])))
 save(root/'sustituciones.json',cambios_modelo)
 meta=dict(base=code(a.buf),wrp=code(w.buf),bytes=len(w.buf),offset=off,objetos=len(w.obj),altas=len(registro),vegetacion=ANT['terreno']['vegetacion']+sum(q['uso']=='ribera'for q in registro),xyz=len(e),movidos=sum(q['distancia']>.002 for q in datos.values()),nodos=int((t!=a.h).sum()),alturas=code(w.h.tobytes()),catalogo=len(ns),inventario=ens.inventario(ns),clases=len(cs),clases_nuevas=len(cs)-len(a.atributos),clases_reubicadas=corr,picos_delta=len(vb^vc),vias=len(roads['roads']),red=code(w.carretera),simbolos=dict(antes=code(a.mapa),despues=code(w.mapa),**audit),teselas=esc['toca'],exteriores=int(afuera.sum()),banderas=dict(local=np.where(primary.ravel()!=a.s['tiles'][0].ravel())[0].tolist(),persistente=np.where(per!=a.per)[0].tolist()),testigo=code(c.buf),zona=code(b.buf))
 assert all(meta[k]==ANT['terreno'][k] for k in ('red','vias'))
 print('WRP',meta['wrp'],meta['objetos'],meta['clases'],meta['nodos'],flush=True)
 return save(root/'wrp.json',meta)
if __name__=='__main__':juntar(*(Z/p for p in sys.argv[1:]))
