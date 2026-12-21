"""Consolidación incremental. Solo se reutiliza el barrio si las matrices y objetos son idénticos."""
from parques_n import *
def consolidar(anterior,nuevo,dest,revision,verdes=None):
 for b in ('manzanas','patios'):
  for k in BLOQUE:
   src=T/(b+(nuevo if k in revision else anterior))/(k+'.json')
   outdata(T/(b+dest)/(k+'.json'),src.read_bytes())
 save(T/('patios'+dest)/'plano.json',dict(parcela='manzanas'+dest,por_zona={k:len(read(T/('patios'+dest)/(k+'.json')))for k in BLOQUE}))
 if verdes:
  vf,vs=verdes
  por_hacer=[]
  for k in BLOQUE:
   src=T/vf/(k+'.json')
   cas=read(T/('manzanas'+dest)/(k+'.json'));det=read(T/('patios'+dest)/(k+'.json'))
   if k in revision or not src.is_file():por_hacer.append(k);continue
   assert [v for v in read(src)['altas']if 'raiz'not in v]==cas+det,k
   outdata(T/vs/(k+'.json'),src.read_bytes())
  if por_hacer:trabajar('patios'+dest,vs,por_hacer)
  if not any(not (T/vs/(k+'.json')).exists() for k in BLOQUE):save(T/vs/'plano.json',dict(origen='patios'+dest))
  else:print('pendiente', [k for k in BLOQUE if not (T/vs/(k+'.json')).exists()])
if __name__=='__main__':consolidar(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[6:],sys.argv[4:6])
