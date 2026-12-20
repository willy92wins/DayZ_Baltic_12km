from piezas import *
import construir as builder
import _winapi
from package_approach_terrain import copy_bytes
mod=U/'modelos02';worldroot=U/'obra02';prj=U/'win'
def compilacion():
 P=prj;src=V/'proyecto04'
 P.mkdir(exist_ok=True)
 linked=[]
 for k in ['bin','Core','DZ','baltic_stream_pilot',world]:
  target=(src/k).resolve(strict=True)
  link=P/k;link.parent.mkdir(exist_ok=True,parents=True)
  if not link.exists():_winapi.CreateJunction(str(target),str(link))
  assert link.samefile(target)
  linked.append([str(link),str(target)])
 save(U/'referencias.json',linked)
 srcp=Q/pbos[0].name
 assert sha(srcp)==parent['archivos'][srcp.name]
 repl={Path(item['name']).name:item for item in read(mod/'agua.json')}
 assert len(repl)==19
 folder=P/'baltic_water_v30';folder.mkdir(exist_ok=True)
 with srcp.open('rb') as f:
  _,rows,_=pbo_table(f,srcp.stat().st_size)
  assert len(rows)==5312
  for name,row in rows.items():
   if name=='config.bin':continue
   assert name==Path(name).name
   f.seek(row.offset);buf=f.read(row.size)
   if name in repl:
    path=mod/'native/output'/name
    assert sha(path)==repl[name]['compiled']
    buf=path.read_bytes()
   dest=folder/name
   if dest.exists() and dest.read_bytes()!=buf:
    assert name in repl and dest.read_bytes()==(U/'modelos01/native/output'/name).read_bytes()
    dest.write_bytes(buf)
   elif dest.exists():assert dest.read_bytes()==buf
   else:dest.write_bytes(buf)
 for v in repl.values():
  p=mod/'native/output'/Path(v['name']).name
  t1,t2=fromfile(p,np.array(v['pose']))
  np.save(mod/(str(v['oid'])+'.npy'),t1)
 print('capas',len(repl))
 assert not (worldroot/'native').exists()
 builder.compilar(worldroot,P,mod/'alturas.npy')
if __name__=='__main__':compilacion()
