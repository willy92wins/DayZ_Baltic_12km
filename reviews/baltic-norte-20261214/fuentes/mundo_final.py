from fuentes import *
import autor_final as builder
import _winapi
from sellar_final import sellar
root=P/'obra04';prj=P/'terreno2';viales=V/'proyecto04'
def amount():
 n=0
 for parent,folders,leaves in os.walk(P):
  folders[:]=[f for f in folders if not (os.stat(Path(parent)/f,follow_symlinks=False).st_file_attributes&1024)]
  n+=sum((Path(parent)/f).stat().st_size for f in leaves)
 print('temporales',round(n/1024**3,3),'GiB')
 return n

def selected():
 changes={}
 for sub in read(P/'cauces.json'):
  d=P/sub
  for note in read(d/'models.json'):
   q=d/'native/output'/Path(note['name']).name
   assert sha(q)==note['compiled'] and note['name'] not in changes
   changes[note['name']]=q
 return changes
def stage():
 prj.mkdir(exist_ok=True)
 linked=[]
 for k in ['bin','Core','DZ',world+'/pavement',world+'/via',world+'/data']:
  dest=prj/k;dest.parent.mkdir(exist_ok=True,parents=True)
  target=(viales/k).resolve(strict=True)
  if not dest.exists():_winapi.CreateJunction(str(target),str(dest))
  assert dest.samefile(target)
  linked.append([str(dest),str(target)])
 save(P/'referencias.json',linked)
 (prj/world/'config.cpp').write_bytes((viales/world/'config.cpp').read_bytes())
 patch=selected() if (P/'cauces.json').exists()else {}
 wrote=set()
 for i,pack in enumerate(src):
  ns=namespaces[i]
  assert sha(pack)==m0['archivos'][pack.name];n=0
  with pack.open('rb') as f:
   _,rows,_=pbo_table(f,pack.stat().st_size)
   for k,row in rows.items():
    if (i==2 and not k.startswith(('streams/','rail/'))) or k=='config.bin':continue
    dest=prj/ns/k;dest.parent.mkdir(exist_ok=True,parents=True)
    name=ns+'/'+k
    if name in patch:
     payload=patch[name].read_bytes();wrote.add(name)
    else:
     f.seek(row.offset);payload=f.read(row.size)
    if dest.exists():assert dest.read_bytes()==payload
    else:dest.write_bytes(payload)
    n+=1
  print(ns,n)
 assert set(patch)==wrote and amount()<4.89*2**30
def build():
 if not (P/'preparado.json').exists():stage()
 previous={i['name']:i['compiled'] for i in read(P/'entrega/models.json')} if (P/'entrega/models.json').is_file() else {}
 for name,path in selected().items():
  p=prj/name
  assert p.is_file()and not p.is_symlink() and (p.read_bytes()==data(name) or sha(p)==sha(path) or sha(p)==previous.get(name))
  if sha(p)!=sha(path):p.write_bytes(path.read_bytes())
  assert sha(p)==sha(path)
 assert amount()<6.76*2**30
 builder.compilar(root,prj,P/'suelo_norte.npy')
 sellar(root)
 print('listo',amount())

if __name__=='__main__':
 try:build()
 finally:
  for k in ['bin','Core','DZ',world+'/pavement',world+'/via',world+'/data']:
   dest=prj/k
   if dest.is_junction():
    assert dest.samefile((viales/k).resolve(strict=True))
    os.rmdir(dest)
