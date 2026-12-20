from copia_original import *
import zlib,struct,hashlib
def hash_nm(f):
 h=hashlib.sha256()
 with f.open('rb') as fi:
  while q:=fi.read(4<<20):h.update(q)
 return h.hexdigest()
t=load(e/'contraste_parciales_E.json')
verify={}
for name,reg in t.items():
 q=a/'build-archive-20261127'/name
 assert reg['parcial']==name and reg['zip']==False and reg['links']==1
 s=regular(q)
 assert s.st_size==reg['longitud'] and s.st_mtime_ns==reg['mt']
 h=hashlib.sha256();vinc=[]
 if not reg['estable']:
  missing=reg['sin_original']
  assert len(missing)==reg['copia']['files']-reg['files']==12 and reg['enlaces']==reg['copia']['reparse']and reg['nuevo']==reg['copia']['newest']
  assert sum(m['bytes']for m in missing.values())==reg['copia']['bytes']-reg['bytes']
  assert all(n.endswith('/navmesh/baltic_trial.nm')and m['modo']==8 and m['bytes']==439493936 and m['terminado'] for n,m in missing.items())
  with q.open('rb')as f:
   for n,m in missing.items():
    f.seek(m['datos'])
    emp=zlib.decompressobj(-15);digest=hashlib.sha256();pad=m['comprimidos'];size=crc=0
    while pad:
     u=f.read(min(1<<20,pad))
     if not u:raise ValueError(n)
     pad-=len(u)
     plain=emp.decompress(u)
     size+=len(plain);crc=zlib.crc32(plain,crc);digest.update(plain)
    assert emp.eof and not emp.unused_data and not emp.unconsumed_tail and size==m['bytes']and crc==m['crc']
    vinc.append(digest.hexdigest())
  assert len(set(vinc))==1
  src=a/'checkpoint-v29-2026-10-02/workspace/tb/regional_road_network_v29/navmesh/baltic_regional_tile12p5_v1.nm'
  assert regular(src).st_size==439493936 and hash_nm(src)==vinc[0]
  reg['repuesto']=dict(archivo=src.as_posix(),sha256=vinc[0],copias=len(vinc))
  print('Malla histórica',vinc[0][:12],len(vinc),'copias con original presente',flush=True)
 reg['apto']=reg['estable']or 'repuesto'in reg
 reg['id']=str(s.st_ino)
 assert regular(q).st_mtime_ns==s.st_mtime_ns
 verify[name]=reg
save(e/'recuperacion_incompletos.json',verify)
print('Cobertura',len(verify),sum(r['longitud'] for r in verify.values()),flush=True)
