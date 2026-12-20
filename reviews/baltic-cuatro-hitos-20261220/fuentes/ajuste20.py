"""Apartar los dos objetos de las salidas sin alterar el suelo ni el resto de emplazamientos."""
from barrio20 import *
def ajustar(antes,despues):
 p=read(Z/antes/'obra.json')
 assert p['terreno']==code(alturas()[0].tobytes())and p['piezas']==LOTE and p['lote']==sha(Z/LOTE/'piezas.json')
 tr=componer();desde=p['nuevos']
 assert len(desde)==len(tr.objs)
 cambio=set()
 for q,r in zip(desde,tr.objs):
  assert q['ref']==r['ref']and q['id']==r['id'] and q['sha']==r['sha'] and q['uso']==r['uso']
  if np.array_equal(q['matrix'],r['matrix']):continue
  assert q['zona']==r['zona']=='E' and q['ref']in ('N3G.19','E252')
  assert np.array_equal(np.floor(np.array(q['matrix'][9::2])/48),np.floor(r['matrix'][9::2]/48))
  cambio.add(q['ref'])
 assert cambio=={'N3G.19','E252'} and p['inspeccion']['E']==0
 p['nuevos']=tr.objs;p['control_ampliado']='amplio06'
 save(Z/despues/'obra.json',p)
 print('Solo dos cambios',sorted(cambio),len(p['toca']),flush=True)
if __name__=='__main__':ajustar('verde06','verde07')
