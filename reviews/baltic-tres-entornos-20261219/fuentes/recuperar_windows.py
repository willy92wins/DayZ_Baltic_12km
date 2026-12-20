from continuar_reserva import *
import subprocess
rec=load(e/'acta_reserva_compacta.json')
assert rec['verificado']and not rec['distinto'] and regular(nueva).st_size==rec['bytes']
tabla=load(idx)
n='DayZ-Baltic-Archive/limpieza-20261213/rios-ZD/package/certified.wrp'
assert list(tabla)[-1]==n and tabla[n]['pin']==tabla[n]['sha256']
tar=Path('C:/Windows/System32/tar.exe')
assert tar.is_file()
arg=[str(tar),'-xOf',str(nueva),n,'INDICE.json']
with subprocess.Popen(arg,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)as proc:
 total=tabla[n]['bytes']
 h=hashlib.sha256()
 while total:
  b0=proc.stdout.read(min(1<<20,total))
  if not b0:break
  total-=len(b0);h.update(b0)
 c=proc.stdout.read()
 err=proc.stderr.read()
 rc=proc.wait()
 assert rc==0 and not err.strip(),(rc,err[:320])
 assert total==0 and h.hexdigest()==tabla[n]['sha256']and c==idx.read_bytes()
save(e/'recuperacion_windows.json',dict(consumidor=tar.as_posix(),archivo=rec['sha256'],ultimo=n,sha256=h.hexdigest(),indice=hashlib.sha256(c).hexdigest(),bytes=tabla[n]['bytes'],verificado=True))
print('Extracción independiente de Windows',n,h.hexdigest(),len(c))
