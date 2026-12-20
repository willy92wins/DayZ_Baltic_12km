"""Reempaquetar el mismo TAR. Releer por miembro y verificar también la secuencia completa."""
from conservar_terreno import archivo,idx,root,regular,datos,valid,entradas,load,e,save,a
import lzma,sys,hashlib,time,tarfile,shutil
nueva=root/'Terreno-compacto.tar.xz'
class Flujo:
 def __init__(self,f,seguir=False):
  self.f=f;self.h=hashlib.sha256();self.seguir=seguir;self.n=0
 def read(self,t):
  assert t>0
  comienzo=time.monotonic()
  while True:
   s=self.f.read(t)
   if s or not self.seguir or idx.exists():break
   # El archivo de origen se cierra antes de crear el índice exterior.
   if time.monotonic()-comienzo>4*3600:raise TimeoutError('No avanza la copia de origen')
   time.sleep(8)
  self.n+=len(s);self.h.update(s)
  return s
def compacto():
 assert __debug__ and valid(root) and root.parent==a and nueva.parent==root
 prim=regular(archivo)
 assert prim.st_size>800000000 and not nueva.exists() and shutil.disk_usage(root).free>28*2**30
 filtros=[dict(id=lzma.FILTER_LZMA2,dict_size=224*2**20,mode=lzma.MODE_FAST,mf=lzma.MF_HC4,nice_len=64,depth=176)]
 original=hashlib.sha256()
 esperado={n:[r,pin]for _,n,r,pin in entradas()}
 with archivo.open('rb',buffering=2**20)as f:
  lector=Flujo(f,seguir=True)
  with lzma.LZMAFile(lector,'rb')as raw,lzma.LZMAFile(nueva,'xb',filters=filtros,check=lzma.CHECK_CRC64)as compactado:
   actual=0;barrera=2*2**30
   while b:=raw.read(4<<20):
    assert compactado.write(b)==len(b)
    original.update(b);actual+=len(b)
    if actual>=barrera:
     print('Comprimidos',actual,'en',nueva.stat().st_size,flush=True)
     barrera+=2*2**30
  assert not lector.read(1)
 assert idx.is_file()and regular(archivo).st_ino==prim.st_ino and lector.n==regular(archivo).st_size
 assert 21949253430<actual<21950253430
 ref=load(idx)
 assert set(ref)==set(esperado)
 vistos=set()
 with lzma.open(nueva,'rb')as raw:
  contenido=Flujo(raw)
  with tarfile.open(fileobj=contenido,mode='r|',bufsize=2**20)as t:
   for item in t:
    assert item.isfile()and item.name not in vistos and (item.name in esperado or item.name=='INDICE.json')
    vistos.add(item.name)
    with t.extractfile(item)as f:
     if item.name=='INDICE.json':
      assert f.read()==idx.read_bytes()
      continue
     p=ref[item.name];r,pin=esperado[item.name]
     assert item.size==p['bytes']==r['bytes']and pin==p['pin']
     hh=hashlib.sha256()
     while b:=f.read(2**20):hh.update(b)
     assert hh.hexdigest()==p['sha256']
     datos(a.parent/item.name,r)
  while contenido.read(2**20):pass
 assert contenido.h.digest()==original.digest()and contenido.n==actual
 assert vistos==set(ref)|{'INDICE.json'}and len(vistos)==99
 with nueva.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 distinto=[n for n,info in ref.items()if info['pin']and info['pin']!=info['sha256']]
 rec=dict(ruta=nueva.as_posix(),sha256=h,bytes=regular(nueva).st_size,ficheros=len(ref),verificado=True,indice=hashlib.sha256(idx.read_bytes()).hexdigest(),coinciden=sum(1 for n in ref.values()if n['concuerda']==True),distinto=distinto,tar_sha256=original.hexdigest(),tar_bytes=actual,primera=lector.h.hexdigest(),primera_bytes=lector.n)
 save(e/'acta_reserva_compacta.json',rec)
 print('Reserva cotejada',len(ref),rec['bytes'],h,'desacuerdos',len(distinto),flush=True)
if __name__=='__main__':compacto()
