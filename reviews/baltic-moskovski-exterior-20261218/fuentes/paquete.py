"""Conserva las tres unidades del mapa. Empaqueta por bloques y contrasta tras descomprimir."""
from reconocer import *
from cabecera import VIAS
from materiales_juego import pareja
NOMBRE='Baltic-Moskovski'
MB=1<<20
def insumos(root,con,mat,rail):
 wr=read(root/'wrp.json')
 reg=read(root/'registro.json')
 cfg=read(T/'config/clase.json')
 assert sha(T/'config/config.bin')==cfg['bin'] and cfg['partida']==sha(PARENT/'config.bin')and cfg['clase']==CLASS
 paso=read(con/'paso.json')
 world_path=T/'sector02/final'/WRP
 assert sha(world_path)==wr['wrp']==PRIMERA['mundo']and wr['base']==BASE['mundo']
 assert cfg['bin']==PRIMERA['pbo'][PBO]['recursos']['config.bin']
 assert reg['sha']==paso['odol']and reg['path']==MODEL
 info=read(rail/'vias.json');pasos=read(rail/'transito.json')
 assert sha(mat/'materia.json')==info['materia']and sha(rail/'vias.json')==pasos['sha']
 repo={WRP:world_path,'config.bin':T/'config/config.bin'}
 add={LOC+'/'+Path(MODEL).name:con/'native/output'/Path(MODEL).name}
 for f in sorted((mat/'materiales').iterdir()):
  assert f.suffix in ('.rvmat','.paa')
  add[LOC+'/'+f.name]=f
 rutas={s.replace('\\','/').removeprefix(WORLD+'/') for grupo in paso['materiales'].values() for s in grupo if not s.startswith('dz\\')}
 via={LOC+'/'+k+e for k in ('viajero','muelle')for e in ('.rvmat','_co.paa','_nohq.paa','_smdi.paa')}
 assert set(add)==rutas|via|{MODEL.removeprefix(WORLD+'/')}and len(add)==49
 assert all(sha((rail if k in via else con)/'project'/WORLD/k)==sha(f)for k,f in add.items()if not k.endswith('.p3d'))
 for n in VIAS:
  d=info['ficheros'][n]
  key='rail/'+n+'.p3d'
  assert d['fuente']['modelo']==WORLD+'/'+key
  path=rail/'native/output'/(n+'.p3d')
  assert sha(path)==d['odol']==pasos['modelos'][n]['nuevo']
  repo[key]=path
 assert sha(add[LOC+'/'+Path(MODEL).name])==reg['sha']
 return repo,add
def bloques(f,l):
 while l:
  a=f.read(min(l,4*MB));assert a
  l-=len(a)
  yield a
def cabecera(hd,t,repo,add):
 assert hd[-21:]==bytes(21) and not set(t)&set(add)
 q=bytearray(hd[:-21])
 for n,p in repo.items():
  assert not t[n].original
  struct.pack_into('<I',q,t[n].fields+16,p.stat().st_size)
 for n,p in add.items():
  assert re.fullmatch(r'moskovski/[a-z_01]+\.(p3d|paa|rvmat)',n)
  q+=n.replace('/','\\').encode('ascii')+b'\0'+struct.pack('<5I',0,0,0,0,p.stat().st_size)
 q+=bytes(21)
 return bytes(q)
def armar(z,repo,add):
 for n,pin in BASE['archivos'].items():
  path=PARENT/n
  h,t,a=table(path)
  q=cabecera(h,t,repo,add)if n==PBO else h
  entry=zipfile.ZipInfo(RUTA+n,(2026,12,18,0,0,0));entry.compress_type=zipfile.ZIP_DEFLATED
  ha=hashlib.sha1();hb=hashlib.sha256()
  with path.open('rb') as f,z.open(entry,'w')as g:
   def dar(b):
    ha.update(b);g.write(b)
   def fichero(p):
    with p.open('rb')as nuevo:
     for b in bloques(nuevo,p.stat().st_size):dar(b)
   assert f.read(len(h))==h
   hb.update(h);dar(q)
   for k,v in t.items():
    assert f.tell()==v.offset
    cambio=n==PBO and k in repo
    for b in bloques(f,v.size):
     hb.update(b)
     if not cambio:dar(b)
    if cambio:fichero(repo[k])
   if n==PBO:
    for s in add.values():fichero(s)
   fin=f.read()
   assert len(fin)==21
   hb.update(fin);assert hb.hexdigest()==pin
   g.write(b'\0'+ha.digest())
  print(n,'incluido',flush=True)
