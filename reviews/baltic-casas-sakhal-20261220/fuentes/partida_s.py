from pathlib import Path
import sys,hashlib,zipfile,json,os
root=Path('E:/codex-tmp/baltic-casas-2012');p=Path('E:/DayZ-Baltic-Archive/entregas/2026-12-20/Entornos/addab026')
out=root/'entrada'
def sha(q):
 with q.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def extraer():
 assert __debug__ and root.resolve()==root and (root/'entrada').resolve()==out
 assert sha(p/'Baltic-Entornos.json')=='3cd4ab2d60d601b527f1ce66e121d18c294b8628e8df1819bab4c4653a6eede6'
 d=json.loads((p/'Baltic-Entornos.json').read_bytes());z=p/d['fichero']
 assert z.stat().st_size==d['bytes'] and sha(z)==d['mapa']=='addab0264b1cef5c8d7f22deb13b8ca63a1820269ce12512e855c61b00f5dda6'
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
