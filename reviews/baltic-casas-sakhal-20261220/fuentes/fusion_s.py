"""Dos clases, dos índices de modelo, dos colores nativos. Sin reordenar ningún objeto."""
from casas_s import *
import mundo20 as mu
from collections import Counter
import time
def cargar(root):
 esc=read(root/'seleccion.json')
 assert esc['mapa']==MP and esc['origen']==WP
 a=mundo()
 def releer(sub):
  p=root/sub;meta=read(p/'sector.json');r=read(p/'recibo.json')
  assert meta['toca']==esc['toca'] and meta['original']==WP and meta['config']==(M['plantillas']if sub=='testigo'else esc['plantillas'])and meta['terreno']==A['alturas']
  assert sha(p/WRP)==r['entrada'] and read(p/'entrada.json')['exe']==sec.PINBIN and r['registro']==sha(p/'binarize.log') and not r['codigo']
  b=ens.Mundo(p/'nativo/output'/WRP)
  assert r['salida']==code(b.buf)and np.array_equal(a.h,b.h)
  return b
 return a,releer('intervencion'),releer('testigo'),esc

def confrontar(a,b,c,esc):
 assert np.array_equal(a.h,b.h)and np.array_equal(c.h,b.h)
 assert a.imagen()==c.imagen()==b.imagen() and a.s['subdivision']==c.s['subdivision']==b.s['subdivision']
 assert set(map(tuple,b.s['peaks']))==set(map(tuple,c.s['peaks']))
 assert np.array_equal(b.per,c.per)and all(np.array_equal(b.s['tiles'][i],c.s['tiles'][i])for i in [0,1])
 for w in [b,c]:
  assert np.array_equal(vv.Reader(w.secciones['materials'],time.monotonic()+15).tree(2,256,256),vv.Reader(a.secciones['materials'],time.monotonic()+15).tree(2,256,256))
 assert set(c.atributos)<=set(a.atributos)
 altas=set(b.atributos)-set(c.atributos);bajas=set(c.atributos)-set(b.atributos)
 assert len(altas)==len(bajas)==len(OBJ)
 cs=a.atributos.copy()
 actual={r['id']:r for r in esc['cambios']}
 assert set(actual)==set(OBJ)and len(esc['cambios'])==2 and not esc['nuevos']
 for uid,x in actual.items():
  antes,=[t for t in bajas if t[3]%0x400000==uid%0x400000]
  ahora,=[t for t in altas if t[3]%0x400000==uid%0x400000]
  assert antes[2:5]==ahora[2:5] and antes[1]==x['prevpath'] and ahora[1]==x['path']
  assert antes[0].lower()==x['base'].lower() and ahora[0].lower()==OBJ[uid][1].lower()==x['clase'].lower()
  assert np.array_equal(ahora[2],x['matrix'][9:]) and np.array_equal(x['antes'],x['matrix'])
  cs[cs.index(antes)]=ahora
 radio=ens.expandir(esc['toca'],4)
 color={};total=0
 for j in np.flatnonzero(radio[ens.orden]):
  base,testigo,modelo=[mu.simbolos(z.trozo(j),z.grupo(j))for z in [a,c,b]]
  assert base==testigo
  filas=[]
  for z in [a,c,b]:
   g=z.grupo(j)
   filas.append({int(x['ids']):x for x in g})
   assert len(filas[-1])==len(g)
  aa,cc,bb=filas
  assert aa.keys()==bb.keys()==cc.keys()
  for uid,u in aa.items():
   total+=1
   assert c.n[cc[uid]['model']]==a.n[u['model']]
   assert b.n[bb[uid]['model']]==(actual[uid]['path'] if uid in actual else a.n[u['model']])
   for v in [cc[uid],bb[uid]]:
    assert np.max(abs(v['matrix']-u['matrix']))<.00005 and np.array_equal(v['matrix'][9::2],u['matrix'][9::2])
    assert v['reserved']==u['reserved']==0 and v['shape']==u['shape']==2
  if base==modelo:continue
  assert ens.orden[j] in esc['toca']
  old,=(base-modelo).elements();new,=(modelo-base).elements()
  tipo,uid=struct.unpack_from('<II',old)
  assert tipo==4 and uid in actual and uid not in color and len(old)==len(new)==44 and old[:-4]==new[:-4]
  color[uid]=[old,new]
 assert set(color)==set(OBJ)and total==len(b.obj)==len(c.obj)
 return cs,color,total
