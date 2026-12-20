"""Publicación de una revisión privada. No escribe en P: ni en carpetas de otros lotes."""
from lectura_final import *
sector=FINAL
art=ARTE
destino=archivo_destino()
def preparar():
 base=read(sector/'Baltic-Moskovski.json')
 edit=read(sector/'edicion.json')
 prueba=read(E/CIERRE/'prueba.json')
 assert base['mapa']==edit['mapa']==prueba['mapa']=='d95adf916ee85553a1fb2589e45d294b5b02c8cbc3ae3e0bbcb097897694b7d1'
 assert base['mundo']==prueba['mundo']==edit['mundo']
 assert prueba['cierre']['run_retired'] and prueba['liberado'] and not prueba['propio_activo']
 assert destino==Path('E:/DayZ-Baltic-Archive/entregas/2026-12-18/d95adf91')
 assert destino.resolve()==destino and sector==Path('E:/codex-tmp/baltic-moskovski-1812/taller/exterior/versionPlaza01') and sector.resolve()==sector
 destino.mkdir(exist_ok=True)
 sources={}
 # Estos tres ZIP son productos cerrados. La promoción en el mismo volumen
 # conserva los archivos sin duplicar 3,5 GB de trabajo ni sustituir versiones.
 for nombre,h in [(base['fichero'],base['mapa']),(edit['modulo'],edit['sha_modulo']),(edit['fichero'],edit['sha'])]:
  src=sector/nombre;dst=destino/nombre
  assert src.resolve()==src and src.parent==sector and dst.resolve()==dst and dst.parent==destino
  if not dst.exists():
   assert src.is_file()and sha(src)==h
   src.rename(dst)
  assert dst.is_file()and sha(dst)==h
  sources[nombre]=dict(sha256=h,bytes=dst.stat().st_size)
  print(nombre,h[:16],flush=True)
 for a,name,h in [(patio/'Anden.blend','Anden.blend',read(patio/'inspection.json')['saved_file_sha256']),(art/'Moskovski.blend','Moskovski.blend',read(art/'inspection.json')['saved_file_sha256']),(sector/'Baltic-Hitos.json','Baltic-Hitos.json',edit['hitos']),(R/'EDICION.md','EDICION.md',sha(R/'EDICION.md'))]:
  dst=destino/name
  assert code(a.read_bytes())==h and dst.parent==destino and dst.resolve()==dst
  put(dst,a.read_bytes())
  assert sha(dst)==h
  sources[name]=dict(sha256=h,bytes=dst.stat().st_size)
  print(name,h[:16],flush=True)
 save(E/'entrega.json',sources)
 put(E/'edicion.json',(sector/'edicion.json').read_bytes())
if __name__=='__main__':preparar()
