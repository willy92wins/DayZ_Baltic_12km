from base_z import *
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
def comparar(a,b,c,esc):
 altos={r['id']for r in esc['nuevos']};viejos={r['id']for r in esc['cambios']}
 print('Imágenes y subdivisión',a.imagen()==c.imagen()==b.imagen(),a.s['subdivision']==c.s['subdivision']==b.s['subdivision'])
 for t,x,y,z in [('principal',a.s['tiles'][0],b.s['tiles'][0],c.s['tiles'][0]),('auxiliar',a.s['tiles'][1],b.s['tiles'][1],c.s['tiles'][1]),('persistente',a.per,b.per,c.per)]:
  assert x.shape==z.shape==y.shape
  mask=y!=z
  p=np.flatnonzero(mask&(x!=z))
  print(t,mask.sum(),len(p),'lejos',int(np.count_nonzero(mask.ravel()&~ens.expandir(esc['toca'],1))),Counter((int(x.flat[i]),int(z.flat[i]),int(y.flat[i]))for i in p).most_common(10))
  if len(p):print('ej',p[:10])
 print('Clases fuera',len(set(c.atributos)-set(a.atributos)),len(set(c.atributos)-set(b.atributos)),len(set(b.atributos)-set(c.atributos)))
 print('Altas',Counter(o[0]for o in set(b.atributos)-set(c.atributos)))
 print('Fuera',[(v[0],v[1])for v in list(set(c.atributos)-set(a.atributos))[:3]])
 radio=ens.expandir(esc['toca'],esc['radio']);salen=[];entran=[];fallos=[];otras=[]
 for j in np.flatnonzero(radio[ens.orden]):
  base,testigo,actual=[mu.simbolos(z.trozo(j),z.grupo(j))for z in [a,c,b]]
  if base!=testigo:fallos.append((int(j),[(a.hex(),i)for a,i in (base-testigo).most_common(1)],[(a.hex(),i)for a,i in (testigo-base).most_common(1)]))
  if testigo!=actual and int(ens.orden[j])not in esc['toca']:otras.append(int(j))
  salen.extend(struct.unpack_from('<II',o)for o in (testigo-actual).elements())
  entran.extend(struct.unpack_from('<II',o)for o in (actual-testigo).elements())
 print('Desvíos del testigo',len(fallos),fallos[:2],'otras',otras[:9])
 print('Salen',len(salen),'entran',len(entran),'fuera',list({u for t,u in salen}-viejos)[:6])
 sin=altos-{u for t,u in entran}
 print('Sin icono',len(sin),Counter(Path(d['path']).stem for d in esc['nuevos']if d['id']in sin))
 print('Picos',len(set(map(tuple,b.s['peaks']))^set(map(tuple,c.s['peaks']))))
if __name__=='__main__':comparar(*cargar(T/sys.argv[1]))
