from entrega import *
def chunks(f,n):
 while n:
  b=f.read(min(n,4<<20));assert b;n-=len(b);yield b
def mundo(root):
 inps=read(root/'inspeccion.json')
 db={row['modelo'][len(world)+1:]:row for row in inps.values()}
 original=src[2];dest=root/original.name
 assert len(db)==len(inps) and len(inps) in (40,41)
 masks=read(root/'capas.json') if (root/'capas.json').exists()else {}
 assert not (set(masks)&set(db))
 db.update(masks)
 assert sha(original)==m0['archivos'][original.name]
 def table(f):
  f.seek(0,2);size=f.tell();f.seek(0)
  h,t,p=pbo_table(f,size)
  assert len(t)==16212 and p['prefix'].replace(chr(92),'/')==world
  assert set(db)<=set(t)
  for n,a in t.items():assert a.name==n
  return h,t,p
 with original.open('rb') as f:
  head,t,p=table(f)
  for n in db:
   e=t[n];s=(root/'native/output'/Path(n).name).stat().st_size
   if e.original:struct.pack_into('<I',head,e.fields+4,s)
   struct.pack_into('<I',head,e.fields+16,s)
  old=hashlib.sha1();fresh=hashlib.sha1()
  f.seek(0);old.update(f.read(len(head)))
  with dest.open('xb') as w:
   w.write(head);fresh.update(head)
   for n,e in t.items():
    assert f.tell()==e.offset
    if n in db:
     x=f.read(e.size);y=(root/'native/output'/Path(n).name).read_bytes()
     assert code(x)==db[n]['antes'] and code(y)==db[n]['despues'] and x!=y
     old.update(x);w.write(y);fresh.update(y)
    else:
     for b in chunks(f,e.size):old.update(b);w.write(b);fresh.update(b)
   w.write(b'\0'+fresh.digest())
   assert f.read()==b'\0'+old.digest()
 left=hashlib.sha256();a={};b={}
 with dest.open('rb')as f, original.open('rb')as g:
  h,u,v=table(f);assert h==head and list(t)==list(u) and p==v
  f.seek(len(h));g.seek(len(h));hd=hashlib.sha1(h)
  for n,e in u.items():
   assert e.offset==f.tell() and t[n].offset==g.tell()
   if n in db:
    x=g.read(t[n].size);y=f.read(e.size);hd.update(y)
    a[n]=code(x);b[n]=code(y)
    assert db[n]['antes']==a[n] and db[n]['despues']==b[n];continue
   assert e.size==t[n].size
   now=hashlib.sha256()
   for q in chunks(f,e.size):
    assert q==g.read(len(q));left.update(q);now.update(q);hd.update(q)
   if n.endswith('.wrp'):assert now.hexdigest()==m0['mundo']
   if n.endswith('.nm'):assert now.hexdigest()==m0['malla']
  assert f.read()==b'\0'+hd.digest()
 receipt=dict(namespace=world,padre=sha(original),ahora=sha(dest),antes=a,modelos=b,conservados=len(t)-len(a),resto=left.hexdigest(),cabecera=code(h))
 if masks:
  receipt['capas']={n:dict(antes=a.pop(n),despues=b.pop(n))for n in masks}
  assert receipt['capas']==masks
 save(root/'comparacion.json',receipt)
 print('Mundo releido',receipt['ahora'],len(a),len(t)-len(a),flush=True)
def join(root,canal,apoyos):
 base='@BalticPondShore/Addons/'
 name='Baltic-Ribera'
 dst=root/(name+'.zip')
 if not (apoyos/'comparacion.json').exists():mundo(apoyos)
 if not (root/'comparacion.json').exists():
  new,receipt=water(root)
  with (root/src[0].name).open('xb')as fp:fp.write(new)
  save(root/'comparacion.json',receipt)
 pins={};pbo={};check={}
 with zipfile.ZipFile(dst,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as w:
  for path,dir0 in zip(src,[root,canal,apoyos]):
   r=read(dir0/'comparacion.json');n=path.name;data=dir0/n
   assert sha(data)==r['ahora'] and r['padre']==m0['archivos'][n]
   pins[n]=r['ahora'];pbo[n]=r
   info=read(dir0/'inspeccion.json');assert not (set(check)&set(info)) and len(info)==len(r['modelos'])
   check.update(info)
   entry=zipfile.ZipInfo(base+n,(2026,12,15,15,0,0));entry.compress_type=zipfile.ZIP_DEFLATED;entry._compresslevel=5
   with w.open(entry,'w')as buf,data.open('rb') as f:shutil.copyfileobj(f,buf,4<<20)
   print('PBO',n,len(info),flush=True)
 with zipfile.ZipFile(dst)as z:
  assert z.namelist()==[base+n for n in pins]
  for n,pin in pins.items():
   with z.open(base+n)as f:assert hashlib.file_digest(f,'sha256').hexdigest()==pin
 meta=dict(unidad=m0['unidad'],fecha='2026-12-15',estado='Ribera. Comprobados los PBO y las capas físicas. Las visitas se documentan aparte.',fichero=dst.name,padre=m0['mapa'],mapa=sha(dst),bytes=dst.stat().st_size,archivos=pins,zip_releido=True,probado_en_cliente=False,probado_en_servidor=False)
 for k in ('mundo','malla','malla_generada_con_mundo','malla_corresponde_a_este_mundo','navegacion'):meta[k]=copy.deepcopy(m0[k])
 meta['pbo']=pbo;meta['modelos_leidos']=check;meta['pruebas_heredadas_de_cauce']=m0['pruebas']
 assert meta['malla_corresponde_a_este_mundo']
 save(root/(name+'.json'),meta);print(meta['mapa'],dst.stat().st_size,len(check),flush=True)
if __name__=='__main__':join(*(P/k for k in sys.argv[1:]))
