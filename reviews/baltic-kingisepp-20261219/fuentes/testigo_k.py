"""Reutilizar exclusivamente el control de esta misma intervención cuando dominio y base coinciden."""
from sector_k import *
def preparar(base,root,plan):
 esc=read(base/'seleccion.json')
 n=operacion(plan)
 for k in ('origen','toca','terreno'):assert esc[k]==n[k]
 p=base/'testigo'
 c=read(p/'sector.json');d=read(p/'recibo.json')
 assert c['entorno']==3 and c['original']==ANT['mundo']and c['config']==ANT['plantillas']
 assert c['toca']==n['toca']and not c['nuevos']and not c['cambios']
 assert not d['codigo']and d['entrada']==sha(p/WRP)and d['salida']==sha(p/'nativo/output'/WRP)and d['registro']==sha(p/'binarize.log')
 assert read(p/'entrada.json')['exe']==PINBIN==sha(BIN)
 for file in ('sector.json','entrada.json','binarize.log','recibo.json',WRP,'nativo/output/'+WRP):
  dest=root/'testigo'/file
  dest.parent.mkdir(parents=True,exist_ok=True)
  if not dest.exists():dest.hardlink_to(p/file)
  assert dest.samefile(p/file)
 save(root/'control_reutilizado.json',dict(entrada=d['entrada'],salida=d['salida'],testigo=base.name,origen=esc['origen'],toca=esc['toca']))
if __name__=='__main__':preparar(*(Z/p for p in sys.argv[1:4]))
