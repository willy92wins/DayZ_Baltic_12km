"""Compila una ventana de 7x7 teselas de Baltic con los ODOL de la entrega.
La compilación sin edificio sirve de testigo para aislar las banderas del motor."""
from base_m01 import *
from recurso import vinculos,cc,BIN,PINBIN
from nativo import wr
from configuracion import alta
import ensamblar as ens
import haya
import _winapi,subprocess as sp
CEL=int(X0//48)+256*int(Y0//48)
def prep(a,root,con=None,mat=None):
 proyecto=root/'project'
 localworld=proyecto/WORLD
 localworld.mkdir(exist_ok=True,parents=True)
 vinculos(proyecto)
 camino=localworld/'data'
 if not camino.exists():_winapi.CreateJunction(str((PROJ/WORLD/'data').resolve(strict=True)),str(camino))
 assert camino.is_junction()and camino.samefile(PROJ/WORLD/'data')
 cfg=alta(SRC.read_bytes())
 assert cfg==(T/'config/config.cpp').read_bytes()
 put(localworld/'config.cpp',cfg)
 items=[]
 radio=ens.expandir([CEL],3)
 vec=np.concatenate([a.grupo(i) for i in np.flatnonzero(radio[ens.orden])])
 print('Sector',CEL,'teselas',sum(radio),'objetos',len(vec),flush=True)
 _,ta,atr=table(PARENT/PBO)
 md={}
 with (PARENT/PBO).open('rb') as f:
  for i in np.unique(vec['model']):
   n=a.n[i]
   assert not Path(n).is_absolute() and '..' not in Path(n).parts
   if n.startswith(WORLD+'/'):
    k=n[len(WORLD)+1:]
    put(proyecto/n,get(f,ta[k]))
   else:assert n.startswith('dz/'),n
   md[n]=sha(proyecto/n)
 for ob in vec:
  n=a.n[ob['model']]
  items.append(dict(path=n,sha=md[n],matrix=ob['matrix'],id=int(ob['ids'])))
 nuevas=[];traslados=[]
 if con:
  t,=[o for o in items if o['id']==haya.HAYA]
  h=haya.ajuste(a.h,t['matrix'])
  assert t['path']==h['path'] and t['sha']==h['modelo']
  assert int(ens.tile(h['antes']))==int(ens.tile(h['despues']))==CEL
  t['matrix']=h['despues'];traslados.append(h)
  ob=read(con/'odol.json')
  assert ob['materia']==sha(mat/'materia.json')
  binario=(con/'native/output'/Path(MODEL).name).read_bytes()
  assert ob['odol']==code(binario)and MODEL not in md and MODEL not in a.n
  put(proyecto/MODEL,binario)
  for ff in (mat/'materiales').iterdir():put(proyecto/DIRECT/ff.name,ff.read_bytes())
  fold=od.ODOL.from_bytes(binario,strict=True)
  c=fold.model_info.bounding_center
  assert [c.x,c.y,c.z]==[0,0,0] and not fold.model_info.auto_center
  q=np.concatenate([POSE.ravel(),O]).astype('<f4')
  assert int(ens.tile(q))==CEL
  oid=int(a.s['max_id'])+1
  assert oid==19402512
  station=dict(id=oid,sha=ob['odol'],path=MODEL,matrix=q,uso='M01')
  nuevas=[station];items.extend(nuevas)
 save(root/'sector.json',dict(toca=[CEL],entorno=3,original=BASE['mundo'],terreno=BASE['terreno']['alturas'],config=code(cfg),nuevos=nuevas,modelos=md,**(dict(traslados=traslados)if con else {})))
 return proyecto,items
def fuente(a,items):
 h=a.h
 assert code(h.tobytes())==BASE['terreno']['alturas']
 assert all(k==0 for n,k in a.s['materials'])
 m=vv.Reader(a.secciones['materials'],time.monotonic()+15).tree(2,256,256)
 assert 0<np.min(m) and np.max(m)<len(a.s['materials'])
 raw=bytearray(struct.pack('<4s4If',b'0WZD',256,256,2048,2048,48.))
 raw+=h[::-1].tobytes()+m.tobytes()+struct.pack('<I',len(a.s['materials']))
 for n,k in a.s['materials']:
  if n:raw+=struct.pack('<I',len(n))+n
  raw+=bytes(4)
 assert len({q['id']for q in items})==len(items)and min(q['id']for q in items)>0
 for o in items:
  p=o['path'].replace('/','\\').lower().encode('ascii')
  raw+=struct.pack('<12fII',*o['matrix'],o['id'],len(p))+p
 with (VIAL/'mundo04'/WRP).open('rb')as f:
  f.seek(-56,2);end=f.read()
 assert end[-4:]==bytes(4);raw+=end
 parsed=wr.source(raw,time.monotonic()+70.)
 assert len(parsed['objects'])==len(items)and all(o['id']==q['id']and o['name']==q['path']for o,q in zip(parsed['objects'],items))
 assert parsed['heights']==h[::-1].tobytes()
 return raw
def compilar(root,con=None,mat=None):
 a=ens.Mundo(ORIGINAL)
 assert code(a.buf)==BASE['mundo']
 p,items=prep(a,root,con,mat)
 assert sha(BIN)==PINBIN
 raw=fuente(a,items)
 file=put(root/WRP,raw);dst=root/'nativo';out=dst/'output'
 out.mkdir(parents=True,exist_ok=True)
 result=out/WRP
 line=cc.raw_command(cc.directory_command(p,dst,file))
 arg=' -textures="'+str(dst/'resources/baltic_trial')+'"'
 assert arg in line;line=line.replace(arg,'')
 meta=dict(input=code(raw),exe=sha(BIN),objetos=len(items),command=line)
 save(root/'entrada.json',meta)
 log=root/'binarize.log'
 if not result.exists():
  print('compilación local de la capa',len(items),flush=True);start=time.monotonic()
  with log.open('xb') as f:
   proc=sp.Popen(line,executable=str(BIN),cwd=p,stdout=f,stderr=sp.STDOUT,stdin=sp.DEVNULL,creationflags=sp.CREATE_NO_WINDOW)
   print('Binarize',proc.pid,flush=True)
   ret=proc.wait()
  print('salida',ret,round(time.monotonic()-start,1),'registro',log.stat().st_size,flush=True)
  assert ret==0 and result.exists()
  save(root/'recibo.json',dict(entrada=sha(file),salida=sha(result),codigo=ret,registro=sha(log),duracion=time.monotonic()-start))
 obj=read(root/'recibo.json')
 assert obj['entrada']==code(raw)and obj['salida']==sha(result)
 b=ens.Mundo(result)
 assert np.array_equal(b.h,a.h)
 assert len(b.obj)==len(items)and set(b.obj['ids'])=={o['id']for o in items}
 ids={o['id']:o for o in items}
 assert all(b.n[x['model']]==ids[x['ids']]['path']for x in b.obj)
 dif=np.abs(b.obj['matrix'].astype(float)-np.stack([ids[i]['matrix']for i in b.obj['ids']]))
 print('delta',dif.max(axis=0).round(7).tolist(),'modelos',len(b.n),'clases',len(b.atributos),flush=True)
 assert dif.max()<.00005
 if con:print('M01 en WRP',[x[:-1]for x in b.atributos if x[1]==MODEL],flush=True)
 return result
if __name__=='__main__':compilar(*(T/n for n in sys.argv[1:]))
