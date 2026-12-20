"""Un único mod de 6 PBO. Relectura y comparación con el mod b87d5a4f."""
from identidad_hitos import *
from distrito_pbo import cabecera,bloques
NOMBRE='Baltic-Tres-Hitos'
def insumos(sector,capa):
 wr=read(sector/'wrp.json');piso=read(capa/'capas.json');cfg=read(E/'identidades.json')['mundo']
 assert wr['base']==OLD['mundo']and wr['altas']==3 and wr['red']==OLD['terreno']['red']and wr['objetos']==2586002
 assert piso['antes']==MAP and piso['union']==80
 repo={WRP:sector/'final'/WRP,'config.bin':CFG/'config.bin'}
 assert sha(repo[WRP])==wr['wrp']and sha(repo['config.bin'])==cfg['actual']
 ta=table(PRIV/PBO)[1]
 with (PRIV/PBO).open('rb') as f:
  for n,m in piso['capas'].items():
   assert n.startswith('data/layers/') and m['exterior']==0 and code(get(f,ta[n]))==m['antes']
   repo[n]=capa/'capas'/n
   assert sha(repo[n])==m['despues']
  assert code(get(f,ta['config.bin']))==cfg['antes']
 assert NM not in repo and set(repo)<=set(ta)
 return repo,{}
def armar(z,repo,add,base_elegida=PRIV):
 for n,pin in OLD['archivos'].items():
  path=base_elegida/n
  h,t,a=table(path)
  q=cabecera(h,t,repo,add)if n==PBO else h
  entry=zipfile.ZipInfo(RUTA+n,(2026,12,19,0,0,0));entry.compress_type=zipfile.ZIP_DEFLATED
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
def auditar(p,repo,add,base_elegida=PRIV,control=None):
 files={};todas={}
 with zipfile.ZipFile(p)as z:
  assert z.namelist()==[RUTA+n for n in OLD['archivos']]+[RUTA+CODE[k]+'.pbo'for k in IDS]
  for n,pin in OLD['archivos'].items():
   path=base_elegida/n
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
       if control is not None or k in delta or k==NM:ctrl.update(b)
      if control is not None:
       clave=a['prefix'].replace(chr(92),'/').lower().strip('/')+'/'+k
       assert clave not in control
       control[clave]=ctrl.hexdigest()
      if k==NM:assert ctrl.hexdigest()==OLD['malla']
      if k in delta:assert ctrl.hexdigest()==sha(delta[k])
    fin=f.read()
    assert fin==b'\0'+ha.digest()
    hb.update(fin)
   files[n]=hb.hexdigest()
   if n!=PBO:assert files[n]==pin
   todas[n]=dict(antes=pin,ahora=files[n],bytes=size,namespace=attr['prefix'].replace('\\','/'),cabecera=code(q),conservados=len(t)-(len(repo)if n==PBO else 0),modificados=len(repo)if n==PBO else 0,agregados=list(add)if n==PBO else [],recursos={k:sha(v)for k,v in delta.items()})
   print('releído',n,files[n],flush=True)
  idt=read(E/'identidades.json')
  for k in IDS:
   q=idt['edificios'][k]
   pre=CODE[k];n=pre+'.pbo';bb=z.read(RUTA+n)
   assert code(bb)==q['nuevo'] and n not in files
   h,t,atr=plano_pbo(bb)
   assert atr['prefix']==pre and pre not in [s['namespace']for s in todas.values()]
   inv={nm:code(bb[v.offset:v.offset+v.size])for nm,v in t.items()}
   assert inv==q['inventario']
   if control is not None:
    for nm,ss in inv.items():
     ruta=pre+'/'+nm
     assert ruta not in control
     control[ruta]=ss
   files[n]=code(bb)
   todas[n]=dict(antes=None,autor=q['origen'],ahora=files[n],bytes=len(bb),namespace=pre,cabecera=code(h),conservados=0,modificados=0,agregados=list(t),recursos=inv)
   print('releído',n,files[n],flush=True)
 assert len(files)==6
 return files,todas
def hacer(root,sector,capa):
 root.mkdir(parents=True,exist_ok=True)
 t0=time.monotonic();repo,add=insumos(sector,capa)
 p=root/(NOMBRE+'.zip')
 if not p.exists():
  print('ensamblando',p,flush=True)
  with zipfile.ZipFile(p,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
    armar(z,repo,add)
    for k in IDS:
     n=CODE[k]+'.pbo'
     entry=zipfile.ZipInfo(RUTA+n,(2026,12,19,0,0,0));entry.compress_type=zipfile.ZIP_DEFLATED
     z.writestr(entry,(ADD/n).read_bytes(),compresslevel=5)
 print('lectura completa',p.stat().st_size,'s',round(time.monotonic()-t0,1),flush=True)
 files,tabla=auditar(p,repo,add)
 wr=read(sector/'wrp.json')
 met=dict(unidad=NOMBRE,fecha='2026-12-19',estado='candidato privado de integración cultural y portuaria',actualiza=MAP,padre=OLD['mapa'],paquete_origen=OLD['fichero'],malla=OLD['malla'],malla_generada_con_mundo=OLD['malla_generada_con_mundo'],malla_corresponde_a_este_mundo=False,malla_sin_regenerar=True,navegacion='IA aplazada hasta el final del mapa',mapa=sha(p),fichero=p.name,mundo=wr['wrp'],terreno=wr,archivos=files,pbo=tabla,config=sha(CFG/'config.bin'),plantillas=sha(Z/'config/config.cpp'),bytes=p.stat().st_size,zip_releido=True,probado_en_servidor=False,probado_en_cliente=False)
 save(root/(NOMBRE+'.json'),met)
 print('paquete',met['mapa'],round(time.monotonic()-t0,1),flush=True)
if __name__=='__main__':hacer(*(Z/p for p in sys.argv[1:]))
