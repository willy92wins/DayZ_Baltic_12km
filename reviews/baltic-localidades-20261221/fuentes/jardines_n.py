"""Apartar las fachadas de las copas del humedal sin cambiar los árboles de la ribera."""
from parques_n import *
REVISAR=('SL','PL','PE')
def copiar(base,caja):
 for k in BLOQUE:
  if k not in REVISAR:outdata(T/caja/(k+'.json'),(T/base/(k+'.json')).read_bytes())
if __name__=='__main__':
 pu,pa,al,bl=sys.argv[1:]
 copiar(pu,al);copiar(pa,bl)
 paralelo(lote,[(k,al,'cerrar')for k in REVISAR])
 paralelo(preparar_uno,[(k,al,bl)for k in REVISAR])
 save(T/bl/'plano.json',dict(parcela=al,por_zona={k:len(read(T/bl/(k+'.json')))for k in BLOQUE}))
 trabajar(bl,'estudio',REVISAR)
