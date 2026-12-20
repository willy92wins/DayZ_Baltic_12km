"""Solo fotos en el portátil. La transferencia, la cola y la sesión están separadas."""
import plaza as pk
import camaras_r as cr,ronda_k as rk,banco_r as bk,verifica_k as vk,lectura_visita_k as lv
from plaza import *
import re
def preparar(stage,sec,prueba,only=''):
 assert re.fullmatch('visita(2[3-9]|30)',stage)
 s=pk.T/stage;sector=pk.T/sec;actual=pk.T/prueba
 m=read(sector/pk.MAN)
 assert m['zip_releido'] and m['padre']==pk.ID0 and m['actualiza']==pk.ID0 and m['malla_sin_regenerar']
 assert m['terreno']['base']==read(actual/'obra.json')['mundo']==pk.A['mundo']
 assert m['mundo']==m['terreno']['wrp'] and m['terreno']['ajuste_plaza']['bytes_modificados']==1
 assert m['terreno']['red']==pk.A['terreno']['red']and m['terreno']['alturas']==pk.A['terreno']['alturas']
 assert {x['id']:x['sha']for x in read(sector/'registro_kingisepp.json')}=={x['id']:x['sha']for x in read(actual/'obra.json')['nuevos']}
 tag=code((m['mapa']+stage+only).encode())[:12]
 rk.tomas=cr.tomas
 ent=rk.fill(s,actual,tag,only.split(',')if only else None)
 save(s/'entrada.json',dict(tag=tag,map=m['mapa'],sector=str(sector),native=str(actual),mission=ent))
 print('Misión',tag,ent['foot'])
 bk.Z=pk.T;bk.ALB=pk.MAN;bk.MAP=pk.ID0;bk.OLD=pk.A
 bk.preparar(stage)
def comprobar(stage):
 vk.Z=lv.Z=pk.T;vk.ALB=lv.ALB=pk.MAN;lv.E=pk.EV
 vk.validar(stage)
 return lv.visita(stage)
if __name__=='__main__':{'preparar':preparar,'comprobar':comprobar}[sys.argv[1]](*sys.argv[2:])
