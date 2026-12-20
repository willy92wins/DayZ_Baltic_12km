from ribete import *
from entrega import medida
def cierre():
 assert sha(YROOT/'v3/proyecto'/mask)==read(YROOT/'v3/borde.json')['resultado']
 assert sha(YROOT/'project'/mask)==sha(YROOT/'v3/proyecto'/mask)
 cotejoX.run(YROOT)
 q=read(YROOT/'piezas.json');x=read(XROOT/'piezas.json')
 cambiadas=sorted({str(m[0]) for m in ajustes.values()})
 iguales=[]
 for i,r in q.items():
  if i not in cambiadas:
   assert r['mlod']==x[i]['mlod']and r['despues']==x[i]['despues']
   iguales.append(i)
  for n,m in r['marcas'].items():
   assert len(m['centros'])==m['grupos']
   if m['grupos']:assert m['margen_seco']>.04 and m['raiz_maxima']<-.034
   if not m['grupos']:assert n=='Fondo'
 for n in ('Codo','Playa','Entrante'):
  j=str(parches[n][0])
  assert q[j]['marcas'][n]==x[j]['marcas'][n]
 save(YROOT/'reuso.json',dict(entrada=read(XROOT/'Baltic-Margenes.json')['mapa'],mismos=iguales,ajustes=cambiadas))
 print('Piezas',len(q),'zonas',len(parches),'compilados idénticos a X',iguales,'GiB',round(medida()/2**30,3))
if __name__=='__main__':
 accion=sys.argv[1]
 if accion=='modelos':taller.construye(YROOT)
 elif accion=='bin':taller.native(YROOT)
 elif accion=='cotejo':cierre()
 else:raise ValueError(accion)
