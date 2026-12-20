from fuente import *
import construir as builder
import _winapi
from leer_definitivo import sellar
P=Path(os.environ['PAS_HOME']);root=P/'obra02';prj=P/'terreno2';src=V/'proyecto04'
prev=read(O/'Baltic-Riberas.json')
water=P/'agua03';beds=P/'cantos02'
def amount():
 n=0
 for parent,folders,leaves in os.walk(P.parent):
  folders[:]=[f for f in folders if not (os.stat(Path(parent)/f,follow_symlinks=False).st_file_attributes&1024)]
  n+=sum((Path(parent)/f).stat().st_size for f in leaves)
 print('temporales',round(n/1024**3,3),'GiB')
 return n
def compile_world():
 prj.mkdir(exist_ok=True)
 linked=[]
 for k in ['bin','Core','DZ',world+'/pavement',world+'/via',world+'/rail',world+'/data']:
  dest=prj/k;dest.parent.mkdir(exist_ok=True,parents=True)
  target=(src/k).resolve(strict=True)
  if not dest.exists():_winapi.CreateJunction(str(target),str(dest))
  assert dest.samefile(target)
  linked.append([str(dest),str(target)])
 save(P/'referencias2.json',linked)
 (prj/world/'config.cpp').write_bytes((src/world/'config.cpp').read_bytes())
 patch={}
 for mod,index in [(beds,'lechos'),(water,'agua')]:
  for a in read(mod/(index+'.json')):
   path=mod/'native/output'/Path(a['name']).name
   assert sha(path)==a['compiled']
   patch[a['name']]=path
 assert len(patch)==11
 wrote=set()
 for pack,namespace,sub in [(P/'origen'/pbos[0].name,'baltic_water_v30',''),(pbos[1],'baltic_stream_pilot',''),(P/'origen'/pbos[-1].name,world,'streams/')]:
  assert sha(pack)==prev['archivos'][pack.name];n=0
  with pack.open('rb') as f:
   _,rows,_=pbo_table(f,pack.stat().st_size)
   for k,row in rows.items():
    if not k.startswith(sub) or k=='config.bin':continue
    dest=prj/namespace/k;dest.parent.mkdir(exist_ok=True,parents=True)
    name=namespace+'/'+k
    if name in patch:
     payload=patch[name].read_bytes();wrote.add(name)
    else:
     f.seek(row.offset);payload=f.read(row.size)
    if dest.exists():assert dest.read_bytes()==payload
    else:dest.write_bytes(payload)
    n+=1
  print(namespace,n)
 assert set(patch)==wrote and amount()<4.94*2**30
 builder.compilar(root,prj,P/'alturas_finales.npy')
 sellar(root)
 print('listo',amount())
if __name__=='__main__':compile_world()
