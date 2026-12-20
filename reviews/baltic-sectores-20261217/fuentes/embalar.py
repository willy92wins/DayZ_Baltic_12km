if __name__=='__main__':
 from origen_pbo_local import disponible,real,ruta_activa
 espejo=disponible()
from ahorro import *
if __name__=='__main__':D=real
else:espejo=False
from dataclasses import dataclass
import copy
@dataclass
class Cambio:
 fuente:object
 largo:int
 padre:str
 final:str
def nombre_zip(src):
 return '@BalticPondShore/Addons/'+src.name
def archivo(k):
 a=zipfile.ZipInfo(k,(2026,12,17,0,0,0));a.compress_type=zipfile.ZIP_DEFLATED;a._compresslevel=5
 return a
def pedazos(f,n):
 while n:
  cnt=min(n,4<<20);b=f.read(cnt);assert len(b)==cnt
  yield b;n-=cnt
def intervenciones(root,piel):
 wrp=read(root/'wrp.json')
 cuerpo=root/WRP.name
 assert A['mundo']==wrp['base'] and sha(cuerpo)==wrp['wrp']
 items={world+'/'+WRP.name:Cambio(cuerpo,cuerpo.stat().st_size,A['mundo'],wrp['wrp'])}
 cubiertos={};cauces=None
 lote=['embarque2','paso2','pasosVia1']
 if (root/'acabado.json').exists():
  via=read(root/'acabado.json')['via']
  revisados=read(D/via/'obra.json')['objetos']
  conserva={k:v['actual']for nombre in lote for k,v in read(D/nombre/'obra.json')['objetos'].items()}
  assert len(conserva)==10 and all(revisados[n]['anterior_visual']==q for n,q in conserva.items())
  assert all(q['coincidencia']for q in revisados.values())
  lote=[via]
  caminos_act=read(root/'acabado.json').get('viales')
  if caminos_act:
   x=read(D/caminos_act/'obra.json')
   assert x['totales']['alas']==384 and all(z['coincidencia']for z in x['objetos'].values())
   lote.append(caminos_act)
  cauces=read(root/'acabado.json').get('cauces')
  if cauces:
   arroyos=read(D/cauces/'obra.json')['objetos']
   cubiertos={n:v for n,v in arroyos.items() if n in revisados}
   assert len(arroyos)==21 and set(cubiertos)==set(read(D/'paso2/obra.json')['objetos'])
   assert all(v['coincidencia'] for v in arroyos.values())
   for n,v in cubiertos.items():
    assert revisados[n]['actual']==v['via2'] and revisados[n]['anterior']==v['anterior']
   lote.append(cauces)
  extension=read(root/'acabado.json').get('pliussa')
  if extension:
   avances=read(D/extension/'obra.json')['objetos']
   assert set(m['id']for m in avances.values())==set(range(16826298,16826306)) and all(m['coincidencia']for m in avances.values())
   lote.append(extension)
 if (root/'ribera.json').exists():lote.append(read(root/'ribera.json')['carpeta'])
 for fuente in lote:
  p=ruta_activa(fuente) if espejo else D/fuente;usado=read(p/'obra.json')['objetos']
  for n,m in usado.items():
   if n in cubiertos and fuente==via:continue
   r=m['ruta'];fd=p/'native/output'/n
   assert r not in items and Path(r).name==n and r in ns and r.endswith('.p3d')
   assert m['actual']==sha(fd)and code(recurso(r))==m['anterior']!=m['actual']
   items[r]=Cambio(fd,fd.stat().st_size,m['anterior'],m['actual'])
 assert len(items)==1+sum(len(read(D/a/'obra.json')['objetos'])for a in lote)-len(cubiertos)
 if cauces:
  proyecto=D/cauces;pares=read(proyecto/'texturas.json')['archivos']
  tipos=('.rvmat','_mask.paa','_mc.paa') if read(proyecto/'texturas.json').get('tinte')else ('.rvmat','_mask.paa')
  assert set(pares)=={world+'/streams/data/surpaso'+n+ext for n in ('13','14')for ext in tipos}
  for n,pin in pares.items():
   fd=proyecto/'project'/n
   assert n not in items and sha(fd)==pin
   items[n]=Cambio(fd,fd.stat().st_size,None,pin)
 if cauces and extension:
  propio=D/extension
  material=read(propio/'matiz.json');n=material['ruta']
  assert n==world+'/streams/data/surpaso14_mc.paa' and items[n].final==material['antes']
  fd=propio/'project'/n
  assert sha(fd)==material['despues']
  items[n]=Cambio(fd,fd.stat().st_size,None,material['despues'])
  art=read(propio/'texturas.json')['archivos']
  assert set(art)=={world+'/streams/data/pliussa_alto'+s for s in ('.rvmat','_mask.paa','_mc.paa')}
  for n,pin in art.items():
   fd=propio/'project'/n
   assert n not in items and sha(fd)==pin
   items[n]=Cambio(fd,fd.stat().st_size,None,pin)
 dir0=D/piel;datos=read(dir0/'texturas.json');assert sha(dir0/'piel.zip')==datos['archivo']
 tabla=read(dir0/'piezas.json')
 with zipfile.ZipFile(dir0/'piel.zip')as f:
  assert set(f.namelist())==set(tabla) and len(tabla)==len(f.namelist())
  for n,v in tabla.items():
   assert n.startswith(world+'/data/layers/')and n.endswith('.paa') and n not in items
   raw=f.read(n);assert v['resultado']==code(raw) and len(raw)==v['bytes']and v['base']!=v['resultado']
   items[n]=Cambio(raw,v['bytes'],v['base'],v['resultado'])
 if (root/'ribera.json').exists():
  proyecto=D/read(root/'ribera.json')['carpeta']
  if (proyecto/'mezcla.json').exists():
   pares=read(proyecto/'mezcla.json')['archivos']
   assert set(pares)=={world+'/streams/data/sababrava_mask.paa',world+'/streams/data/sababrava.rvmat'}
   if (proyecto/'texturas.json').exists():
    p=read(proyecto/'texturas.json')['archivos']
    assert all(p[k]==v for k,v in pares.items())and set(p)-set(pares)=={world+'/streams/data/sababrava_espuma_ca.paa'}
    assert p==read(proyecto/'obra.json')['acabado']['archivos']
    pares=p
   for n,pin in pares.items():
    fd=proyecto/'project'/n
    assert n not in items and sha(fd)==pin
    items[n]=Cambio(fd,fd.stat().st_size,None,pin)
 eq=read(D/'equivalentes.json')
 assert len(eq['retirados'])==wrp['suelo']['retirados'] and len(eq['canonicos'])==wrp['suelo']['despues']
 return items,eq['retirados']
