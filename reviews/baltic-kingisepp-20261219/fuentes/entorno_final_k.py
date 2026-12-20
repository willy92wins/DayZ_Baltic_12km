"""Reutilizar exclusivamente el control de esta misma intervención cuando dominio y base coinciden."""
from sector_k import *
import sector_k as sk
def preparar(base,root,plan,radio):
 esc=read(base/'seleccion.json')
 n=operacion(plan)
 for k in ('origen','toca','terreno'):assert esc[k]==n[k]
 p=base/'testigo'
 c=read(p/'sector.json');d=read(p/'recibo.json')
 assert c['entorno']==radio and c['original']==ANT['mundo']and c['config']==ANT['plantillas']
 assert c['toca']==n['toca']and not c['nuevos']and not c['cambios']
 assert not d['codigo']and d['entrada']==sha(p/WRP)and d['salida']==sha(p/'nativo/output'/WRP)and d['registro']==sha(p/'binarize.log')
 assert read(p/'entrada.json')['exe']==PINBIN==sha(BIN)
 for file in ('sector.json','entrada.json','binarize.log','recibo.json',WRP,'nativo/output/'+WRP):
  dest=root/'testigo'/file
  dest.parent.mkdir(parents=True,exist_ok=True)
  if not dest.exists():dest.hardlink_to(p/file)
  assert dest.samefile(p/file)
 save(root/'control_reutilizado.json',dict(entrada=d['entrada'],salida=d['salida'],testigo=base.name,origen=esc['origen'],toca=esc['toca']))
def ejecutar(referencia,salida,escena,radio):
 radio=int(radio);assert radio in (3,9)
 root=Z/salida;plan=Z/escena
 preparar(Z/referencia,root,plan,radio)
 sk.CONTEXTO=radio
 sk.ejecutar(salida,escena,'intervencion')
 ant,nue=(read(root/n/'sector.json')for n in ('testigo','intervencion'))
 assert ant['entorno']==nue['entorno']==radio
 assert all(nue['modelos'][k]==h for k,h in ant['modelos'].items())
 assert (ant['original'],ant['terreno'],ant['toca'])==(nue['original'],nue['terreno'],nue['toca'])
 print('Control vigente de radio',radio,len(ant['modelos']),'modelos comunes verificados',flush=True)
if __name__=='__main__':ejecutar(*sys.argv[1:])
