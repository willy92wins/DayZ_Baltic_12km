"""Dos sectores nativos bajo el mismo compilador. Un testigo del terreno recibido y la propuesta."""
from cuatro import *
from lotes20 import CFG, ORIG, EST, base, via
import subprocess as sp
CONTEXTO=4
def alturas(a,esc):
 h=a.h.copy()
 for i,j,b,v in esc['nodos']:
  assert h[i,j]==b and h[i,j]!=v
  h[i,j]=v
 assert code(h.tobytes())==esc['terreno']and esc['origen']==code(a.buf)
 return h
def fuente(a,items,h):
 assert all(k==0 for n,k in a.s['materials'])
 m=vv.Reader(a.secciones['materials'],time.monotonic()+15).tree(2,256,256)
 assert 0<np.min(m) and np.max(m)<len(a.s['materials'])
 raw=bytearray(struct.pack('<4s4If',b'0WZD',256,256,2048,2048,48.))
 raw+=h[::-1].tobytes()+m.tobytes()+struct.pack('<I',len(a.s['materials']))
 for n,k in a.s['materials']:
  if n:raw+=struct.pack('<I',len(n))+n
  raw+=bytes(4)
 assert len({q['id']for q in items})==len(items)and min(q['id']for q in items)>0
 tramos=[len(raw)]
 for ind,o in enumerate(items):
  if ind and ind%90000==0:tramos.append(len(raw))
  p=o['path'].replace('/',chr(92)).lower().encode('ascii')
  raw+=struct.pack('<12fII',*o['matrix'],o['id'],len(p))+p
 with (sec.VIAL/'mundo04'/WRP).open('rb')as f:
  f.seek(-56,2);end=f.read()
 assert end[-4:]==bytes(4)
 tramos.append(len(raw));raw+=end
 # El lector de la herramienta vial admite 100 000 por lectura. Verificamos el flujo
 # completo por lotes de registros, sin fraccionar el mundo que recibe Binarize.
 vistos=set();n=0
 for u,v in zip(tramos,tramos[1:]):
  segmento=raw if len(tramos)==2 else raw[:tramos[0]]+raw[u:v]+end
  parsed=sec.wr.source(segmento,time.monotonic()+70.)
  obj=parsed['objects']
  assert 0<len(obj)<=90000 and len(obj)==min(90000,len(items)-n)
  assert parsed['heights']==h[::-1].tobytes() and np.array_equal(m,parsed['indices'])
  for o,q in zip(obj,items[n:n+len(obj)],strict=True):
   assert o['id']==q['id']and o['name']==q['path']and o['id']not in vistos
   assert struct.pack('<12f',*o['matrix'])==struct.pack('<12f',*q['matrix'])
   vistos.add(o['id'])
  n+=len(obj)
 assert n==len(items)==len(vistos)
 return raw
def agregar(proyecto,info):
 for pre,d in read(ORIG)['archivos'].items():
  assert sha(base(BASE,d['paquete']))==d['pbo']
  for n,pin in d['compilado'].items():
   if n.endswith(('.p3d','.rvmat','.paa')):
    b=via(pre+'/'+n).read_bytes();assert code(b)==pin;grabar(proyecto/pre/n,b)
  for n in ('config.cpp','model.cfg','$PBOPREFIX$'):
   grabar(proyecto/pre/n,via(pre+'/'+n).read_bytes())
 lote=Z/info['piezas']
 assert sha(lote/'piezas.json')==info['lote']
 ref=read(lote/'piezas.json')
 ta=table(BASE/PBO)[1]
 with (BASE/PBO).open('rb')as f:
  for n in ref['recursos']:grabar(proyecto/WORLD/n,get(f,ta[n]))
 for n,d in ref['ficheros'].items():
  b=(lote/'native/output'/(n+'.p3d')).read_bytes();assert code(b)==d['odol']
  grabar(proyecto/WORLD/'hitos20'/(n+'.p3d'),b)