def extras(items,pref):
 return {k[len(pref)+1:]:v for k,v in sorted(items.items())if v.padre is None and k.startswith(pref+'/')}
def header(pref,hd,t,props,items,ret):
 # Mantener cada cabecera original salvo colisiones de contenido demostradas y longitud de recursos editados.
 h=bytearray();largo=21;prev=0;lista=[]
 for n,e in t.items():
  k=pref+'/'+n;part=bytearray(hd[prev:e.fields+20])
  assert part[-21:]==hd[e.fields-1:e.fields+20]and part[-21]==0
  if not prev:assert k not in ret
  prev=e.fields+20
  if k in ret:continue
  if k in items:
   size=items[k].largo
   if e.original:struct.pack_into('<I',part,len(part)-16,size)
   struct.pack_into('<I',part,len(part)-4,size)
  else:size=e.size
  h+=part;largo+=size;lista.append(n)
 for n,u in extras(items,pref).items():
  assert n not in t and n.startswith('streams/data/')and u.largo>0
  h+=n.encode('ascii')+b'\0'+struct.pack('<5I',0,0,0,0,u.largo)
  lista.append(n);largo+=u.largo
 h+=hd[prev:]
 largo+=len(h)
 hdr,tab,cfg=pbo_table(io.BytesIO(h),largo);assert hdr==h and list(tab)==lista and cfg==props
 return h,tab,largo
def retocar(s,pref,tab,items,ret,writer):
 enviados=set()
 for n,e in tab.items():
  k=pref+'/'+n;assert s.tell()==e.offset
  if k in ret or k in items:
   b=s.read(e.size);assert len(b)==e.size
   if k in ret:
    assert code(b)==ret[k]['sha256']and len(b)==ret[k]['bytes']and ret[k]['igual']not in ret
    continue
   obj=items[k];assert code(b)==obj.padre
   if isinstance(obj.fuente,bytes):writer(obj.fuente)
   else:
    with obj.fuente.open('rb') as f:
     for block in pedazos(f,obj.largo):writer(block)
   enviados.add(k)
  else:
   for b in pedazos(s,e.size):writer(b)
 for n,u in extras(items,pref).items():
  b=u.fuente.read_bytes();assert code(b)==u.final and len(b)==u.largo
  writer(b);enviados.add(pref+'/'+n)
 return enviados
def exportar(dest,items,ret):
 activos=set()
 with zipfile.ZipFile(dest,'x') as out:
  for pref,src,hd,t,props in origenes_pbo():
   assert A['archivos'][src.name]==sha(src)
   h,tab,largo=header(pref,hd,t,props,items,ret)
   print('PBO',src.name,largo,len(tab),flush=True)
   with src.open('rb')as a,out.open(archivo(nombre_zip(src)),'w')as b:
    assert a.read(len(hd))==hd
    b.write(h);dig=hashlib.sha1(h)
    def escribir(payload):
     dig.update(payload);b.write(payload)
    activos.update(retocar(a,pref,t,items,ret,escribir))
    assert len(a.read())==21
    b.write(b'\0'+dig.digest())
 assert activos==set(items)