def auditar(p,repo,add):
 files={};todas={}
 with zipfile.ZipFile(p)as z:
  assert z.namelist()==[RUTA+n for n in BASE['archivos']]
  for n,pin in BASE['archivos'].items():
   path=PARENT/n
   h,t,a=table(path)
   delta={**repo,**add}if n==PBO else {}
   size=z.getinfo(RUTA+n).file_size
   ha=hashlib.sha1();hb=hashlib.sha256()
   with z.open(RUTA+n)as f:
    q,s,attr=pbo_table(f,size)
    assert a==attr and q==(cabecera(h,t,repo,add)if n==PBO else h)
    assert list(s)==list(t)+ (list(add)if n==PBO else [])
    ha.update(q);hb.update(q)
    with path.open('rb')as base:
     base.seek(len(h))
     if f.tell()!=len(q):f.seek(len(q))
     for k,v in s.items():
      assert f.tell()==v.offset
      if k in t:assert base.tell()==t[k].offset
      if k in delta and k in t:base.seek(t[k].size,1)
      ctrl=hashlib.sha256()
      for b in bloques(f,v.size):
       ha.update(b);hb.update(b)
       if k not in delta:assert b==base.read(len(b)),k
       if k in delta or k==NM:ctrl.update(b)
      if k==NM:assert ctrl.hexdigest()==BASE['malla']
      if k in delta:assert ctrl.hexdigest()==sha(delta[k])
    fin=f.read()
    assert fin==b'\0'+ha.digest()
    hb.update(fin)
   files[n]=hb.hexdigest()
   if n!=PBO:assert files[n]==pin
   todas[n]=dict(antes=pin,ahora=files[n],bytes=size,namespace=attr['prefix'].replace('\\','/'),cabecera=code(q),conservados=len(t)-(len(repo)if n==PBO else 0),modificados=len(repo)if n==PBO else 0,agregados=list(add)if n==PBO else [],recursos={k:sha(v)for k,v in delta.items()})
   print('releído',n,files[n],flush=True)
 return files,todas
def hacer(root,con,mat,rail,acabado=None):
 t0=time.monotonic();repo,add=insumos(root,con,mat,rail)
 if acabado:
  # Conservar los insumos de Binarize y sustituir sólo la normal externa del revoque.
  # El P3D retiene las rutas de material. No hay mapas de textura incrustados.
  from plaza import KEY,PREVIA,MARCHA
  r=read(acabado/'plaza.json')
  old=read(PREVIA/'Baltic-Moskovski.json')
  assert r['entrada']==old['mapa']==MARCHA and r['pieza']==KEY
  assert r['antes']==sha(add[KEY])==old['pbo'][PBO]['recursos'][KEY]
  for k,src in list(add.items()):
   if k.endswith('.p3d'):continue
   p=acabado/'materiales'/src.name
   if k==KEY:assert sha(p)==r['despues']!=r['antes']
   else:assert sha(p)==sha(src)
   add[k]=p
 p=root/(NOMBRE+'.zip')
 if not p.exists():
  print('ensamblando',p,flush=True)
  with zipfile.ZipFile(p,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as z:armar(z,repo,add)
 print('lectura completa',p.stat().st_size,'s',round(time.monotonic()-t0,1),flush=True)
 files,tabla=auditar(p,repo,add)
 wr=read(root/'wrp.json')
 met=dict(unidad=NOMBRE,fecha='2026-12-18',estado='candidato privado de estación y andén',actualiza=inside['mapa'],padre=BASE['mapa'],paquete_origen=BASE['fichero'],malla=BASE['malla'],malla_generada_con_mundo=BASE['malla_generada_con_mundo'],malla_corresponde_a_este_mundo=False,malla_sin_regenerar=True,navegacion='IA aplazada hasta el final del mapa',mapa=sha(p),fichero=p.name,mundo=wr['wrp'],terreno=wr,archivos=files,pbo=tabla,bytes=p.stat().st_size,zip_releido=True,probado_en_servidor=False,probado_en_cliente=False)
 save(root/(NOMBRE+'.json'),met)
 print('paquete',met['mapa'],round(time.monotonic()-t0,1),flush=True)
if __name__=='__main__':hacer(*(T/p for p in sys.argv[1:]))