def poblacion(a,root,info,con):
 proyecto=root/'project';world=proyecto/WORLD
 world.mkdir(exist_ok=True,parents=True)
 sec.vinculos(proyecto)
 camino=world/'data';original=sec.PROJ/WORLD/'data'
 if not camino.exists():sec._winapi.CreateJunction(str(original.resolve(strict=True)),str(camino))
 assert camino.is_junction()and camino.samefile(original)
 cfg=(CFG/'config.cpp' if con else pk.E/'cfg/config.cpp').read_bytes()
 assert code(cfg)==(read(EST)['plantillas'] if con else ANT['plantillas'])
 grabar(world/'config.cpp',cfg)
 items=[];radio=ens.expandir(info['toca'],CONTEXTO)
 vec=np.concatenate([a.grupo(i) for i in np.flatnonzero(radio[ens.orden])])
 print('Sector',root.name,len(info['toca']),'teselas',sum(radio),'objetos',len(vec),flush=True)
 ta=table(BASE/PBO)[1];md={};aux={}
 with (BASE/PBO).open('rb') as f:
  for i in np.unique(vec['model']):
   n=a.n[i]
   assert not Path(n).is_absolute() and '..' not in Path(n).parts
   if n.startswith(WORLD+'/'):grabar(proyecto/n,get(f,ta[n[len(WORLD)+1:]]))
   elif not n.startswith('dz/'):
    pref,fil=n.split('/',1);ar=BASE/(pref+'.pbo')
    assert ar.name in ANT['archivos']
    if ar not in aux:aux[ar]=table(ar)[1]
    with ar.open('rb')as g:grabar(proyecto/n,get(g,aux[ar][fil]))
   md[n]=sha(proyecto/n)
 ab={q['id']:q for q in info['cambios']} if con else {}
 assert set(ab)<=set(vec['ids'])
 for ob in vec:
  n=a.n[ob['model']];uid=int(ob['ids'])
  m=ob['matrix']
  if uid in ab:
   q=ab[uid];assert q.get('prevpath',q['path'])==n and np.array_equal(q['antes'],m)
   if 'prevpath'in q:
    assert uid==19401527 and n.endswith('/city_stand_news1.p3d')
    n=q['path'];md[n]=q['sha']
   m=q['matrix']
  items.append(dict(path=n,sha=md[n],matrix=m,id=uid))
 nuevas=[]
 if con:
  agregar(proyecto,info)
  for q in ab.values():
   if 'prevpath'in q:assert sha(proyecto/q['path'])==q['sha']
  for q in info['nuevos']:
   n=q['path']
   assert sha(proyecto/n)==q['sha'],n
   md[n]=q['sha'];nuevas.append(q)
  items.extend(nuevas)
 save(root/'sector.json',dict(toca=info['toca'],entorno=CONTEXTO,original=ANT['mundo'],terreno=info['terreno'] if con else ANT['terreno']['alturas'],config=code(cfg),nuevos=nuevas,modelos=md,cambios=list(ab)))
 return proyecto,items
def compilar(root,a,info,con):
 p,items=poblacion(a,root,info,con);h=alturas(a,info) if con else a.h
 assert sha(sec.BIN)==sec.PINBIN
 raw=fuente(a,items,h)
 file=grabar(root/WRP,raw);dst=root/'nativo';out=dst/'output'
 out.mkdir(parents=True,exist_ok=True)
 result=out/WRP
 line=sec.cc.raw_command(sec.cc.directory_command(p,dst,file))
 arg=' -textures="'+str(dst/'resources/baltic_trial')+'"'
 assert arg in line;line=line.replace(arg,'')
 meta=dict(input=code(raw),exe=sha(sec.BIN),objetos=len(items),command=line)
 save(root/'entrada.json',meta)
 log=root/'binarize.log'
 if not result.exists():
  print('compilación local de la capa',len(items),flush=True);start=time.monotonic()
  with log.open('xb') as f:
   proc=sp.Popen(line,executable=str(sec.BIN),cwd=p,stdout=f,stderr=sp.STDOUT,stdin=sp.DEVNULL,creationflags=sp.CREATE_NO_WINDOW)
   print('Binarize',proc.pid,flush=True)
   ret=proc.wait()
  print('salida',ret,round(time.monotonic()-start,1),'registro',log.stat().st_size,flush=True)
  assert ret==0 and result.exists()
  save(root/'recibo.json',dict(entrada=sha(file),salida=sha(result),codigo=ret,registro=sha(log),duracion=time.monotonic()-start))
 obj=read(root/'recibo.json')
 assert obj['entrada']==code(raw)and obj['salida']==sha(result) and obj['registro']==sha(log)
 b=ens.Mundo(result)
 assert np.array_equal(b.h,h)
 assert len(b.obj)==len(items)and set(b.obj['ids'])=={o['id']for o in items}
 ids={o['id']:o for o in items}
 assert all(b.n[x['model']]==ids[x['ids']]['path']for x in b.obj)
 dif=np.abs(b.obj['matrix'].astype(float)-np.stack([ids[i]['matrix']for i in b.obj['ids']]))
 print('Δ máximo',dif.max(),'modelos',len(b.n),'clases',len(b.atributos),flush=True)
 assert dif.max()<.00005
 return result
def ejecutar(caja,plan,modo='ambos'):
 a=leer_mundo();esc=read(Z/plan/'obra.json')
 root=Z/caja
 save(root/'seleccion.json',esc)
 for n in ('testigo','intervencion'):
  if modo in ('ambos',n):compilar(root/n,a,esc,n=='intervencion')
if __name__=='__main__':ejecutar(*sys.argv[1:])