def relectura(dest,items,ret):
 comprobados=set();bajas=set();pines={};pruebas={};nav=False;copias={n:[]for n in {v['igual']for v in ret.values()}}
 for ant,row in ret.items():copias[row['igual']].append(ant)
 with zipfile.ZipFile(dest)as z:
  assert z.namelist()==[nombre_zip(a)for k,a,h,t,p in origenes_pbo()]
  for pref,src,hd,t,props in origenes_pbo():
   name=nombre_zip(src);total=z.getinfo(name).file_size
   print('Comparando',name,total,flush=True)
   with z.open(name)as f,src.open('rb')as orig:
    h,tab,p=pbo_table(f,total)
    assert p==props and list(tab)==[n for n in t if pref+'/'+n not in ret]+list(extras(items,pref))
    ant=hashlib.sha1(hd);pin=hashlib.sha256(h);suma=hashlib.sha1(h)
    assert orig.read(len(hd))==hd
    intactos=0;ajustes={};ahorro=0
    for n,e in t.items():
     k=pref+'/'+n;assert orig.tell()==e.offset
     if k in ret:
      a=orig.read(e.size);ant.update(a);assert code(a)==ret[k]['sha256'] and k not in items
      bajas.add(k);ahorro+=len(a);continue
     u=tab[n];assert f.tell()==u.offset
     if k in items:
      q=hashlib.sha256()
      for b in pedazos(orig,e.size):q.update(b);ant.update(b)
      assert q.hexdigest()==items[k].padre
     q=hashlib.sha256()
     for b in pedazos(f,u.size):
      q.update(b);pin.update(b);suma.update(b)
      if k not in items:
       assert u.size==e.size and b==orig.read(len(b))
       ant.update(b)
     dig=q.hexdigest()
     if k in items:
      assert dig==items[k].final;ajustes[n]=dig;comprobados.add(k)
     else:intactos+=1
     if k in copias:
      assert all(ret[a]['sha256']==dig for a in copias[k]);del copias[k]
     if n=='navmesh/baltic_trial.nm':
      assert dig==A['malla'];nav=True
    agregados=extras(items,pref)
    for n,u in agregados.items():
     x=tab[n];assert f.tell()==x.offset and x.size==u.largo
     b=f.read(x.size);assert code(b)==u.final and len(b)==x.size
     pin.update(b);suma.update(b);comprobados.add(pref+'/'+n);ajustes[n]=u.final
    assert orig.read()==b'\0'+ant.digest()
    final=f.read();assert final==b'\0'+suma.digest();pin.update(final)
    pines[src.name]=pin.hexdigest()
    pruebas[src.name]=dict(namespace=pref,antes=A['archivos'][src.name],ahora=pin.hexdigest(),cabecera=code(h),conservados=intactos,modificados=len(ajustes)-len(agregados),agregados=list(agregados),alias_retirados=len(t)-len(tab)+len(agregados),bytes_alias=ahorro,bytes=total,recursos=ajustes)
    if not ajustes and not ahorro:assert pin.hexdigest()==A['archivos'][src.name]
 assert set(items)==comprobados and set(ret)==bajas and nav and not copias
 return pines,pruebas
def construir(root,piel='piel1'):
 assert sha(H)==A['mapa']and shutil.disk_usage(D).free>3<<30
 dst=root/(pack+'.zip');items,ret=intervenciones(root,piel)
 if not dst.exists():exportar(dst,items,ret)
 pines,pruebas=relectura(dst,items,ret)
 terr=read(root/'wrp.json')
 dato={k:copy.deepcopy(A[k])for k in ('unidad','malla','malla_generada_con_mundo','malla_corresponde_a_este_mundo','malla_sin_regenerar','navegacion')}
 dato.update(fecha='2026-12-17',estado='Baltic por sectores · revisión privada · malla pendiente',fichero=dst.name,mundo=terr['wrp'],terreno=terr,paquete_origen=A['fichero'],padre=A['mapa'],mapa=sha(dst),bytes=dst.stat().st_size,archivos=pines,pbo=pruebas,
  zip_releido=True,probado_en_cliente=False,probado_en_servidor=False,capas=read(D/piel/'texturas.json')['estado'])
 assert dato['malla_sin_regenerar'] and not dato['malla_corresponde_a_este_mundo']
 save(dst.with_suffix('.json'),dato)
 print(dato['mapa'],dato['bytes'],pines,len(ret),len(items),flush=True)
if __name__=='__main__':construir(D/sys.argv[1],*sys.argv[2:])
