"""Generar la visita privada sin arrancar el motor. Rechazar cualquier cruce de versiones."""
from cuatro import *
import banco20 as bk,ronda_k as rk,verifica20 as vk,lectura20 as lv
from paquete20 import MAN
def preparar(stage,entrega,sector,only=''):
 assert re.fullmatch('visita[3-9][0-9]',stage)
 s=Z/stage;raiz=Z/sector;src=Z/entrega;m=read(src/MAN)
 assert m['zip_releido'] and m['padre']==PARENT and m['actualiza']==PARENT and m['malla_sin_regenerar']
 os.environ['BALTIC_SECTOR']=sector
 import fotos20 as fotos
 assert raiz==fotos.DIR
 wr=read(raiz/'wrp.json')
 assert m['terreno']==wr and wr['base']==ANT['mundo']and m['mundo']==wr['wrp']==read(raiz/'recorridos.json')['mundo']
 assert len(m['archivos'])==11 and m['malla']==ANT['malla'] and wr['red']==ANT['terreno']['red']
 assert read(src/'registro_cuatro.json')==read(raiz/'registro.json')
 tag=code((m['mapa']+stage+only).encode())[:12]
 rk.tomas=fotos.tomas
 ent=rk.fill(s,raiz,tag,only.split(',')if only else None)
 save(s/'entrada.json',dict(tag=tag,map=m['mapa'],sector=str(src),native=str(raiz),mission=ent))
 print('Misión',tag,ent['foot'])
 bk.Z=Z;bk.ALB=MAN;bk.MAP=PARENT;bk.OLD=ANT
 bk.preparar(stage)
def comprobar(stage):
 vk.Z=lv.Z=Z;vk.ALB=lv.ALB=MAN;lv.E=EV;vk.ANT=ANT
 vk.validar(stage)
 return lv.visita(stage)
if __name__=='__main__':{'preparar':preparar,'comprobar':comprobar}[sys.argv[1]](*sys.argv[2:])
