from relectura_y import *
from paquete_y import run
from visor_rel_y import preparar
from camaras_y import buscar
def calcular(box,series):
 root=D/box
 q=catalog(*series);assert len(q)==20,len(q)
 if not (root/'lectura.json').is_file():repasar(root,series)
 if not (root/'Baltic-Recorrido.json').is_file():run(box,series)
 if not (D/'camarasY.json').is_file():buscar(root,series[0],series[-1])
if __name__=='__main__':calcular('cauces',['bancosY','finos2','vanoY'])
