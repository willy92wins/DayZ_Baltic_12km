"""Recompilación local de la plaza, con un testigo de la propia instalación d95adf91."""
from arrabal import *
from sector import fuente,alta,ens,cc,sp,vinculos,PINBIN,BIN,_winapi
from parque import cache,CENTROS,NUEVOS
def sumandos():
 verdes=cache()['filas']
 ciudad=[dict(path=DIRECT+'/'+NUEVOS[k]+'.p3d',ref='M01_'+k,loc='M',uso='urbano',
       matrix=np.concatenate([POSE.ravel(),world(c)]).astype('f'),height=H0) for k,c in CENTROS.items()]
 return [dict(o,id=19402513+i) for i,o in enumerate(ciudad+verdes)]
def zona():
 return sorted(set(int(ens.tile(np.asarray(q['matrix']))) for q in sumandos()))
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
 toca=zona()
 radio=ens.expandir(toca,3)
 vec=np.concatenate([a.grupo(i) for i in np.flatnonzero(radio[ens.orden])])
 print('Sector',toca,'teselas',sum(radio),'objetos',len(vec),flush=True)
 _,ta,atr=table(PRIV/PBO)
 md={}
 with (PRIV/PBO).open('rb') as f:
  for k,o in ta.items():
   if k.startswith(LOC+'/') and k.endswith(('.rvmat','.paa')):
    grabar(localworld/k,get(f,o))
  for i in np.unique(vec['model']):
   n=a.n[i]
   assert not Path(n).is_absolute() and '..' not in Path(n).parts
   if n.startswith(WORLD+'/'):
    k=n[len(WORLD)+1:]
    grabar(proyecto/n,get(f,ta[k]))
   else:assert n.startswith('dz/'),n
   md[n]=sha(proyecto/n)
 for ob in vec:
  n=a.n[ob['model']]
  items.append(dict(path=n,sha=md[n],matrix=ob['matrix'],id=int(ob['ids'])))
 nuevas=[]
 if con:
  ob=read(con/'pieza.json')
  assert ob['materia']==sha(mat/'materia.json')
  for ff in sorted((mat/'materiales').iterdir()):grabar(proyecto/DIRECT/ff.name,ff.read_bytes())
  for q in sumandos():
   n=q['path']
   if n.startswith(DIRECT+'/'):
    p=con/'native/output'/Path(n).name
    binario=p.read_bytes()
    h=ob['ficheros'][p.stem]['odol']
    assert h==code(binario)and n not in md and n not in a.n
    put(proyecto/n,binario)
    fold=od.ODOL.from_bytes(binario,strict=True)
    c=fold.model_info.bounding_center
    assert [c.x,c.y,c.z]==[0,0,0]and not fold.model_info.auto_center
    q['sha']=h
   else:
    assert n.startswith('dz/plants_bliss/') and n in a.n
    assert sha(proyecto/n)==q['sha']
   nuevas.append(q)
  items.extend(nuevas)
 save(root/'sector.json',dict(toca=toca,entorno=3,original=MADRE['mundo'],terreno=MADRE['terreno']['alturas'],config=code(cfg),nuevos=nuevas,modelos=md))
 return proyecto,items
def compilar(root,con=None,mat=None):
 a=ens.Mundo(MAPA)
 assert code(a.buf)==MADRE['mundo']
 p,items=prep(a,root,con,mat)
 assert sha(BIN)==PINBIN
 raw=fuente(a,items)
 file=grabar(root/WRP,raw);dst=root/'nativo';out=dst/'output'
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
 print('Δ objetos',len(items)-len(read(root/'sector.json')['nuevos']),'/ +',len(read(root/'sector.json')['nuevos']),flush=True)
 return result
if __name__=='__main__':compilar(*(Z/n for n in sys.argv[1:]))
