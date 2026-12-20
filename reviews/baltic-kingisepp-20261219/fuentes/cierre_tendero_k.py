"""Reajustar el extremo ciego de la cerca. El resto de matrices y todos los modelos son los mismos."""
from verde_k import *
def traslado(prev,obra):
 old=read(prev/'obra.json')
 assert firma(prev/'caras.npz')==old['geometria']
 target=next(q for q in de_serie()if q[0]=='Cierres de madera 8')
 obj=situar(target)
 assert ens.tile(obj['m'])==36685 and obj['mascara']==0 and obj['acera']>.39 and obj['pista']>2.26 and obj['tren']>1.59 and obj['sendero']>2.04
 n,=[o for o in old['nuevos']if o['id']==19402625]
 q,=[o for o in old['plan']if o['ref']==n['ref']]
 assert q['rotulo']==target[0] and q['modelo']==obj['modelo'] and n['ref']=='P069'and n['uso']=='cerca'and n['path']==obj['path']and n['sha']==obj['sha']
 assert ens.tile(n['matrix'])==36941 and np.max(np.abs(obj['m'][:9].reshape(3,3)@obj['m'][:9].reshape(3,3).T-np.eye(3)))<.000002
 assert not any(u.startswith(n['ref'])for u in old['zonas'])
 print('cerca',q['centro'],obj['p'],flush=True)
 a=obj['vis']
 for o in old['plan']:
  if q is o:continue
  dist=a.distance(sh.from_wkb(o['vis']))
  assert dist>(.014 if o['rotulo'].startswith('Cierres')else .30)
  if o['ref']=='P070':assert dist<.075,dist
  if o['ref']=='P007':assert 1<dist<3,dist
  for e in o['portal']:assert a.distance(sh.Point(e[0]))>1.6
  if dist<3:print('a',o['ref'],dist)
 n['matrix']=obj['m']
 q.update(centro=obj['p'],portal=entradas(obj),base=obj['altura'],cambio=obj['dh'],puertas=estructura_o(obj).wkb_hex,vis=a.wkb_hex)
 save(obra/'obra.json',old)
 for u in ['caras.npz','recorridos.json','cfg/config.cpp','cfg/config.bin','cfg/clases.json','cfg/lectura.cpp']:
  p=obra/u;p.parent.mkdir(parents=True,exist_ok=True)
  if not p.exists():p.hardlink_to(prev/u)
  assert p.samefile(prev/u)
 assert np.min([a.distance(sh.from_wkb(v))for k,v in old['zonas'].items()if not k.startswith('P')])>5.
 colocacion(obra)
 ant={q['id']:q for q in read(prev/'verde.json')['cambios']}
 sig={q['id']:q for q in read(obra/'verde.json')['cambios']}
 print('Diferencia verde, devueltos',sorted(ant.keys()-sig.keys()),'añadidos',sorted(sig.keys()-ant.keys()),'modificados',sum(ant[k]!=sig[k]for k in set(ant)&set(sig)))
if __name__=='__main__':traslado(*(Z/n for n in sys.argv[1:3]))
