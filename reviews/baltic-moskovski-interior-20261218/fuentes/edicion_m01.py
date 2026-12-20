"""Edición acumulada y pieza M01 intercambiable. Cotejo de materiales con el ZIP de juego."""
from base_m01 import *
from sumar_clase import ampliar
from paquete import bloques
import gc
DATE=(2026,12,18,0,0,0)
TAGS='Moskovski-M01.zip','Baltic-Edicion.zip'
COUNCIL=Path.home()/'ObsidianVault/AI/10_Projects/DayZ_Baltic_12km/research/2026-12-18-council-moskovski-m01/SCORECARD.md'
def zipadd(z,idx,name,data,h=None):
 assert not ('\\'in name or '..'in name or ':'in name or name.startswith('/') or name in idx)
 data=data if isinstance(data,bytes) else data.read_bytes()
 sha1=code(data)
 if h is not None:assert sha1==h,name
 idx[name]=sha1
 nozip=name.endswith(('.npz','.zip','.png','.jpg','.blend'))
 zipfileobj=zipfile.ZipInfo(name,DATE)
 z.writestr(zipfileobj,data,compress_type=zipfile.ZIP_STORED if nozip else zipfile.ZIP_DEFLATED,compresslevel=None if nozip else 4)
def final(z,idx):
 assert len({k.casefold() for k in idx})==len(idx)
 z.writestr(zipfile.ZipInfo('sha256.json',DATE),enc(idx),compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
def checkzip(bs):
 idx={}
 with zipfile.ZipFile(io.BytesIO(bs))as z:
  idx=json.loads(z.read('sha256.json'))
  assert list(idx)+['sha256.json']==z.namelist()
  for k,h in idx.items():assert code(z.read(k))==h,k
 return idx
def lector(q):return json.loads(q)
def contenido(root,src,ml,skin,art):
 m=read(root/'Baltic-Moskovski.json')
 assert m['padre']==BASE['mapa'] and m['malla_sin_regenerar'] and m['zip_releido']
 reg=read(root/'registro.json');ref=read(src/'odol.json')
 rec=m['pbo'][PBO]['recursos']
 assert reg['sha']==ref['odol']==rec[LOC+'/'+Path(MODEL).name]
 assert reg['path']==MODEL and reg['clase'][0]==CLASS
 assert m['mundo']==rec[WRP]
 cpp=ampliar(SRC.read_bytes())
 assert cpp==(T/'config/config.cpp').read_bytes() and sha(T/'config/config.bin')==rec['config.bin']
 slot=read(PUB/'Baltic-Hitos.json')
 assert slot['lotes'][0]==LOT and len(slot['lotes'])==4
 spot=dict(slot,actualiza=PRIMERA['mapa'],mapa=m['mapa'],mundo=m['mundo'],estado='M01 incorporado. Los tres solares restantes se conservan para las otras ramas.',integrados=['M01'],reservados_en_esta_rama=[i['id'] for i in slot['lotes'][1:]],padre=BASE['mapa'],registro_m01={k:v for k,v in reg.items()if k!='solar'})
 fu={};f=io.BytesIO()
 with zipfile.ZipFile(f,'w')as z:
  def add(k,b,h=None):zipadd(z,fu,k,b,h)
  add('LEEME.md',R/'EDICION.md')
  add('registro.json',root/'registro.json')
  add('paso.json',src/'paso.json')
  assert read(root/'reloj.json')['actual']==reg['sha']
  add('reloj.json',root/'reloj.json')
  add('control/cambios.json',root/'cambios.json')
  add('control/interior.json',root/'interior.json')
  add('control/dinteles.json',root/'dinteles.json')
  add('sumar_clase.py',R/'fuentes/sumar_clase.py')
  add('Moskovski.blend',art/'Moskovski.blend',read(art/'inspection.json')['saved_file_sha256'])
  add('mlod/'+MODEL,ml/Path(MODEL).name,ref['mlod'])
  add('listo/'+MODEL,src/'native/output'/Path(MODEL).name,ref['odol'])
  for item in sorted((skin/'materiales').glob('*')):
   add('listo/'+DIRECT+'/'+item.name,item,rec[LOC+'/'+item.name])
  for item in sorted((skin/'texto').glob('*.rvmat')):add('rvmat/'+item.name,item)
  for item in sorted((art/'texturas').glob('*.png')):add('texturas/'+item.name,item)
  add('nivel1.json',art/'nivel1.json')
  for name in ['materia.json','mlod.json','odol.json','clase.json','inspection.json']:
   add('control/'+name,{'materia.json':skin,'mlod.json':ml,'odol.json':src,'clase.json':T/'config','inspection.json':art}[name]/name)
  assert len([p for p in fu if p.startswith('texturas/')])==37
  assert len([p for p in fu if p.startswith('rvmat/')])==9
  lista={p[6:]:h for p,h in fu.items()if p.startswith('listo/')}
  assert len(lista)==33 and lista=={WORLD+'/'+k:v for k,v in rec.items()if k.startswith(LOC+'/')}
  integracion=dict(lote='M01',actualiza=PRIMERA['mapa'],reemplazar_recursos_si_ya_existe=True,padre=m['padre'],mapa=m['mapa'],wrp=m['mundo'],prefijo=WORLD,pbo=PBO,material=lista,clase=CLASS,ruta=MODEL,config_fuente_padre=sha(SRC),config_fuente_m01=code(cpp),config_bin_m01=rec['config.bin'],registro=fu['registro.json'],transito=fu['paso.json'],minutero=fu['reloj.json'],editable=fu['Moskovski.blend'],traslado=reg['traslado'],modo='Resolver ID e índice contra la rama receptora. Conservar pivote y matriz. Ver LEEME.md.',incluye_navegacion=False)
  add('integracion.json',enc(integracion))
  final(z,fu)
 data=f.getvalue()
 assert checkzip(data)==fu
 print('Estación',len(fu),'entradas',len(data),'bytes',flush=True)
 put(root/TAGS[0],data)
 save(root/'Baltic-Hitos.json',spot)
 return data,spot
def componer(root,src,ml,skin,art):
 m=read(root/'Baltic-Moskovski.json')
 single,slot=contenido(root,src,ml,skin,art)
 print('Leyendo padre',flush=True)
 old=(PUB/BASE['archivo_edicion']).read_bytes()
 assert code(old)==BASE['edicion']
 f=io.BytesIO();idx={}
 with zipfile.ZipFile(io.BytesIO(old))as prev,zipfile.ZipFile(io.BytesIO(single))as unit,zipfile.ZipFile(f,'w',allowZip64=True)as z:
  def add(k,data,h=None):zipadd(z,idx,k,data,h)
  hist=lector(prev.read('sha256.json'))
  header=lector(prev.read('fuente.json'))
  assert list(hist)+['sha256.json']==prev.namelist() and header['entrega']==BASE['mapa'] and header['terreno_final']==BASE['mundo']
  for n,b in hist.items():add(('control/bf7b112d/'if n=='fuente.json'else '')+n,prev.read(n),b)
  print('Heredados',len(hist),flush=True)
  station=lector(unit.read('sha256.json'))
  for k,h in station.items():
   if k.startswith('mlod/'):r=k
   elif k.startswith('listo/'):r=('odol/' if k.endswith('.p3d')else 'material/')+k[6:]
   elif k.startswith('rvmat/'):r='material/fuentes/'+DIRECT+'/'+Path(k).name
   else:r='moskovski/'+k
   add(r,unit.read(k),h)
  add('moskovski/Baltic-Hitos.json',enc(slot))
  add('moskovski/config/config.cpp',T/'config/config.cpp')
  add('moskovski/config/config.bin',T/'config/config.bin')
  for q in [root,T/'testigo']:
   rel='obra/'if q==root else 'testigo/'
   for name in ('entrada.json','sector.json','recibo.json','nativo/output/baltic_trial.wrp'):
    add('moskovski/'+rel+name,((T/'sector02') if q==root and name.startswith('nativo/') else q)/name)
  for name in ['wrp.json','Baltic-Moskovski.json']:add('moskovski/obra/'+name,root/name)
  for name in ['anden.json']:add('moskovski/cotas/'+name,T/name)
  add('moskovski/plan.md',COUNCIL)
  for n in ('anden','frente','sala','sala_a','anden_a'):add('moskovski/referencias/'+n+'.jpg',R/'referencias'/(n+'.jpg'))
  for p in sorted((R/'fuentes').glob('*.py')):
   if p.stem in {'ajuste_sala','dinteles','bovedas','aligerar','ebanisteria','oficina','terrazo','revoque','oficios','parentesco','estimacion','ajuar','ajuste','arquitectura','bandas','base_m01','cerrajeria','configuracion','cubiertas','distancia','edicion_m01','edificio','emplazamiento','estado_reloj','fabrica','haya','intemperie','lectura_paa','materia','materiales_juego','modelo','paquete','paso','revision_blender','rotulos','sala','sector','sumar','sumar_clase','taller_blender'}:add('moskovski/fuentes/'+p.name,p)
  hd=dict(header,actualiza=PRIMERA['mapa'],edicion_que_sustituye=PRIMERA['edicion'],padre=BASE['mapa'],mundo_padre=BASE['mundo'],entrega=m['mapa'],terreno_final=m['mundo'],edicion_anterior=BASE['edicion'],estacion='moskovski/registro.json',recursos_estacion='moskovski/integracion.json',proximo='moskovski/Baltic-Hitos.json',malla=m['malla'],malla_sin_regenerar=True,nota='Interior revisado sobre 16685721. En una rama con M01 sólo se sustituyen los recursos del edificio, sin altas ni traslados. La edición total incluye la instalación inicial sobre bf7b112d. Ver moskovski/LEEME.md. Las otras tres reservas están separadas. Fuentes anteriores en control/bf7b112d/fuente.json.')
  add('fuente.json',enc(hd));final(z,idx)
 del old
 b=f.getvalue()
 print('Contraste de edición',len(idx),len(b),flush=True)
 assert checkzip(b)==idx
 odol={k[5:]for k in idx if k.startswith('odol/')}
 mlod={k[5:]for k in idx if k.startswith('mlod/')}
 assert odol==mlod and len(odol)==1374
 metas={k.split('/',1)[1]:v for k,v in idx.items()if k.startswith(('odol/','suelo/'+WORLD+'/','material/'))and not k.startswith('material/fuentes/')}
 assert len(metas)==1374+1811+12+32,len(metas)
 put(root/TAGS[1],b)
 editsha=code(b);edsz=len(b)
 del f,b
 gc.collect()
 # Contraste independiente con los PBO legibles por el motor. También se relee el .nm heredado.
 data=(root/m['fichero']).read_bytes()
 assert code(data)==m['mapa']
 visto=set();total=0
 with zipfile.ZipFile(io.BytesIO(data))as packed:
  for pbo in m['archivos']:
   h=hashlib.sha256()
   name=RUTA+pbo
   with packed.open(name)as pf:
    hd,tabla,attrs=pbo_table(pf,packed.getinfo(name).file_size)
    pref=attrs['prefix'].replace('\\','/').lower().strip('/')
    if pf.tell()!=len(hd):pf.seek(len(hd))
    h.update(hd)
    for k,j in tabla.items():
     assert j.offset==pf.tell()
     ruta=pref+'/'+k
     hv=hashlib.sha256()
     for block in bloques(pf,j.size):
      h.update(block);hv.update(block)
     hh=hv.hexdigest()
     if ruta in metas:
      assert ruta not in visto and hh==metas[ruta],ruta
      visto.add(ruta)
     if pbo==PBO and k in [WRP,NM,'config.bin']:
      assert hh=={WRP:m['mundo'],NM:BASE['malla'],'config.bin':idx['moskovski/config/config.bin']}[k]
      total+=1
    h.update(pf.read())
   assert h.hexdigest()==m['archivos'][pbo]
   print('PBO',pbo,len(visto),flush=True)
 assert visto==set(metas) and total==3
 recibo=dict(mapa=m['mapa'],mundo=m['mundo'],anterior=BASE['edicion'],fichero=TAGS[1],sha=editsha,bytes=edsz,modelos=len(odol),recursos=len(idx),contrastados=len(visto),modulo=TAGS[0],sha_modulo=code(single),bytes_modulo=len(single),hitos=code(enc(slot)))
 save(root/'edicion.json',recibo);print(recibo,flush=True)
if __name__=='__main__':componer(*(T/n for n in sys.argv[1:]))
