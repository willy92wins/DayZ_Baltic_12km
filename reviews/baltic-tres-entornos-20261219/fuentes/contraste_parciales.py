from copia_original import *
import struct,hashlib
# ZIP de un compresor interrumpido. Compara los encabezados completos con los originales locales sin extraer archivos.
def entradas(f):
 seen=0;limit=f.seek(0,2);f.seek(0,0)
 while f.tell()+30<limit:
  header=f.tell()
  sig,ver,flag,typ,t,d,crc,c0,u0,n,e=struct.unpack('<I5H3I2H',f.read(30))
  if sig!=0x04034b50:break
  assert flag in (0,2048)and typ in(0,8)
  path=f.read(n).decode('utf-8'if flag else 'cp437')
  info=f.read(e)
  if u0==0xffffffff:
   ext,l,u0,c0=struct.unpack_from('<HHQQ',info)
   assert ext==1 and l>=16
  pos=f.tell()
  if not path.endswith('/'):
   yield path,dict(inicio=header,datos=pos,comprimidos=c0,bytes=u0,crc=crc,modo=typ,terminado=pos+c0<=limit and c0>0)
  if c0+pos>limit:break
  f.seek(pos+c0)
def existentes(folder):
 known={}
 dirs=[folder]
 while dirs:
  p=dirs.pop()
  for f in os.scandir(p):
   q=f.stat(follow_symlinks=False)
   if q.st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT:continue
   if f.is_dir(follow_symlinks=False):dirs.append(Path(f.path));continue
   if f.is_file(follow_symlinks=False):known[os.path.relpath(f.path,folder).replace('\\','/')]=q.st_size
 return known
def medir():
 d=a/'build-archive-20261127';tar=load(e/'origenes_incompletos.json')
 assert valid(d)and valid(b)
 for n,r in tar.items():
  if r['estable']:continue
  p=d/n;q0=regular(p);folder=Path(r['original'])
  assert valid(folder)and folder.is_relative_to(b)and folder==Path(r['copia']['path'])
  assert r['longitud']==q0.st_size and r['mt']==q0.st_mtime_ns and r['links']==1
  known=existentes(folder)
  print('origen',len(known),sum(known.values()),flush=True)
  faltan={};c=0;used=0;tail=None;incompletas=0
  with p.open('rb',buffering=2097152)as f:
   for name,row in entradas(f):
    if not row['terminado']:incompletas+=1
    if name not in known or (row['terminado']and known[name]!=row['bytes']):faltan[name]=row
    tail=name;c+=1;used+=row['bytes']
  r.update(cabeceras=c,presentes=len(known),cabeceras_sin_cierre=incompletas,ultimo=tail,bytesDeclarados=used,sin_original=faltan)
  print('entradas',c,used,'faltan',len(faltan),sum(o['bytes']for o in faltan.values()),'candidatas',list(faltan)[:6],flush=True)
 save(e/'contraste_parciales_E.json',tar)
if __name__=='__main__':medir()
