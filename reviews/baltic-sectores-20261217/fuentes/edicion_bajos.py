from comun import *


root=D/'O1'
prev=read(E/'edicion-N.json')
assert prev['mapa']=='45b4194cb9c007105e0502a8340b2062856494132639675005104f4aa0a03303' and prev['sha']=='eefecdc8fdae6b59c088955bea98f148d1e9ee084207043165a8342dc67b2726'
paquete=read(E/'cambioNO.json')['despues']
DEST=Path("E:/DayZ-Baltic-Archive/entregas/2026-12-17")/paquete[:8]
assert len(paquete)==64 and set(paquete)<=set("0123456789abcdef")and paquete!=prev['mapa']
viejo=Path(prev['carpeta'])/prev['archivo']
def item(z,n,b,sin=False):
 i=zipfile.ZipInfo(n,(2026,12,17,0,0,0));i.compress_type=zipfile.ZIP_STORED if sin else zipfile.ZIP_DEFLATED
 z.writestr(i,b,compresslevel=None if sin else 5)
def indice(meta):
 return {v['namespace']+'/'+n:k for v in meta['pbo'].values()for n,k in v['recursos'].items()}
def bruto():
 meta=read(root/(pack+'.json'));ruta=root/meta['fichero']
 assert meta['mapa']==paquete and meta['padre']==A['mapa']and meta['malla_sin_regenerar']and meta['zip_releido']
 assert meta['bytes']==ruta.stat().st_size and sha(ruta)==paquete
 DEST.mkdir(exist_ok=True,parents=True)
 assert not DEST.is_junction()and DEST.resolve()==DEST
 dest=DEST/ruta.name
 if not dest.exists():os.link(ruta,dest)
 assert sha(dest)==paquete
 return meta
def terreno(meta):
 h0=np.load(B/'h.npy');h1=np.load(root/'altura_prueba.npy');m=meta['terreno']
 assert code(h1.tobytes())==m['alturas']and m['wrp']==meta['mundo']
 ix=np.flatnonzero(h1!=h0)
 assert len(ix)==m['nodos']==97576
 diff=io.BytesIO();np.savez_compressed(diff,idx=ix.astype('u4'),antes=h0.ravel()[ix],despues=h1.ravel()[ix])
 return h0,h1,diff.getvalue()
def guardar():
 meta=bruto();rec=indice(meta)
 piezas={n for n in rec if n.endswith('.p3d')}
 texturas={n for n in rec if '/data/layers/'in n}
 assert len(rec)==1340+len(texturas) and len(piezas)==1327
 h0,h1,cotas=terreno(meta)
 out=DEST/'Baltic-Edicion.zip'
 temp=root/'edicion-final-en-curso.zip'
 archivos={}
 def escribir(z,n,b,pin=None,sin=False):
  assert n not in archivos and '\\' not in n and '..'not in n and not n.startswith('/')and ':'not in n
  tag=code(b)
  if pin is not None:assert tag==pin,(n,pin,tag)
  item(z,n,b,sin);archivos[n]=tag
 if not out.exists()and not temp.exists():
  print('Edición de partida',prev['sha'],flush=True)
  origen=viejo.read_bytes();assert code(origen)==prev['sha']
  destino=io.BytesIO()
  with zipfile.ZipFile(io.BytesIO(origen))as orig,zipfile.ZipFile(destino,'w',allowZip64=True)as z:
   antiguas=json.loads(orig.read('sha256.json'))
   assert list(antiguas)+['sha256.json']==orig.namelist()
   control=json.loads(orig.read('fuente.json'))
   assert control['entrega']==prev['mapa'] and control['terreno_final']==prev['terreno']
   omitir={'terreno/'+n for n in ('alturas.npz','wrp.json','perfiles.json','litoral.json','rendimiento.json')}
   for n,h in antiguas.items():
    b=orig.read(n);assert code(b)==h,n
    if n=='fuente.json'or n in omitir or n.startswith(('suelo/optima3/','suelo/dayz_baltic_12km_dev/')):continue
    if n.startswith('odol/'):assert n[5:]in piezas and rec[n[5:]]==h
    if n.startswith('material/')and not n.startswith('material/fuentes/'):assert rec[n[9:]]==h
    if n.startswith('terreno/')and (root/n[8:]).exists():assert sha(root/n[8:])==h
    escribir(z,n,b,h)
   escribir(z,'terreno/alturas.npz',cotas)
   for n in sorted(omitir-{'terreno/alturas.npz'}):escribir(z,n,(root/n[8:]).read_bytes())
   for n in ('bajos.json','control_terreno.json'):escribir(z,'control/bajos/'+n,(root/n).read_bytes())
   for n in ('sotobosque-litoral.json','cambioNO.json'):escribir(z,'control/bajos/'+n,(E/n).read_bytes())
   for n in ('piezas.json','texturas.json','compresion.json'):
    escribir(z,'suelo/optima4/'+n,(D/'optima4'/n).read_bytes())
   piel0=(D/'optima4/piel.zip').read_bytes()
   assert code(piel0)==read(D/'optima4/texturas.json')['archivo']
   with zipfile.ZipFile(io.BytesIO(piel0))as piel:
    assert set(piel.namelist())==texturas
    for n in piel.namelist():escribir(z,'suelo/'+n,piel.read(n),rec[n],True)
   control.update(terreno_final=meta['mundo'],entrega=paquete,costa_anterior=prev['mapa'],costa_actual='control/bajos',suelo_actual='suelo/optima4')
   escribir(z,'fuente.json',enc(control))
   item(z,'sha256.json',enc(archivos))
  put(temp,destino.getvalue())
 if out.exists():temp=out
 print('Releyendo',temp.stat().st_size,flush=True)
 contenido=temp.read_bytes()
 with zipfile.ZipFile(io.BytesIO(contenido))as z:
  m=json.loads(z.read('sha256.json'))
  assert list(m)+['sha256.json']==z.namelist()
  for k,p in m.items():assert p==code(z.read(k))
  assert {n[5:]for n in m if n.startswith('mlod/')}==piezas=={n[5:]for n in m if n.startswith('odol/')}
  for n,h in rec.items():
   if n.endswith('.wrp'):assert h==meta['mundo'];continue
   tipo='odol'if n.endswith('.p3d')else 'suelo'if '/data/layers/'in n else 'material'
   assert m[tipo+'/'+n]==h
  h=h0.copy()
  with np.load(io.BytesIO(z.read('terreno/alturas.npz'))) as f:
   assert np.array_equal(h.ravel()[f['idx']],f['antes'])
   h.ravel()[f['idx']]=f['despues']
  assert np.array_equal(h,h1)
 pin=code(contenido)
 if not out.exists():os.link(temp,out)
 assert sha(out)==pin
 ficha=dict(archivo=out.name,carpeta=DEST,sha=pin,bytes=out.stat().st_size,modelos=len(piezas),recursos=len(m),altura=code(h1.tobytes()),terreno=meta['mundo'],mapa=paquete,materiales=12,suelo=len(texturas))
 save(E/'edicion-O.json',ficha)
 print(ficha,flush=True)
if __name__=='__main__':guardar()
