"""Reempaquetado privado. El ZIP de partida sirve de referencia de lectura, nunca se sustituye."""
from territorio import *
from anclas import PAQUETE
from calzada import CARPETA
PBO='narva_trial.pbo'
NOMBRE='Baltic-Poblacion'
NAV='navmesh/baltic_trial.nm'
MAP='baltic_trial.wrp'
RUTA='@BalticPondShore/Addons/'
def tabla(data):
 assert data[-21:]==b'\0'+hashlib.sha1(memoryview(data)[:-21]).digest()
 return pbo_table(io.BytesIO(data[:4<<20]),len(data))
def detalle(data,table,key):
 e=table[key]
 return memoryview(data)[e.offset:e.offset+e.size]
def entradas(root,fp):
 world=read(root/'wrp.json')
 mapa=(root/'final'/MAP).read_bytes()
 assert code(mapa)==world['wrp']and len(mapa)==world['bytes']
 repo={MAP:(mapa,PINW)}
 r=TALLER/fp
 lista=read(r/'resultado.json')
 with zipfile.ZipFile(r/'uso.zip')as f:
  assert sorted(lista)==sorted(f.namelist())
  for n,o in lista.items():
   assert n.startswith('data/layers/')and n.endswith('.paa')
   b=f.read(n)
   assert code(b)==o['nuevo']and len(b)==o['bytes']and o['antes']!=o['nuevo']
   repo[n]=(b,o['antes'])
 add={}
 for c in read(root/'entrada_sector.json')['nuevos']:
  if c['uso']=='rodadura':
   b=(TALLER/CARPETA/'native/output'/c['nombre']).read_bytes()
   n='locales/'+c['nombre']
   assert c['path']==WORLD+'/'+n and code(b)==c['sha']and n not in add
   add[n]=b
  else:assert c['path'].startswith('dz/')and sha(DZ.parent/c['path'])==c['sha']
 return world,repo,add,lista
def cambio(body,repo,add):
 assert code(body)==BASE['archivos'][PBO]
 hd,t,attrs=tabla(body)
 assert attrs['prefix'].replace('\\','/').lower()==WORLD
 assert set(repo)<=set(t)and not set(add)&set(t)
 assert hd[-21:]==bytes(21)and code(detalle(body,t,NAV))==BASE['malla']
 cab=bytearray(hd[:-21])
 for n,(b,c)in repo.items():
  u=t[n]
  assert code(detalle(body,t,n))==c!=code(b)
  if u.original:
   assert u.original==u.size
   struct.pack_into('<I',cab,u.fields+4,len(b))
  struct.pack_into('<I',cab,u.fields+16,len(b))
 for n,b in add.items():
  assert re.fullmatch(r'locales/f\d+_\d+\.p3d',n)and b[:4]==b'ODOL'
  cab+=n.replace('/','\\').encode('ascii')+b'\0'+struct.pack('<5I',0,0,0,0,len(b))
 cab+=bytes(21)
 buf=bytearray(cab)
 for n,e in t.items():buf.extend(repo[n][0]if n in repo else detalle(body,t,n))
 for b in add.values():buf.extend(b)
 buf.extend(b'\0'+hashlib.sha1(buf).digest())
 h1,t1,p1=tabla(buf)
 assert h1==cab and list(t1)==list(t)+list(add)and p1==attrs
 rs={}
 for n,u in t1.items():
  q=detalle(buf,t1,n)
  if n in add:assert q==add[n]
  elif n in repo:assert q==repo[n][0]
  else:
   assert q==detalle(body,t,n)
   f=t[n].fields
   assert f==u.fields and hd[f:f+20]==h1[f:f+20]
   continue
  rs[n]=code(q)
 assert code(detalle(buf,t1,NAV))==BASE['malla']
 info=dict(antes=BASE['archivos'][PBO],ahora=code(buf),cabecera=code(h1),namespace=WORLD,conservados=len(t)-len(repo),modificados=len(repo),agregados=list(add),recursos=rs,bytes=len(buf))
 return buf,info
def auditar(path,files):
 with zipfile.ZipFile(path) as z:
  assert sorted(z.namelist())==sorted(RUTA+k for k in files)
  for n,v in files.items():
   with z.open(RUTA+n)as f:
    hh=hashlib.sha256()
    while p:=f.read(4<<20):hh.update(p)
    assert hh.hexdigest()==v,n
 return sha(path)
def hacer(root,fp='revestir'):
 t0=time.monotonic()
 world,repo,add,paas=entradas(root,fp)
 tabla_pbo={};files={};path=root/(NOMBRE+'.zip')
 if not path.exists():
  print('Empaquetando',root,len(repo),len(add),flush=True)
  with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
   for n,h in BASE['archivos'].items():
    raw=(PAQUETE/n).read_bytes()
    assert code(raw)==h
    if n==PBO:
     raw,tabla_pbo[n]=cambio(raw,repo,add)
     files[n]=tabla_pbo[n]['ahora']
    else:
     hd,t,a=tabla(raw)
     tabla_pbo[n]=dict(namespace=a['prefix'].replace('\\','/').lower(),antes=h,ahora=h,cabecera=code(hd),conservados=len(t),modificados=0,agregados=[],recursos={},bytes=len(raw))
     files[n]=h
    print(n,len(raw),files[n],round(time.monotonic()-t0,1),flush=True)
    entry=zipfile.ZipInfo(RUTA+n,(2026,12,17,0,0,0))
    entry.compress_type=zipfile.ZIP_DEFLATED
    with z.open(entry,'w')as f:
     for pos in range(0,len(raw),4<<20):f.write(memoryview(raw)[pos:pos+(4<<20)])
    del raw
  save(root/'pbo.json',dict(archivos=files,pbo=tabla_pbo))
 else:
  recibido=read(root/'pbo.json')
  files=recibido['archivos'];tabla_pbo=recibido['pbo']
  assert tabla_pbo[PBO]['recursos']=={**{k:code(d[0])for k,d in repo.items()},**{k:code(d)for k,d in add.items()}}
 print('ZIP cerrado, releyendo',path.stat().st_size,flush=True)
 huella=auditar(path,files)
 met=dict(unidad=NOMBRE,fecha='2026-12-18',estado='candidato privado de poblamiento',padre=PIN,paquete_origen='Baltic-Sectores.zip',malla=BASE['malla'],malla_generada_con_mundo=BASE['malla_generada_con_mundo'],malla_corresponde_a_este_mundo=False,malla_sin_regenerar=True,navegacion='IA aplazada hasta el final del mapa',mapa=huella,fichero=path.name,mundo=world['wrp'],terreno=world,archivos=files,pbo=tabla_pbo,bytes=path.stat().st_size,zip_releido=True,probado_en_servidor=False,probado_en_cliente=False,capas=paas)
 save(root/(NOMBRE+'.json'),met)
 print('Mapa',huella,'en',round(time.monotonic()-t0,1),flush=True)
 return met
if __name__=='__main__':hacer(TALLER/sys.argv[1],*sys.argv[2:])
