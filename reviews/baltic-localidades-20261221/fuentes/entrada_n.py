from pathlib import Path
import sys,hashlib,zipfile,json,os
root=Path('E:/codex-tmp/baltic-nucleos-2112');p=Path('E:/DayZ-Baltic-Archive/entregas/2026-12-21/Ciudades/8ff690ee')
out=root/'entrada'
def sha(q):
 with q.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def extraer():
 assert __debug__ and root.resolve()==root and (root/'entrada').resolve()==out
 assert sha(p/'Baltic-Ciudades.json')=='425d216f7c850a86d1d49e52b843dc02dcca232dd8514abc4b3113d05c9e781a'
 d=json.loads((p/'Baltic-Ciudades.json').read_bytes());z=p/d['fichero']
 assert z.stat().st_size==d['bytes'] and sha(z)==d['mapa']=='8ff690eec763713174cfca6540ba3bbf2ae8d33cc39150c4740d33f6257dcf1c'
 assert len(d['archivos'])==27
 out.mkdir(exist_ok=True)
 print('Paquete de origen verificado',flush=True)
 with zipfile.ZipFile(z)as a:
  prefix='@BalticPondShore/Addons/'
  assert len(a.infolist())==27 and set(a.namelist())=={prefix+n for n in d['archivos']}
  for n,h in d['archivos'].items():
   assert n.lower().endswith('.pbo')and Path(n).name==n
   q=out/n
   if not q.exists():
    with q.open('xb') as f,a.open(prefix+n)as o:
     while b:=o.read(4<<20):assert f.write(b)==len(b)
   assert q.resolve()==q and q.stat().st_size==a.getinfo(prefix+n).file_size and sha(q)==h,n
   if q.stat().st_size>100_000_000:print(n,q.stat().st_size,flush=True)
 print('Entrada validada',len(d['archivos']))
if __name__=='__main__':extraer()
