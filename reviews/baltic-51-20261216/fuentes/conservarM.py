from conservar51 import *
def stage(root):
 doc=read(root/'Baltic-Riberas51.json')
 k=read(D/'K2/Baltic-Riberas51.json')
 assert k['mapa']==doc['prefinal']and doc['mapa']==sha(root/'Baltic-Riberas51.zip')
 assert doc['mundo']==k['mundo']and k['malla']==doc['malla'] and k['mezcla']==doc['mezcla']
 modified=set()
 for key,v in doc['modelos_leidos'].items():
  base=k['modelos_leidos'][key]
  if base==v:continue
  assert base['despues']==v['prefinal'] and v['via']=='O-H' and v['original']==base['original']
  modified.add(int(key))
 assert modified==set(range(19400654,19400658))
 ed=root/'Riberas51-M.zip';cat=read(ed.with_suffix('.json'))
 assert sha(ed)==cat['sha256'] and cat['mapa']==doc['mapa'] and len(cat['modelos'])==711
 for a in (ed,ed.with_suffix('.json')):copy(a,R/'edicion'/a.name)
 e=R/'evidencia/M'
 for n in ('native.log','mezcla.json','mundo.json','comparado.json','rios.json','surcos.json','fuentes.json','compilados.json','rodadura-L.json','colision-L.json','Baltic-Riberas51.json'):
  copy(root/n,e/n)
 for n in ('afinar51','afinarB51','afinarC51','suavizarO','doble51','dobleM','juntas51','freno51','paqueteM','edicionM','visitaM','rodajeM','conservarM','leer_rodaje51'):
  copy(D/(n+'.py'),R/'fuentes'/(n+'.py'))
 for p in (D/'K2/conduccion-K.json',D/'escenarios-O-H.json',D/'escenariosB-O-H.json',D/'escenariosC-O-H.json'):
  copy(p,R/'evidencia/K'/p.name)
 print('Conservado',doc['mapa'],cat['sha256'],sorted(modified))
if __name__=='__main__':stage(D/'M')
