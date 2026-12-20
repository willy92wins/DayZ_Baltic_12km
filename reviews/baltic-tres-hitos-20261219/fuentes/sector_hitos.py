"""Compilación comparada de los sectores de intervención. La sección de datos de cada WRP se conserva aparte."""
from eje_hitos import *
from sector import fuente,ens,cc,sp,vinculos,PINBIN,BIN,_winapi,wr
from identidad_hitos import CFG,PRJ
def operacion(raiz):
 p=read(raiz/'firma.json')
 assert p['entrada']==MAP and p['antes']==OLD['terreno']['alturas']
 for f,n in [('suelo','nodos'),('traslados','cambios'),('altas','lugares')]:assert p[f]==sha(raiz/(n+'.json'))
 firmas=read(E/'identidades.json')
 h=np.load(raiz/'altura.npy',allow_pickle=False)
 assert code(h.tobytes())==p['sha256']
 nod=read(raiz/'nodos.json');alta=read(raiz/'lugares.json');cambios=read(raiz/'cambios.json')
 assert len(cambios)==p['registros']
 altas=[dict(matrix=alta[k]['matrix'],id=NEW[k],ref=k,loc=LOTES[k]['sector'],uso='edificio',path=MODELOS[k],sha=firmas['edificios'][k]['modelos'][CODE[k]+'.p3d']['sha256'])for k in IDS]
 xy=[q['matrix']for q in altas+cambios]+[q['antes']for q in cambios]
 toca=set(ens.tile(xy).tolist())
 toca.update(q['j']//8+256*((2047-q['i'])//8)for q in nod)
 assert len(toca)<50
 return dict(toca=sorted(toca),nuevos=altas,cambios=cambios,terreno=p['sha256'],origen=OLD['mundo'],entrada=sha(raiz/'firma.json')),h
def poblacion(a,root,info,con):
 proyecto=root/'project'
 localworld=proyecto/WORLD
 localworld.mkdir(exist_ok=True,parents=True)
 vinculos(proyecto)
 camino=localworld/'data'
 if not camino.exists():_winapi.CreateJunction(str((PROJ/WORLD/'data').resolve(strict=True)),str(camino))
 assert camino.is_junction()and camino.samefile(PROJ/WORLD/'data')
 cfg=(CFG/'config.cpp' if con else T/'config/config.cpp').read_bytes()
 put(localworld/'config.cpp',cfg)
 items=[]
 radio=ens.expandir(info['toca'],3)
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
    assert ar.name in OLD['archivos']
    with ar.open('rb')as g:grabar(proyecto/n,get(g,table(ar)[1][fil]))
   md[n]=sha(proyecto/n)
 ab={q['id']:q for q in info['cambios']} if con else {}
 for ob in vec:
  n=a.n[ob['model']];uid=int(ob['ids'])
  m=ob['matrix']
  if uid in ab:
   q=ab[uid];assert q['path']==n and np.array_equal(q['antes'],m)
   m=q['matrix']
  items.append(dict(path=n,sha=md[n],matrix=m,id=uid))
 nuevas=[]
 if con:
  pins=read(E/'identidades.json')
  assert set(ab).issubset(set(vec['ids']))
  for q in info['nuevos']:
   key=q['ref'];pre=CODE[key]
   assert q['path'] not in a.n and sha(PRJ/q['path'])==q['sha']
   for n,pin in pins['edificios'][key]['inventario'].items():
    if not n.endswith(('.p3d','.paa','.rvmat')):continue
    datos=(PRJ/pre/n).read_bytes();assert code(datos)==pin
    grabar(proyecto/pre/n,datos)
   for n in ('config.cpp','model.cfg','$PBOPREFIX$'):put(proyecto/pre/n,(PRJ/pre/n).read_bytes())
   nuevas.append(q)
  items.extend(nuevas)
 save(root/'sector.json',dict(toca=info['toca'],entorno=3,original=OLD['mundo'],terreno=info['terreno'] if con else OLD['terreno']['alturas'],config=code(cfg),nuevos=nuevas,modelos=md,cambios=list(ab)))
 return proyecto,items
def compilar(root,a,info,t,con):
 p,items=poblacion(a,root,info,con)
 assert sha(BIN)==PINBIN
 raw=fuente(a,items)
 h=t if con else a.h
 o=struct.calcsize('<4s4If')
 assert raw[o:o+a.h.nbytes]==a.h[::-1].tobytes() and h.dtype==a.h.dtype
 raw[o:o+a.h.nbytes]=h[::-1].tobytes()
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
 aux=[x[:-1]for x in b.atributos if x[1]in MODELOS.values()]
 print('Clases en WRP',aux,flush=True)
 return result
def ejecutar(caja,plan,modo='ambos'):
 a=ens.Mundo(MAPA)
 assert code(a.buf)==OLD['mundo']
 info,t=operacion(Z/plan)
 root=Z/caja
 save(root/'seleccion.json',info)
 for n in ('testigo','intervencion'):
  if modo in ('ambos',n):compilar(root/n,a,info,t,n=='intervencion')
if __name__=='__main__':ejecutar(*sys.argv[1:])
