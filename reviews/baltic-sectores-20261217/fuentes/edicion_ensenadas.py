from comun import *
DEST=Path("E:/DayZ-Baltic-Archive/entregas/2026-12-17/45b4194c")
paquete='45b4194cb9c007105e0502a8340b2062856494132639675005104f4aa0a03303'
root=D/'N1'
viejo=Path('E:/DayZ-Baltic-Archive/entregas/2026-12-17/fuentes-2adabd8a/Sectores-Fuentes.zip')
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
def lotes():
 ocupados={};resultado={}
 for grupo in ('via2','viales2','cauces7','saba10','pinar'):
  p=D/grupo/'obra.json'
  resultado[grupo]=p.read_bytes()
  for n,m in json.loads(resultado[grupo])['objetos'].items():
   assert m['coincidencia'] and Path(m['ruta']).name==n and m['actual']!=m['anterior']
   q=m['ruta']
   if q in ocupados:
    assert grupo=='cauces7'and ocupados[q][0]=='via2'and ocupados[q][1]['actual']==m['via2']
   ocupados[q]=(grupo,m)
 assert len(ocupados)==1327
 return ocupados,resultado
def terreno(meta):
 h0=np.load(B/'h.npy');h1=np.load(root/'altura_prueba.npy');m=meta['terreno']
 assert code(h1.tobytes())==m['alturas']and m['wrp']==meta['mundo']
 ix=np.flatnonzero(h1!=h0)
 assert len(ix)==m['nodos']==97575
 diff=io.BytesIO();np.savez_compressed(diff,idx=ix.astype('u4'),antes=h0.ravel()[ix],despues=h1.ravel()[ix])
 return h0,h1,diff.getvalue()
