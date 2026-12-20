from leer_definitivo import *
U=Path(os.environ['BALTIC_U'])
final=read(O/'Baltic-Paisaje.json')
from package_approach_terrain import copy_bytes
import zipfile
NM='navmesh/baltic_trial.nm'
MAP='baltic_trial.wrp'
def empaquetar(root,mode='previa',malla=None,title='Baltic-Riberas'):
 controls=read(root/'relectura.json')
 metrics=read(U/'resumen.json');assert controls['altura_sha']==metrics['relieve_sha']
 target=root/mode;target.mkdir(exist_ok=False)
 source=A/'relieve03/previa/narva_trial.pbo'
 assert sha(source)==final['archivos'][source.name] and sha(O/'Baltic-Paisaje.zip')==final['mapa']
 change={MAP:root/'certified.wrp'}
 if malla is not None:change[NM]=Path(malla)
 pins={k:sha(p)for k,p in change.items()}
 assert pins[MAP]==controls['wrp']
 out=target/source.name
 with source.open('rb') as f,out.open('xb') as g:
  hdr,table,pr=pbo_table(f,source.stat().st_size)
  assert len(table)==16212 and pr['prefix'].replace(chr(92),'/')==world
  sha0=hashlib.sha1(hdr)
  for k,path in change.items():
   row=table[k]
   if row.original:struct.pack_into('<I',hdr,row.fields+4,path.stat().st_size)
   struct.pack_into('<I',hdr,row.fields+16,path.stat().st_size)
  g.write(hdr);sha1=hashlib.sha1(hdr)
  kept=hashlib.sha256()
  for k,row in table.items():
   assert f.tell()==row.offset
   if k in change:
    item=hashlib.sha256();copy_bytes(f,None,row.size,sha0,item)
    assert item.hexdigest()==final['mundo' if k==MAP else 'malla']
    with change[k].open('rb') as part:copy_bytes(part,g,change[k].stat().st_size,sha1)
   else:copy_bytes(f,g,row.size,sha0,sha1,kept)
  assert f.read(21)==b'\0'+sha0.digest() and not f.read(1);g.write(b'\0'+sha1.digest())
 water=U/'modelos02'/pbos[0].name
 files=[water,pbos[1],out]
 check={f.name:sha(f)for f in files}
 assert check[pbos[1].name]==final['archivos'][pbos[1].name] and sha(water)==read(water.parent/'pbo.json')['ahora']
 package=target/(title+'.zip')
 with zipfile.ZipFile(package,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  for f in files:z.write(f,'@BalticPondShore/Addons/'+f.name)
 print('comprimido',package.stat().st_size)
 with zipfile.ZipFile(package)as z:
  assert z.namelist()==['@BalticPondShore/Addons/'+f.name for f in files]
  for ent in z.infolist():
   pin=hashlib.sha256()
   with z.open(ent)as f:
    name=Path(ent.filename).name
    if name==source.name:
     header,tab,props=pbo_table(f,ent.file_size)
     assert header==hdr and pr==props and list(tab)==list(table)
     pin.update(header);tail=hashlib.sha1(header);equal=hashlib.sha256()
     for k,row in tab.items():
      assert f.tell()==row.offset
      item=hashlib.sha256()
      if k in change:
       copy_bytes(f,None,row.size,tail,pin,item)
       assert item.hexdigest()==pins[k]
      else:
       copy_bytes(f,None,row.size,tail,pin,equal,item)
       if k==NM:assert item.hexdigest()==final['malla']
     assert equal.digest()==kept.digest()
     tag=f.read(21);assert tag==b'\0'+tail.digest();pin.update(tag)
    else:copy_bytes(f,None,ent.file_size,pin)
    assert not f.read(1) and pin.hexdigest()==check[name]
 brief=dict(unidad='BalticTrial',fecha='2026-12-13',estado='Variante privada de relieve. Malla heredada. Pendiente regenerar navegación y ver en DayZ.' if not malla else 'Variante privada de relieve con navegación regenerada.',fichero=package.name,mapa=sha(package),bytes=package.stat().st_size,archivos=check,mundo=pins[MAP],padre=final['mapa'],malla=pins.get(NM,final['malla']),malla_generada_con_mundo=pins[MAP] if malla else final['malla_generada_con_mundo'],malla_corresponde_a_este_mundo=bool(malla),probado_en_cliente=False,probado_en_servidor=False,zip_releido=True,resto_recursos_narva_iguales=len(table)-len(change),contenido_retenido_sha=kept.hexdigest(),controles=controls,medidas=metrics,agua=read(water.parent/'pbo.json'),uniones=read(U/'uniones.json'))
 save(target/(title+'.json'),brief)
 print('verificado',brief['mapa'],brief['mundo'],brief['resto_recursos_narva_iguales'])
if __name__=='__main__':empaquetar(A/sys.argv[1],*sys.argv[2:])
