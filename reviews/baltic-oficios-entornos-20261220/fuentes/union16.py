from sector16 import *
import mundo20 as mu
from collections import Counter
import time
def cargar(root):
 esc=read(root/'seleccion.json')
 assert esc['mapa']==MP and esc['origen']==WP
 a=mundo()
 def releer(sub):
  p=root/sub;meta=read(p/'sector.json');r=read(p/'recibo.json')
  assert meta['toca']==esc['toca'] and meta['original']==WP and meta['config']==M['plantillas']and meta['terreno']==A['alturas']
  assert sha(p/WRP)==r['entrada'] and read(p/'entrada.json')['exe']==sec.PINBIN and r['registro']==sha(p/'binarize.log') and not r['codigo']
  b=ens.Mundo(p/'nativo/output'/WRP)
  assert r['salida']==code(b.buf)and np.array_equal(a.h,b.h)
  return b
 return a,releer('intervencion'),releer('testigo'),esc
def iconos(a,b,c,esc):
 altos={r['id']for r in esc['nuevos']};viejos={r['id']for r in esc['cambios']}
 assert altos==set(range(int(a.obj['ids'].max())+1,int(a.obj['ids'].max())+1+len(altos)))
 assert viejos=={19402925} and set(b.obj['ids'])==set(c.obj['ids'])|altos
 assert a.imagen()==c.imagen()==b.imagen()and a.s['subdivision']==c.s['subdivision']==b.s['subdivision']
 assert np.array_equal(b.s['tiles'][1],c.s['tiles'][1])
 for w in [b,c]:
  assert np.array_equal(q.vv.Reader(w.secciones['materials'],time.monotonic()+15).tree(2,256,256),q.vv.Reader(a.secciones['materials'],time.monotonic()+15).tree(2,256,256))
 radio=ens.expandir(esc['toca'],4)
 conservados={}
 # Preservar el símbolo de la estación si ambas pasadas repiten la misma diferencia de color.
 j=59162
 if radio[ens.orden[j]]:
  ma,s0=mu.icono_estacion(a);mb,s1=mu.icono_estacion(b);mc,s2=mu.icono_estacion(c)
  assert np.array_equal(ma,mb)and np.array_equal(ma,mc) and s1==s2
  if s0!=s1:
   assert s0[:-4]==s1[:-4] and s0[-4:]==bytes([94,116,130,245]) and s1[-4:]==bytes([96,118,127,245])
   for w in [b,c]:
    arr=bytes(w.mapa);assert arr.count(s1)==1 and s0 not in arr
    w.mapa=memoryview(arr.replace(s1,s0))
   conservados[19402512]=dict(anterior=s0.hex(),local=s1.hex())
 salen=[];entran=[];ordenados=0
 for j in np.flatnonzero(radio[ens.orden]):
  base,testigo,actual=[mu.simbolos(z.trozo(j),z.grupo(j))for z in [a,c,b]]
  assert base==testigo,(j,(base-testigo).most_common(1),(testigo-base).most_common(1))
  assert set(a.grupo(j)['ids'])==set(c.grupo(j)['ids'])
  if base==actual and a.trozo(j)!=b.trozo(j):ordenados+=1
  if ens.orden[j]not in esc['toca']:assert base==actual
  salen.extend(struct.unpack_from('<II',o)for o in (base-actual).elements())
  entran.extend(struct.unpack_from('<II',o)for o in (actual-base).elements())
 assert {uid for tipo,uid in salen}<=viejos
 assert Counter(salen)==Counter(v for v in entran if v[1]not in altos)
 adiciones=[(tipo,uid)for tipo,uid in entran if uid in altos]
 assert len(adiciones)==len(altos)and {uid for t,uid in adiciones}==altos
 return dict(nuevos=adiciones,conservados=conservados,entorno=int(radio.sum()),reubicados=len(salen),permutaciones_en_testigo=ordenados)
def banderas(a,b,c,esc):
 def actualizar(x,y,z):
  cambio=y!=z
  p=np.flatnonzero(cambio&(x!=z))
  assert not np.any(cambio.ravel()&~ens.expandir(esc['toca'],1))and not len(p),[(int(i),int(x.flat[i]),int(z.flat[i]),int(y.flat[i]))for i in p]
  return np.where(cambio,y,x)
 pr=actualizar(*(t.s['tiles'][0]for t in [a,b,c]))
 per=actualizar(a.per,b.per,c.per)
 return pr,per
def clases(a,b,c,esc):
 assert set(c.atributos)<=set(a.atributos)
 altas=set(b.atributos)-set(c.atributos);bajas=set(c.atributos)-set(b.atributos)
 print('Clases en juego',len(altas),len(bajas),flush=True)
 assert len(altas)==len(bajas)==1,(list(altas)[:2],list(bajas)[:2])
 antes,=bajas;ahora,=altas;ob,=esc['cambios']
 assert ahora[:2]==antes[:2] and ahora[3:5]==antes[3:5] and ahora[1]==ob['path'] and ahora[3]%0x400000==ob['id']%0x400000
 assert np.max(abs(np.array(antes[2])-ob['antes'][9:]))<.00005 and np.max(abs(np.array(ahora[2])-ob['matrix'][9:]))<.00005
 lista=a.atributos.copy();lista[lista.index(antes)]=ahora
 return lista,[antes[:-1]]
