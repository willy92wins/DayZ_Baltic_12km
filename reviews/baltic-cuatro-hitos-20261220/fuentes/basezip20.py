"""Copiar el archivo heredado en una carpeta independiente con el SHA de publicación y sin tocar el original."""
from cuatro import *
import shutil
from edicion_k import EDIT,huella
def copia(a,p,pin,esperado):
 assert a!=p and a.is_file()and a.stat().st_size==esperado
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  assert p.stat().st_size==esperado and huella(p)==pin
  return p
 if 'BALTIC_4_TMP'in os.environ and Path(os.environ['BALTIC_4_TMP'])in p.parents:
  t=Path(os.environ['BALTIC_4_TMP'])
  assert t.name=='Baltic-cuatro-2012-2efed5b9'and t.resolve()==t and not t.is_junction()
  assert sum(f.stat().st_size for f in t.rglob('*')if f.is_file())+esperado<8*1024**3
 assert shutil.disk_usage(p.parent).free>esperado+10*1024**3
 h=hashlib.sha256()
 with a.open('rb') as ori,p.open('xb') as dst:
  j=0
  while data:=ori.read(8*1024**2):
   h.update(data);dst.write(data);j+=1
   if j%96==0:print(p.name,j*8,'MiB',flush=True)
 assert p.stat().st_size==esperado and h.hexdigest()==pin and huella(p)==pin
 return p
def destino():
 return Path(os.environ.get('BALTIC_4_TMP',Z))/'edicion20'/EDIT
if __name__=='__main__':
 assert ANT['archivo_edicion']==EDIT
 print(copia(PRE/EDIT,destino(),ANT['edicion'],ANT['edicion_bytes']))