def guardar():
 meta=bruto();rec=indice(meta)
 piezas,grupo=lotes()
 assert len(rec)==3151 and {n for n in rec if n.endswith('.p3d')}==set(piezas)
 h0,h1,cotas=terreno(meta)
 out=DEST/'Baltic-Edicion.zip'
 temp=root/'edicion-final-en-curso.zip'
 archivos={}
 def escribir(z,n,b,pin=None,sin=False):
  assert n not in archivos and '\\' not in n and '..' not in n and not n.startswith('/')and ':'not in n
  tag=code(b)
  if pin is not None:assert tag==pin,(n,pin,tag)
  item(z,n,b,sin);archivos[n]=tag
 if not out.exists()and not temp.exists():
  print('Comprobando edición de partida',flush=True)
  assert sha(viejo)=='2adabd8ad8841e4fcad1133cdce5d8176a8ece822f4817364b0b87d3bc388e59'
  with zipfile.ZipFile(viejo)as orig,zipfile.ZipFile(temp,'x',allowZip64=True)as z:
   antiguas=json.loads(orig.read('sha256.json'))
   assert list(antiguas)+['sha256.json']==orig.namelist()
   for n,h in antiguas.items():assert code(orig.read(n))==h,n
   usados=set()
   for j,(r,(g,m)) in enumerate(sorted(piezas.items())):
    n=Path(r).name
    assert rec[r]==m['actual']
    for clase,carpeta,pin in [('mlod','project/rail',m['mlod']),('odol','native/output',m['actual'])]:
     nombre=clase+'/'+r
     if g in ('via2','viales2'):
      assert antiguas[nombre]==pin
      b=orig.read(nombre)
     else:b=(D/g/carpeta/n).read_bytes()
     escribir(z,nombre,b,pin)
    usados.add(r)
    if j%400==399:print(j+1,flush=True)
   for g,b in grupo.items():escribir(z,'lotes/'+g+'.json',b)
   matiz=read(D/'pinar/matiz.json')
   for lote in ('saba10','cauces7','pinar'):
    path=D/lote
    for n,pin in read(path/'texturas.json')['archivos'].items():
     k=path/'project'/n
     if n==matiz['ruta']:
      k=D/'pinar/project'/n
      assert matiz['antes']==pin
      pin=matiz['despues']
     assert rec[n]==pin
     escribir(z,'material/'+n,k.read_bytes(),pin)
     usados.add(n)
    for f in sorted((path/'pesos').glob('*.png')):
     if lote=='cauces7'and f.name=='surpaso14_mc.png':continue
     escribir(z,'material/fuentes/'+lote+'/'+f.name,f.read_bytes())
    for f in sorted((path/'agrupaciones').glob('*.npz')):escribir(z,'geometria/'+lote+'/'+f.name,f.read_bytes())
    for f in sorted(path.glob('*-fuente.npz')):escribir(z,'geometria/'+lote+'/'+f.name,f.read_bytes())
    for f in ['pinar.json','fisica.json','texturas.json','matiz.json','control_cauces.json','control_terreno.json','cambio.json','uniformidad.json','rebaje.json']:
     if (path/f).is_file():escribir(z,'control/'+lote+'/'+f,(path/f).read_bytes())
   escribir(z,'terreno/alturas.npz',cotas)
   for n in ('vegetacion.npz','reubicadas_validas.json','arbolado.json','wrp.json','lineas.json','llegadas5.json','reparto5.json','perfiles.json','litoral.json','rendimiento.json'):
    escribir(z,'terreno/'+n,(root/n).read_bytes())
   for n in ('control_terreno.json',):
    escribir(z,'control/ensenadas/'+n,(root/n).read_bytes())
   for n in ('cambios.json','trayecto.json','resguardo.json'):
    escribir(z,'control/ensenadas/'+n,(D/'llanura/final'/n).read_bytes())
   for n in ('definitivas.json','curvas_v3.json','ramales.json','pasosSur.json'):
    escribir(z,'terreno/'+n,(D/n).read_bytes(),antiguas['terreno/'+n])
   for n in ('equivalentes.json','optima3/piezas.json','optima3/texturas.json','optima3/compresion.json'):
    escribir(z,'suelo/'+n,(D/n).read_bytes())
   assert sha(D/'optima3/piel.zip')==read(D/'optima3/texturas.json')['archivo']
   with zipfile.ZipFile(D/'optima3/piel.zip')as piel:
    assert len(piel.namelist())==1811
    for n in piel.namelist():
     assert n not in usados and '/data/layers/'in n
     escribir(z,'suelo/'+n,piel.read(n),rec[n],True)
     usados.add(n)
   assert [rec[n]for n in rec.keys()-usados]==[meta['mundo']]
   escribir(z,'fuente.json',enc(dict(padre=A['mapa'],mundo_padre=A['mundo'],terreno_final=meta['mundo'],edicion_anterior=A['edicion'],entrega=paquete,orden=list(grupo),
    nota='Las carpetas mlod, odol, material y suelo contienen las versiones finales. Los dos arroyos con pasarela prevalecen sobre via2. La textura surpaso14_mc de pinar prevalece sobre la de cauces7. Las fichas de control documentan la salida de cada operación antes de su sustitución. La tabla de materiales, símbolos y objetos ya resuelta está en el WRP del paquete. El NPZ de alturas guarda diferencias de la matriz norte arriba frente al paquete padre. La malla de IA está aplazada.')))
   item(z,'sha256.json',enc(archivos))
 if out.exists():temp=out
 print('Releyendo',temp.stat().st_size,flush=True)
 with zipfile.ZipFile(temp)as z:
  m=json.loads(z.read('sha256.json'))
  assert list(m)+['sha256.json']==z.namelist()
  for k,p in m.items():assert p==code(z.read(k))
  assert len([n for n in m if n.startswith('mlod/')])==len(piezas)==len([n for n in m if n.startswith('odol/')])
  assert all(m['odol/'+r]==p['actual'] and m['mlod/'+r]==p['mlod']for r,(g,p) in piezas.items())
  for n,h in rec.items():
   if n.endswith('.wrp'):assert h==meta['mundo'];continue
   tipo='odol'if n.endswith('.p3d')else 'suelo'if '/data/layers/'in n else 'material'
   assert m[tipo+'/'+n]==h
  h=h0.copy()
  with np.load(io.BytesIO(z.read('terreno/alturas.npz'))) as f:
   assert np.array_equal(h.ravel()[f['idx']],f['antes'])
   h.ravel()[f['idx']]=f['despues']
  assert np.array_equal(h,h1)
 pin=sha(temp)
 if not out.exists():os.link(temp,out)
 assert sha(out)==pin
 ficha=dict(archivo=out.name,carpeta=DEST,sha=pin,bytes=out.stat().st_size,modelos=len(piezas),recursos=len(m),altura=code(h1.tobytes()),terreno=meta['mundo'],mapa=paquete,materiales=12,suelo=1811)
 save(E/'edicion-N.json',ficha)
 print(ficha,flush=True)
if __name__=='__main__':guardar()
