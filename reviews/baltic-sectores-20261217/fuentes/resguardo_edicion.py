from origen_pbo_local import disponible,real,local
usar=disponible()
from comun import *
def grupos():
 piezas={}
 src=local if usar else real
 for lote,dir0 in [('via2',real),('cauces3',src),('saba6',src),('viales2',src)]:
  p=dir0/lote
  for n,m in read(p/'obra.json')['objetos'].items():
   assert m['coincidencia'] and Path(m['ruta']).name==n
   ruta=m['ruta']
   if ruta in piezas:
    assert lote=='cauces3' and m['via2']==piezas[ruta]['odol'][1]
   piezas[ruta]=dict(mlod=(p/'project/rail'/n,m['mlod']),odol=(p/'native/output'/n,m['actual']))
 assert len(piezas)==1319,len(piezas)
 return piezas
def item(z,n,b):
 i=zipfile.ZipInfo(n,(2026,12,17,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED
 z.writestr(i,b,compresslevel=5)
def guardar():
 src=local if usar else real
 folder=Path('E:/DayZ-Baltic-Archive/entregas/2026-12-17/fuentes-2adabd8a');folder.mkdir(exist_ok=True,parents=True)
 dest=folder/'Sectores-Fuentes.zip'
 temp=(src if usar else real)/'edicion-en-curso.zip'
 pp=grupos()
 base=real/'G1'
 wrp=src/'cauces3'
 pre=src/'base'
 h0=np.load(pre/'h.npy');h1=np.load(wrp/'altura_prueba.npy');meta=read(wrp/'wrp.json')
 edit=np.flatnonzero(h1!=h0)
 assert len(edit)==meta['nodos']and code(h1.tobytes())==meta['alturas']
 diff=io.BytesIO();np.savez_compressed(diff,idx=edit.astype('u4'),antes=h0.ravel()[edit],despues=h1.ravel()[edit])
 root=src/'D1'
 veg=root/'vegetacion.npz'
 assert sha(veg)==sha(base/'vegetacion.npz')and sha(wrp/'wrp.json')==sha(base/'wrp.json')
 files={}
 def escribir(z,n,b,pin=None):
  assert n not in files and '\\' not in n and '..' not in n
  tag=code(b)
  if pin is not None:assert tag==pin,(n,pin,tag)
  item(z,n,b);files[n]=tag
 if not dest.exists():
  print('Modelos',len(pp),flush=True)
  with zipfile.ZipFile(temp,'x',allowZip64=True)as z:
   for j,(r,p) in enumerate(sorted(pp.items())):
    for clase,(f,pin) in p.items():escribir(z,clase+'/'+r,f.read_bytes(),pin)
    if j%300==299:print(j+1,flush=True)
   for lote in ('saba6','cauces3'):
    path=src/lote
    for n,pin in read(path/'texturas.json')['archivos'].items():escribir(z,'material/'+n,(path/'project'/n).read_bytes(),pin)
    for f in (path/'pesos').glob('*.png'):escribir(z,'material/fuentes/'+lote+'/'+f.name,f.read_bytes())
   for p in (src/'cauces3/agrupaciones').glob('*.npz'):escribir(z,'geometria/'+p.name,p.read_bytes())
   if usar:
    for p in (local/'sol2').glob('p31_*.p3d.npz'):escribir(z,'geometria/'+p.name,p.read_bytes())
   escribir(z,'terreno/alturas.npz',diff.getvalue())
   escribir(z,'terreno/vegetacion.npz',veg.read_bytes())
   for n in ('reubicadas_validas.json','arbolado.json','wrp.json','lineas.json','llegadas4.json','reparto4.json'):
    escribir(z,'terreno/'+n,(base/n).read_bytes())
   for n in ('definitivas.json','curvas_v3.json','ramales.json','pasosSur.json'):
    escribir(z,'terreno/'+n,(src/n).read_bytes())
   for n in ('equivalentes.json','optima/piezas.json','optima/texturas.json','optima/compresion.json'):
    escribir(z,'suelo/'+n,(real/n).read_bytes())
   for n in ('viales2','cauces3','saba6','via2'):
    escribir(z,'lotes/'+n+'.json',((real if n=='via2'else src)/n/'obra.json').read_bytes())
   escribir(z,'fuente.json',enc(dict(padre=A['mapa'],mundo_padre=A['mundo'],terreno_final=meta['wrp'],edicion_anterior=A['edicion'],orden=['via2','cauces3','saba6','viales2'],nota='Los modelos de arroyo con pasarela prevalecen sobre los dos estados intermedios de via2. La superficie PAA de suelo se extrae de los PBO finales por la huella de cada recurso. El mundo completo incluye las referencias cartográficas y las tablas de materiales ya resueltas.')))
   item(z,'sha256.json',enc(files))
  print('Releyendo',temp.stat().st_size,flush=True)
 else:temp=dest
 with zipfile.ZipFile(temp)as z:
  m=json.loads(z.read('sha256.json'));assert list(m)+['sha256.json']==z.namelist()
  for k,p in m.items():assert p==code(z.read(k))
  assert len([n for n in m if n.startswith('mlod/')])==len(pp)==len([n for n in m if n.startswith('odol/')])
  assert all(m['odol/'+r]==p['odol'][1] and m['mlod/'+r]==p['mlod'][1] for r,p in pp.items())
  h=h0.copy()
  with np.load(io.BytesIO(z.read('terreno/alturas.npz'))) as f:
   assert np.array_equal(h.ravel()[f['idx']],f['antes'])
   h.ravel()[f['idx']]=f['despues']
  assert np.array_equal(h,h1)
 if not dest.exists():put(dest,temp.read_bytes())
 assert sha(temp)==sha(dest)
 ficha=dict(archivo=dest.name,sha=sha(dest),bytes=dest.stat().st_size,modelos=len(pp),recursos=len(m),altura=code(h1.tobytes()),terreno=meta['wrp'])
 save(E/'edicion.json',ficha)
 print(ficha,flush=True)
if __name__=='__main__':guardar()
