"""Dos sectores nativos con los mismos vecinos, alturas, materiales, red y contexto."""
from lote_k import *
from piezas_k import anteriores
from sector import ens,cc,sp,vinculos,PINBIN,BIN,_winapi,wr,VIAL
from identidad_hitos import CFG,PRJ
def fuente(a,items):
 h=a.h
 assert code(h.tobytes())==ANT['terreno']['alturas']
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
def operacion(raiz):
 a=read(raiz/'obra.json');v=read(raiz/'verde.json')
 assert a['mundo']==ANT['mundo']and v['obra']==sha(raiz/'obra.json') and v['terreno']==a['terreno']==ANT['terreno']['alturas']
 altas=a['nuevos'];mov=v['cambios']
 assert len(set(q['id']for q in mov+altas))==len(mov)+len(altas)
 toca=set(ens.tile([q['matrix']for q in altas+mov]+[q['antes']for q in mov]).tolist())
 for n,h in a['lotes'].items():
  assert sha(Z/n/'pieza.json')==h
  p=read(Z/n/'pieza.json')
  assert p['bin']==PINBIN and sha(Z/n/'native/motor.log')==p['log']
 return dict(toca=sorted(toca),nuevos=altas,cambios=mov,terreno=a['terreno'],origen=a['mundo'],entrada=sha(raiz/'verde.json'),obra=raiz.name,lotes=list(a['lotes']))
CONTEXTO=9
def poblacion(a,root,info,con):
 proyecto=root/'project'
 localworld=proyecto/WORLD
 localworld.mkdir(exist_ok=True,parents=True)
 vinculos(proyecto)
 camino=localworld/'data'
 if not camino.exists():_winapi.CreateJunction(str((PROJ/WORLD/'data').resolve(strict=True)),str(camino))
 assert camino.is_junction()and camino.samefile(PROJ/WORLD/'data')
 cfg=(CFG/'config.cpp').read_bytes()
 assert code(cfg)==ANT['plantillas']and sha(CFG/'config.bin')==ANT['config']
 obra=Z/info['obra'];control=read(obra/'cfg/clases.json')
 if con:
  cfg=(obra/'cfg/config.cpp').read_bytes();assert code(cfg)==control['cpp']
 put(localworld/'config.cpp',cfg)
 items=[]
 radio=ens.expandir(info['toca'],CONTEXTO)
 vec=np.concatenate([a.grupo(i) for i in np.flatnonzero(radio[ens.orden])])
 print('Sector',root.name,len(info['toca']),'teselas',sum(radio),'objetos',len(vec),flush=True)
 ta=table(PRIV/PBO)[1]
 md={}
 with (PRIV/PBO).open('rb') as f:
  for i in np.unique(vec['model']):
   n=a.n[i]
   assert not Path(n).is_absolute() and '..' not in Path(n).parts
   if n.startswith(WORLD+'/'):grabar(proyecto/n,get(f,ta[n[len(WORLD)+1:]]))
   elif not n.startswith('dz/'):
    pref,fil=n.split('/',1);ar=PRIV/(pref+'.pbo')
    assert ar.name in ANT['archivos']
    with ar.open('rb')as g:grabar(proyecto/n,get(g,table(ar)[1][fil]))
   md[n]=sha(proyecto/n)
 mov={r['id']:r for r in info['cambios']} if con else {}
 assert set(mov)<=set(vec['ids'])
 for ob in vec:
  n=a.n[ob['model']];uid=int(ob['ids'])
  m=ob['matrix']
  if uid in mov:
   r=mov[uid];assert r['path']==n and np.array_equal(m,r['antes'])
   m=r['matrix']
  items.append(dict(path=n,sha=md[n],matrix=m,id=uid))
 nuevas=[]
 if con:
  build,ext=(Z/n for n in info['lotes'])
  anteriores(proyecto,True)
  for f in (ext/'project'/PREFIJO).iterdir():
   if f.suffix.lower()in('.paa','.rvmat'):grabar(proyecto/PREFIJO/f.name,f.read_bytes())
  for q in info['nuevos']:
   nombre=q['path']
   if q['ref']in MODS:
    origen=asignar(q['ref'],build,ext)
    data=(origen/'native/output'/Path(nombre).name).read_bytes()
    assert nombre not in a.n and code(data)==q['sha']
    grabar(proyecto/nombre,data)
   else:assert nombre.startswith('dz/') and nombre in a.n
   assert sha(proyecto/nombre)==q['sha']
   md[nombre]=q['sha'];nuevas.append(q)
  items.extend(nuevas)
 save(root/'sector.json',dict(toca=info['toca'],entorno=CONTEXTO,original=ANT['mundo'],terreno=info['terreno'],config=code(cfg),nuevos=nuevas,modelos=md,cambios=list(mov.values())))
 return proyecto,items
def compilar(root,a,info,con):
 p,items=poblacion(a,root,info,con)
 return binarizar(root,a,p,items)
def binarizar(root,a,p,items):
 assert sha(BIN)==PINBIN
 raw=fuente(a,items)
 h=a.h
 parsed=wr.source(raw,time.monotonic()+70.)
 assert parsed['heights']==h[::-1].tobytes()and len(parsed['objects'])==len(items)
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
 assert np.array_equal(b.h,h)
 assert len(b.obj)==len(items)and set(b.obj['ids'])=={o['id']for o in items}
 ids={o['id']:o for o in items}
 assert all(b.n[x['model']]==ids[x['ids']]['path']for x in b.obj)
 dif=np.abs(b.obj['matrix'].astype(float)-np.stack([ids[i]['matrix']for i in b.obj['ids']]))
 print('delta',dif.max(axis=0).round(7).tolist(),'modelos',len(b.n),'clases',len(b.atributos),flush=True)
 assert dif.max()<.00005
 print('Δ objetos',len(items)-len(read(root/'sector.json')['nuevos']),'/ +',len(read(root/'sector.json')['nuevos']),flush=True)
 aux=[x[:-1]for x in b.atributos if x[1]in FORMAS.values()]
 print('Clases en WRP',aux,flush=True)
 return result
def ejecutar(caja,plan,modo='ambos'):
 a=ens.Mundo(MAPA)
 assert code(a.buf)==ANT['mundo']
 info=operacion(Z/plan)
 root=Z/caja
 save(root/'seleccion.json',info)
 for n in ('testigo','intervencion'):
  if modo in ('ambos',n):compilar(root/n,a,info,n=='intervencion')
if __name__=='__main__':ejecutar(*sys.argv[1:])
