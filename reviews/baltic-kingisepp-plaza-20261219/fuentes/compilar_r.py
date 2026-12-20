"""Generar solo la plaza y el patio con las ocho tiras de paso conservadas."""
import plaza as pk
from cuadra_r import *
from piezas_k import exportar,anteriores
def armar_piezas(root):
 p=root/'project'
 prev=anteriores(p,True)
 f=pk.BD/pk.PBO
 ta=pk.table(f)[1]
 with f.open('rb') as src:
  for q in prev:
   assert (p/pk.WORLD/q).read_bytes()==pk.get(src,ta[q])
  for a in (pk.PLAZA/'project'/PREFIJO).iterdir():
   if a.suffix in ('.paa','.rvmat'):assert a.read_bytes()==pk.get(src,ta['kingisepp/'+a.name])
 assert pareja_r('brotes')[0].replace(chr(92),'/').split(pk.WORLD+'/')[1] in prev
 exportar(root,pk.T/'barniz1',tuple(ADIC),OPCIONES,pk.PLAZA)
 data=pk.read(root/'pieza.json')
 assert set(data['ficheros'])=={PIEZAS[k]for k in ADIC}
 for t in data['ficheros'].values():assert t['offset']==[0.,0.,0.]
if __name__=='__main__':armar_piezas(pk.T/sys.argv[1])
