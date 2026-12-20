from base import *
import copy
stage=D/'W'
folio='Baltic-Margenes'
ruta=world+'/baltic_trial.wrp'
def medida():
 return sum({(f.stat().st_dev,f.stat().st_ino):f.stat().st_size for f in D.rglob('*')if f.is_file()}.values())
def espacio(extra):
 assert medida()+extra<8*2**30 and shutil.disk_usage(D).free>extra+8*2**30
def archivo(n):
 a=zipfile.ZipInfo(n,(2026,12,17,0,0,0));a.compress_type=zipfile.ZIP_DEFLATED;a._compresslevel=4
 return a
def cambios(p):
 colores=read(p/'borde.json');asiento=read(stage/'asiento.json');te=read(p/'terreno.json')
 assert A['mundo']==asiento['base'] and A['mapa']==te['entrada'] and colores['ruta']==mask
 fixes={ruta:stage/'baltic_trial.wrp',mask:p/'proyecto'/mask}
 assert code(data(mask))==colores['base'] and sha(fixes[mask])==colores['resultado']
 assert sha(fixes[ruta])==asiento['actual'] and len(asiento['ajustes'])==2
 assert len(te['capas'])>=7
 for n,b in te['capas'].items():
  assert n.startswith(world+'/data/layers/m_')and n.endswith('_lca.paa')
  assert code(data(n))==b['original']
  dst=fixes[n]=p/'proyecto'/n
  assert sha(dst)==b['resultado'] and b['resultado']!=b['original']
 return fixes
def preparar(pack,ns):
 src,h,tab,props=tables()[ns];head=bytearray(h);prefix=ns+'/'
 for n,b in pack.items():
  if not n.startswith(prefix):continue
  name=n[len(prefix):];y=tab[name]
  if y.original:struct.pack_into('<I',head,y.fields+4,b.stat().st_size)
  struct.pack_into('<I',head,y.fields+16,b.stat().st_size)
 largo=len(h)+21+sum(pack[prefix+k].stat().st_size if prefix+k in pack else t.size for k,t in tab.items())
 assert abs(largo-src.stat().st_size)<32<<20
 hh,check,cfg=pbo_table(io.BytesIO(head),largo);assert hh==head and list(check)==list(tab) and cfg==props
 return head,largo
def piezas(f,n):
 while n:
  cnt=min(n,4<<20);b=f.read(cnt);assert len(b)==cnt
  yield b;n-=cnt
def envio(dst,pack):
 assert sha(H)==A['mapa']
 espacio(755<<20)
 with zipfile.ZipFile(dst,'x')as zip0:
  for ns,(f,h,t,props) in tables().items():
   head,largo=preparar(pack,ns)
   assert sha(f)==A['archivos'][f.name]
   with f.open('rb') as s,zip0.open(archivo('@BalticPondShore/Addons/'+f.name),'w')as writer:
    if not any(n.startswith(ns+'/')for n in pack):shutil.copyfileobj(s,writer,4<<20);continue
    assert s.read(len(h))==h
    newhash=hashlib.sha1(head);oldhash=hashlib.sha1(h)
    writer.write(head)
    def write(b):
     newhash.update(b);writer.write(b)
    for n,e in t.items():
     path=ns+'/'+n;assert s.tell()==e.offset
     for b in piezas(s,e.size):
      oldhash.update(b)
      if path not in pack:write(b)
     if path in pack:
      with pack[path].open('rb')as inp:
       for b in piezas(inp,pack[path].stat().st_size):write(b)
    assert s.read()==b'\0'+oldhash.digest()
    writer.write(b'\0'+newhash.digest())
