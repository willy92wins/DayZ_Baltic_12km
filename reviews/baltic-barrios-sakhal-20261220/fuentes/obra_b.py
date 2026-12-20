"""Altas por referencia estable. Se conservan todos los ID anteriores y la cota del terreno."""
from verde_b import *
def reunir(verde):
 plan=read(T/verde/'huerto.json');garden=read(T/plan['jardines']/'jardines.json')
 casas=read(T/garden['lotes']/'viviendas.json')
 nuevas=[d for l in casas.values()for d in l if 'id'not in d]
 cambios=[d for l in casas.values()for d in l if 'id'in d]+plan['cambios']
 nuevas+=[d for l in garden['piezas'].values()for d in l]+plan['altas']
 return nuevas,cambios
def escribir(verde,caja):
 a=mundo()
 ns,cs=reunir(verde);uid=int(a.obj['ids'].max())+1;tiles=set()
 assert len({d['id']for d in cs})==len(cs)and len({d['ref']for d in ns})==len(ns)
 assert {d['id']for d in cs if 'prevpath'in d}=={KASA}
 for i,d in enumerate(ns):d['id']=uid+i
 for d in cs:
  o=a.obj[d['indice']]
  assert o['ids']==d['id'] and np.array_equal(o['matrix'],d['antes'])and a.n[o['model']]==d.get('prevpath',d['path'])
  d['tesela_antes']=int(ens.tile(o['matrix']));tiles.add(d['tesela_antes'])
 for d in ns+cs:
  d['tesela']=int(ens.tile(np.array(d['matrix'],dtype='f4')));tiles.add(d['tesela'])
  assert d['path'].startswith('dz/') and np.isfinite(d['matrix']).all()
 assert MODS(ns+cs)
 original=list({d['path'] for d in ns+cs}-set(a.n))
 esc=dict(mapa=MP,origen=WP,terreno=A['alturas'],plantillas=M['plantillas'],config=M['config'],lote=sha(T16/'piezas01/piezas.json'),nodos=[],toca=sorted(tiles),cambios=cs,nuevos=ns,verde=verde,humedad=PROT,incorporados=sorted(original),tipos=sha(T/'datos/tipos.json'))
 save(T/caja/'obra.json',esc)
 print('ID inicial',uid,'altas',len(ns),'cambios',len(cs),'nuevos modelos',len(original),'teselas',len(tiles))
 for radio in [0,1,2,3,4]:
  mascara=ens.expandir(esc['toca'],radio)[ens.orden];obj=a.obj[np.repeat(mascara,np.diff(a.limobj))]
  print(radio,int(mascara.sum()),len(obj),len(np.unique(obj['model'])))
 return esc
def MODS(items):
 for n,pin in sorted(set((v['path'],v['sha'])for v in items)):
  assert sha(DZ/n)==pin,n
 return True
if __name__=='__main__':escribir(*sys.argv[1:])
