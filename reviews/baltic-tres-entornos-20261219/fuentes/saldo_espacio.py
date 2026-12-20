"""Consolida recibos por ruta, evita doble recuento y mide el espacio libre. No cambia el mapa."""
from pathlib import Path
import collections,json,hashlib,shutil,datetime,os
e=Path(__file__).resolve().parents[1]/'evidencia'
def abrir(n):return json.loads((e/(n+'.json')).read_text('utf-8-sig'))
def digest(f):
 with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def recuento():
 c=abrir('retirada_C');t=abrir('retirada_visor_C');v=abrir('retirada_viales_C');r=abrir('retirada_archivo_E')
 assert c['terminado']and c['retirados']==len(c['ficheros'])==203
 assert sum(i['bytes']for i in c['ficheros']if not i['esSegundoEnlace'])==c['bytesSinDoblarEnlaces']
 assert c['version']==abrir('compilacion')['mapa']
 assert t['carpeta_retirada'] and not Path(t['origen']).exists()
 assert v['n']==13 and sum(k['bytes']for k in v['ficheros'])==v['total']
 assert set(r['preservados'])=={'2026-12-19\\f55bd7bc','2026-12-19\\a24ca10d'}
 acts={'C':{},'E':{}}
 lista={'C':set(),'E':set()}
 def registro(key,unidad,fuente,n,bruto,doble,rutas):
  assert len(rutas)==n and len(set(rutas))==n and set(rutas).isdisjoint(lista[unidad])
  lista[unidad].update(rutas)
  assert key not in acts[unidad]and bruto>doble>=0
  acts[unidad][key]=dict(recibo=fuente+'.json',sha256=digest(e/(fuente+'.json')),ficheros=n,bytes=bruto,sin_duplicar=bruto-doble)
 registro('mapa_edificios','C','retirada_C',c['retirados'],c['bytesRetirados'],c['bytesRetirados']-c['bytesSinDoblarEnlaces'],[Path(c['carpeta'])/k['ruta']for k in c['ficheros']])
 registro('visor','C','retirada_visor_C',len(t['ficheros']),t['total'],0,[Path(t['origen'])/k for k in t['ficheros']])
 registro('viales','C','retirada_viales_C',v['n'],v['total'],0,[Path(v['raiz'])/k['origen']for k in v['ficheros']])
 arch=abrir('archivo_fuentes_C');assert arch['sha256']==c['reserva']['sha256']==digest(Path(arch['archivo']))
 assert not Path(arch['anterior']).exists()and Path(arch['archivo']).stat().st_size==arch['bytes']
 registro('entregas','E','retirada_archivo_E',r['n'],r['total'],0,[Path(r['origen'])/a['carpeta']/a['nombre']for a in r['ficheros']])
 hard={(a['sha256'].lower(),a['bytes']) for a in r['ficheros']if a['enlacesIniciales']==2}
 assert len(hard)==5 and sum(h[1]for h in hard)==4030495271
 for n in ('entornos','parciales','mods','terreno'):
  origen='retirada_'+n+'_E';j=abrir(origen)
  if n=='entornos':
   paths=[Path(j['origen'])/k for k in j['relativas']]
   assert len(j['enlaces_omitidos'])==22 and j['total']==sum(k['bytes']for k in j['lotes'])
  else:
   if n=='parciales':paths=[Path(j['origen'])/k['rama']for k in j['ficheros']]
   else:paths=[Path(k['origen'])/k['rama']/'package'/k['nombre']for k in j['ficheros']]
   assert j['total']==sum(k['bytes']for k in j['ficheros'])
  registro(n,'E',origen,j['n'],j['total'],0,paths)
 rel=abrir('retirada_relieve_E')
 assert rel['n']==2 and {t0['rama']for t0 in rel['ficheros']}=={'relieve01','relieve02'}
 assert rel['total']==sum(t0['bytes']for t0 in rel['ficheros']) and digest(Path(rel['reserva']['archivo']))==rel['reserva']['sha256']
 registro('relieve','E','retirada_relieve_E',rel['n'],rel['total'],0,[Path(k['ruta'])for k in rel['ficheros']])
 resumen=abrir('retirada_E')
 assert resumen['activo']==c['version']and resumen['libresAntesAlComienzoDelEncargo']==45557149696
 externo=[]
 receipts=[]
 for p0 in sorted(e.glob('retirada_E_*.json')):
  dat=abrir(p0.stem)
  assert dat['terminado'] and dat['version']==c['version'],p0
  files=[x for x in dat['ficheros']if x['retirado']]
  externo.extend(files)
  assert len(files)==dat['retirados']and sum(x['bytes']for x in files)==dat['bytesRetirados']
  linked=[(x['sha256'].lower(),x['bytes'])for x in files if x['enlaceAlComprobar']]
  assert set(linked).issubset(hard)
  hard-=set(linked)
  registro(p0.stem[11:],'E',p0.stem,len(files),dat['bytesRetirados'],sum(x[1]for x in linked),[Path(dat['carpeta'])/k['ruta']for k in files])
  if 'reserva'in dat and isinstance(dat['reserva'],dict):receipts.append(dat['reserva'])
 assert not hard
 assert sum(i0['bytes']for i0 in externo if not i0['enlaceAlComprobar'])==resumen['bytesDescontandoVinculos']==24830179085
 assert {x['ruta']:x['sha256']for x in externo}=={x['ruta']:x['sha256']for x in resumen['ficheros']}and len(externo)==resumen['retirados']==69
 protegidos=[(Path(resumen['carpeta'])/x['ruta'],x['bytes'])for x in resumen['omitidos']if x['clase']=='malla'or 'relieve03'in x['ruta']]
 assert len(protegidos)==2 and all(p.stat().st_size==b0 for p,b0 in protegidos)
 for q in receipts:
  if 'archivo'in q and 'sha256'in q:assert digest(e/q['archivo'])==q['sha256']
 for unit,files in lista.items():
  for f in files:
   assert f.drive==unit+':' and f.is_absolute(),f
   try:f.lstat()
   except FileNotFoundError:continue
   raise RuntimeError('Sigue presente '+str(f))
 registroA=abrir('acta_reserva_compacta')
 assert registroA['primera']==abrir('prefijo_terreno')['sha256'] and registroA==abrir('retirada_terreno_E')['recuperacion']
 cierre=abrir('cierre_reserva')
 assert len(cierre['temporales'])==3 and all(not Path(k['anterior']).exists() for k in cierre['temporales'])
 assert abrir('recuperacion_windows')['archivo']==registroA['sha256']
 assert abrir('autores_tras_limpieza')['firmas_coincidentes']
 assert abrir('cierre_reserva')['sha256']==registroA['sha256']
 ar=abrir('reserva_archivo_E')
 assert digest(e/ar['reserva'])==ar['sha']
 assert abrir('posterior')['mapa']==c['version']and len(abrir('posterior')['archivos_con_sha_revisada'])==17
 assert len(abrir('posterior')['padre_con_sha_revisada'])==2
 assert registroA['verificado']and not registroA['distinto'] and Path(registroA['ruta']).stat().st_size==registroA['bytes']
 assert digest(Path(registroA['ruta']).with_name('Terreno-anterior.json'))==registroA['indice']
 import csv
 pathcat=Path(registroA['ruta']).parent/'Buscar.csv'
 with pathcat.open('r',encoding='utf-8-sig',newline='')as f:rows=list(csv.DictReader(f,delimiter=';'))
 assert len(rows)==len(set((k['Archivo de reserva'],k['Ruta en la reserva']) for k in rows))==961
 assert len(set(k['Archivo de reserva']for k in rows))==5 and all(len(k['SHA-256'])==64 for k in rows)
 catalogo=dict(archivo=pathcat.as_posix(),sha256=digest(pathcat),filas=len(rows))
 data={}
 for unit,start in {'C':c['libresIniciales'],'E':resumen['libresAntesAlComienzoDelEncargo']}.items():
  disk=shutil.disk_usage(unit+':/')
  data[unit]=dict(inicial=start,final=disk.free,diferencia=disk.free-start,ficheros=len(lista[unit]),longitud=sum(k['sin_duplicar']for k in acts[unit].values()),lotes=acts[unit])
  print(unit,len(lista[unit]),'GiB, antes después diferencia',' '.join('%.2f'%(z/(2**30)) for z in [start,disk.free,disk.free-start]))
 r=dict(mapa=c['version'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),discos=data,origen=arch,terreno=registroA,relieve=rel['reserva'],catalogo=catalogo,nota='Las longitudes no son espacio asignado. La variación de espacio libre incluye otros procesos del equipo y las copias de recuperación.')
 out=e/'limpieza.json'
 with out.open('x',encoding='utf8')as f:json.dump(r,f,ensure_ascii=False,indent=2)
 assert abrir('limpieza')==r
if __name__=='__main__':recuento()