def verificar(dst,pack):
 pins={};control={};seen=set()
 with zipfile.ZipFile(dst)as arch:
  assert arch.namelist()==['@BalticPondShore/Addons/'+a[0].name for a in tables().values()]
  for ns,(f,h,t,props)in tables().items():
   head,largo=preparar(pack,ns)
   ansi='@BalticPondShore/Addons/'+f.name
   with arch.open(ansi)as z,f.open('rb')as ref:
    delta={};prev={}
    if any(n.startswith(ns+'/')for n in pack):
     assert arch.getinfo(ansi).file_size==largo
     title=z.read(len(h));hdr,tabla,cfg=pbo_table(io.BytesIO(title),largo)
     assert hdr==head and props==cfg and list(tabla)==list(t)
     pin=hashlib.sha256(title);trailer=hashlib.sha1(title)
     ref.seek(len(h))
     nav=False
     for name,e in tabla.items():
      path=ns+'/'+name;orig=t[name]
      assert z.tell()==e.offset and ref.tell()==orig.offset
      v=hashlib.sha256()
      for b in piezas(z,e.size):
       pin.update(b);trailer.update(b);v.update(b)
       if path not in pack:assert b==ref.read(len(b)),name
      if path in pack:
       base=hashlib.sha256()
       for rb in piezas(ref,orig.size):base.update(rb)
       prev[name]=base.hexdigest();delta[name]=v.hexdigest()
       assert prev[name]!=delta[name]==sha(pack[path]);seen.add(path)
      if name=='navmesh/baltic_trial.nm':
       assert v.hexdigest()==A['malla'];nav=True
     end=z.read();assert end==b'\0'+trailer.digest() and (nav or ns!=world)
     pin.update(end)
     pins[f.name]=pin.hexdigest()
    else:
     pins[f.name]=hashlib.file_digest(z,'sha256').hexdigest()
     assert pins[f.name]==A['archivos'][f.name]
    control[f.name]=dict(namespace=ns,padre=A['archivos'][f.name],ahora=pins[f.name],antes=prev,modelos=delta,nuevos=[],conservados=len(t)-len(delta),cabecera=code(head))
 assert seen==set(pack)
 return pins,control
def paquete(folder=stage,src=stage/'v2'):
 dst=folder/(folio+'.zip')
 pack=cambios(src)
 if folder!=stage:
  catalogo=read(folder/'piezas.json')
  cambios_reales=read(folder/'margenes.json')
  assert all(t['cambios_orilla']==0 for t in cambios_reales.values())
  for n,a in catalogo.items():
   i=int(n);key=model(i)
   assert key==a['modelo']==hcat[i]['modelo'] and a['antes']==hcat[i]['despues']==code(data(key))
   assert a['agua_identica'] and a['caras_previas_conservadas']
   dstmodel=folder/'native/output'/Path(key).name
   assert sha(dstmodel)==a['despues']
   pack[key]=dstmodel
  if not (folder/'baltic_trial.wrp').exists():os.link(stage/'baltic_trial.wrp',folder/'baltic_trial.wrp')
  assert sha(folder/'baltic_trial.wrp')==sha(stage/'baltic_trial.wrp')
 if not dst.exists():envio(dst,pack)
 print('relectura',dst.name,dst.stat().st_size,flush=True)
 pins,cfg=verificar(dst,pack)
 nuevo={k:copy.deepcopy(A[k])for k in ('unidad','malla','malla_generada_con_mundo','malla_corresponde_a_este_mundo','malla_sin_regenerar','navegacion')}
 base=read(stage/'asiento.json')
 terreno={k:A['terreno'][k] for k in ('alturas','objetos','catalogo','ejes','clases')}
 terreno.update(base=A['mundo'],wrp=base['actual'],sin_desplazamientos_horizontales=False,nodos_modificados_en_esta_revision=0,cambio_de_cota=[],asiento=base)
 capa=read(src/'terreno.json')
 bord=read(src/'borde.json')
 nuevo.update(mundo=base['actual'],terreno=terreno,capas=capa['capas'],zonas=capa['detalle'],mezcla=bord,
   fecha='2026-12-17',estado='Márgenes de Baltic. Revisión privada. Malla pendiente.',fichero=dst.name,padre=A['mapa'],mapa=sha(dst),bytes=dst.stat().st_size,archivos=pins,zip_releido=True,
   probado_en_cliente=False,probado_en_servidor=False,pbo=cfg)
 assert nuevo['malla_sin_regenerar'] and not nuevo['malla_corresponde_a_este_mundo']
 if folder!=stage:
  nuevo.update(modelos_leidos=catalogo,margenes=cambios_reales,previa=read(stage/(folio+'.json'))['mapa'])
 save(dst.with_suffix('.json'),nuevo)
 print('ZIP',nuevo['mapa'],pins['narva_trial.pbo'],len(pack),sum(v['conservados']for v in cfg.values()),'conservados','GiB',round(medida()/2**30,3))
if __name__=='__main__':
 if len(sys.argv)==1:paquete()
 else:
  assert sys.argv[1] in ('X','Y','Z','A','B')
  root=D/sys.argv[1];paquete(root,root/'v3')
