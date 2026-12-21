from pathlib import Path
import sys,hashlib,zipfile,json,os
root=Path('E:/codex-tmp/baltic-ciudades-2112');p=Path('E:/DayZ-Baltic-Archive/entregas/2026-12-20/Barrios/51735368')
out=root/'entrada'
def sha(q):
 with q.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def extraer():
 assert __debug__ and root.resolve()==root and (root/'entrada').resolve()==out
 assert sha(p/'Baltic-Barrios.json')=='bc1fd6d0a08be77efa1cb3bc63f762d70947efe0a72dc51ae33cc63c4cdfcf6e'
 d=json.loads((p/'Baltic-Barrios.json').read_bytes());z=p/d['fichero']
 assert z.stat().st_size==d['bytes'] and sha(z)==d['mapa']=='51735368d1836da049df35ecb8d136083540c4578bce8f83182a98154d8621c2'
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
