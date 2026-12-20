"""Copia independiente y por contenido de los archivos ya probados. Sin tocar la entrega anterior."""
from eje_hitos import *
MANIFEST='Baltic-Tres-Hitos.json'
PIN_FINAL='a24ca10d4575eb5b731280abe4b51e98a78b441afb6b0d029b1b826cea222c68'
PIN_ED='cdc6c799eeb75a1f954786f53758860edf3c916314af4d7aba667d54e92d070d'
ARTE={
 'B01_Begunitsy_v8.blend':(BN/'Begunitsy_v8.blend',BN/'SHA256.txt','6f811421634f62d8752147f9e984f4969318bedc8a2c79f9508c36c42189217d'),
 'U01_Capitania_v12.blend':(UC/'UstLuga_v12.blend',UC/'UstLuga_v12_SHA256.txt','7c0a207c21b65e79b692e61a89049e50bfd2282461fac5e638301d5c0854dce1'),
 'U02_Maderero.blend':(UM/'UstLuga.blend',UM/'SHA256.txt','fc9fd826c37aae5b707588ddc6d0cf62fe950b0294a8b117fac9fe576ce94ab8')}
DEST=ARCH/PIN_FINAL[:8]
def ficha(p):return dict(sha256=sha(p),bytes=p.stat().st_size)
def validar_directorio():
 DEST.mkdir(exist_ok=True,parents=True)
 assert not any(p.is_symlink()or p.is_junction()for p in (DEST,ARCH))
 assert DEST.resolve().parent.parent==IN.parent.resolve().parent and DEST.resolve()!=IN.resolve()
def fuente(rt):
 m=read(rt/MANIFEST);ed=read(rt/'edicion.json')
 assert m['mapa']==PIN_FINAL==ed['mapa'] and ed['sha']==PIN_ED and m['mundo']==ed['mundo']
 assert m['padre']==MAP and sha(IN/'Baltic-Moskovski.json')==PIN
 assert ed['anterior']==OLD['edicion'] and ed['mundo_y_config_y_malla']==3 and ed['contrastados']==3460
 assert ed['hitos']==sha(rt/'Baltic-Hitos.json')==sha(OUT/'Baltic-Hitos.json')
 assert m['malla_sin_regenerar'] and m['malla']==OLD['malla'] and m['zip_releido']
 assert m['fichero']=='Baltic-Tres-Hitos.zip'and ed['fichero']=='Baltic-Edicion.zip'
 return m,ed
def copia(rt):
 if not __debug__:raise RuntimeError('Usar Python sin -O para validar la entrega')
 m,ed=fuente(rt)
 validar_directorio()
 control={}
 def anadir(p,h,n=None):
  out=DEST/(n or p.name)
  assert out.resolve().parent==DEST.resolve() and out.name not in control and not out.is_symlink()
  if not out.exists():
   b=hashlib.sha256()
   with p.open('rb') as fi,out.open('xb')as fo:
    while data:=fi.read(1<<20):
     if fo.write(data)!=len(data):raise OSError(str(out))
     b.update(data)
   assert b.hexdigest()==h,out
  assert out.stat().st_size==p.stat().st_size and not out.samefile(p)
  control[out.name]=ficha(out)
  assert control[out.name]['sha256']==h,out
  print('Leído',out.name,out.stat().st_size,h[:12],flush=True)
 for n,h in [(m['fichero'],m['mapa']),(ed['fichero'],ed['sha']),('Baltic-Hitos.json',ed['hitos'])]:anadir(rt/n,h)
 for n,(p,f,h)in ARTE.items():
  assert h+'  '+p.name in f.read_text('utf-8-sig').splitlines()
  anadir(p,h,n)
 for n in ('Moskovski.blend','Anden.blend','Plaza.blend'):anadir(IN/n,OLD['material_entrega'][n]['sha256'])
 anadir(F/'LEEME-edicion.md',sha(F/'LEEME-edicion.md'),'EDICION.md')
 save(E/'material.json',control)
 print(len(control),'archivos',sum(v['bytes']for v in control.values()))
if __name__=='__main__':copia(Z/sys.argv[1])