def fusion(root):
 a,b,c,esc=cargar(root)
 cs,colores,total=confrontar(a,b,c,esc)
 ns,cat=ens.nombres_finales(a,b,dict(esc,nuevos=esc['cambios']))
 assert ns[:len(a.n)]==a.n and len(ns)==len(a.n)+2
 df=a.obj.copy();mapa=bytes(a.mapa)
 for x in esc['cambios']:
  uid=x['id'];o=df[x['indice']];old,new=colores[uid]
  assert uid==o['ids']and ns[o['model']]==x['prevpath']and np.array_equal(o['matrix'],x['matrix'])
  assert sha(DZ/x['path'])==x['sha']and mapa.count(old)==1 and new not in mapa
  o['model']=ns.index(x['path']);x.update(modelo=int(o['model']),color=[old[-4:].hex(),new[-4:].hex()])
  mapa=mapa.replace(old,new)
 # Reutilizar literalmente los índices espaciales y la red de carreteras.
 def grupos(cs):return ens.u32(len(cs))+b''.join(x[-1] for x in cs)
 pref=b''.join(a.secciones.values());pre=pref+a.tabla+grupos(a.atributos)
 assert a.buf[:len(pre)]==pre
 data=bytearray(pref+cat+grupos(cs)+a.buf[len(pre):a.s['offset']])
 off=len(data);data.extend(memoryview(df).cast('B'));data+=mapa
 print('WRP',len(data),'catálogo',len(ns),'clases',len(cs),'inicio',off,flush=True)
 f=ss.grabar(root/'final'/WRP,data)
 w=ens.Mundo(f)
 assert code(w.buf)==code(data);del data
 assert w.s['offset']==off and np.array_equal(w.obj,df)and w.n==ns and w.atributos==cs
 assert w.s['max_id']==int(df['ids'].max())and w.carretera==a.carretera
 assert w.secciones==a.secciones and np.array_equal(w.h,a.h) and np.array_equal(w.per,a.per)
 assert np.array_equal(w.limobj,a.limobj)and np.array_equal(w.limmap,a.limmap)
 assert np.array_equal(w.obj['matrix'],a.obj['matrix'])and np.array_equal(w.obj['ids'],a.obj['ids'])
 assert set(w.obj['ids'][w.obj['model']!=a.obj['model']])==set(OBJ)
 assert bytes(w.mapa)==mapa
 for j in np.flatnonzero(ens.expandir(esc['toca'],0)[ens.orden]):
  assert mu.simbolos(w.trozo(j),w.grupo(j))==mu.simbolos(b.trozo(j),b.grupo(j))
 assert mu.icono_estacion(w)[1]==mu.icono_estacion(a)[1]
 roads=vv.roadnet.parse(w.buf[w.ini:off],(256,256,2048,2048,48.),time.monotonic()+120.)
 vv.roadnet.verify_serialized(roads,w.buf[w.ini:off])
 assert w.ini+roads['road_start']==w.pr
 meta=dict(base=code(a.buf),wrp=code(w.buf),bytes=len(w.buf),offset=off,objetos=len(w.obj),altas=0,vegetacion=A['vegetacion'],xyz=0,movidos=0,nodos=0,alturas=code(w.h.tobytes()),catalogo=len(ns),inventario=ens.inventario(ns),clases=len(cs),clases_nuevas=0,clases_sustituidas=len(colores),picos_delta=0,vias=len(roads['roads']),red=code(w.carretera),simbolos=dict(antes=code(a.mapa),despues=code(w.mapa),color=sorted(colores)),teselas=esc['toca'],exteriores=65536-len(esc['toca']),banderas_iguales=True,testigo=code(c.buf),zona=code(b.buf),contrastados=total)
 assert all(meta[k]==A[k]for k in ('red','vias','objetos','clases','alturas'))
 save(root/'registro.json',esc['cambios'])
 print('WRP',meta['wrp'],meta['objetos'],meta['clases'],meta['nodos'],flush=True)
 return save(root/'wrp.json',meta)
if __name__=='__main__':fusion(T/sys.argv[1])
