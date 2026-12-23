"""Solo se distribuyen recursos propios enlazados. Los objetos nativos permanecen en los archivos de DayZ."""
from comprobar_v import *
from origen_v import *
def paquete(k):
 return pref(k)+'.pbo'
def limpiar(k,root):
 nm=pref(k);s=stage(k);f=root/'modelos'/nm
 original_pbo=raiz(k)/'nativo/Addons'/paquete(k)
 cert=read(raiz(k)/'nativo.json')
 modelo=nm+'.p3d'
 assert cert['pbo']==sha(original_pbo)and cert['sha']==sha(s/modelo) and cert['cfg']==sha(s/'config.bin')
 recursos={p.relative_to(s).as_posix().lower():p for p in s.rglob('*') if p.is_file()}
 assert all(f0.resolve().is_relative_to(s)for f0 in recursos.values())
 elegido={modelo,'config.bin'}
 src=raiz(k)/'obra/Fuente'/nm
 corpus=[src/modelo,src/'config.cpp',s/modelo,s/'config.bin']
 cache=b''
 while corpus:
  cache+=b'\0'.join(p.read_bytes().lower().replace(b'\\',b'/') for p in corpus)
  nuevos=[n for n in recursos if n not in elegido and n.encode('ascii') in cache]
  elegido.update(nuevos);corpus=[recursos[r] for r in nuevos if r.endswith(('.rvmat','.emat','.bisurf'))]
 for ref in re.findall(nm.encode()+rb'/([a-z0-9_/. -]+\.(?:paa|rvmat|bisurf|emat|p3d))',cache):
  assert ref.decode() in elegido,(k,ref)
 assert root.parent==T and root.resolve()==root
 ruta=root/'Addons';ruta.mkdir(exist_ok=True,parents=True)
 for q in sorted(elegido):
  m=f/q
  if not m.exists():output(m,recursos[q].read_bytes())
  assert sha(m)==sha(recursos[q])
 out=ruta/paquete(k)
 if not out.exists():
  logrun([BIN/'PboUtils/FileBank.exe','-property','product=dayz ugc','-property','prefix='+nm,'-dst',ruta,f],root,root/(nm+'.log'))
 h,t,a=pack.table(out)
 assert a['prefix']==nm and set(t)==elegido
 ha=hashlib.sha1();pins={}
 with out.open('rb') as fb:
  assert fb.read(len(h))==h;ha.update(h)
  for n,o in t.items():
   assert fb.tell()==o.offset
   raw=fb.read(o.size);ha.update(raw);pins[n]=code(raw)
   assert pins[n]==sha(recursos[n])
  assert fb.read()==b'\0'+ha.digest()
 assert pins[modelo]==cert['sha'] and pins['config.bin']==cert['cfg']
 res=dict(n=paquete(k),version=V[k],origen=cert['pbo'],antes=M['archivos'][paquete(k)],pbo=sha(out),modelo=pins[modelo],config=pins['config.bin'],bytes=out.stat().st_size,recursos=pins,omitidos=sorted(set(recursos)-elegido),ahorro=original_pbo.stat().st_size-out.stat().st_size)
 save(root/(k+'.json'),res)
 print(k,len(pins),'en uso',len(res['omitidos']),'omitidos',res['ahorro'],'bytes ahorrados',flush=True)
 return res
def caja(name):
 assert re.fullmatch('lote[0-9]{2}',name)
 return T/name
from porton_v import PG,PR,GATE
def porton():
 d=read(T/'narva/actual.json')
 assert d['previo']==M['archivos'][PG] and d['modelo']==d['recursos'][GATE]
 return d
def rutas(root):
 mapa=read(T/'mapa/pin.json');assert mapa['antes']==M['archivos'][PBO]
 info={k:read(root/(k+'.json'))for k in KS}
 paths={n:original(n)for n in M['archivos']};paths[PBO]=T/'mapa'/PBO
 pins=dict(M['archivos']);pins[PBO]=mapa['ahora']
 g=porton();paths[PG]=T/'narva'/g['version']/'Addons'/PG;pins[PG]=g['pbo']
 assert sha(paths[PG])==pins[PG]
 for k,o in info.items():
  n=paquete(k);assert o['n']==n and o['version']==V[k]
  paths[n]=root/'Addons'/n;pins[n]=o['pbo']
 assert sum(pins[p]!=M['archivos'][p] for p in pins)==13
 return paths,pins
def armar(name):
 root=caja(name);paths,pins=rutas(root)
 target=root/'Baltic-Visita.zip'
 assert target.resolve()==target and target.parent==root
 pack.ANT=M;pack.PINS=pins;pack.pbo_en=lambda base,n:paths[n]
 if not target.exists():
  with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True)as z:pack.armar(z,{}, {},T)
 ctrl={};files,todas=pack.auditar(target,{}, {},T,ctrl)
 assert files==pins and len(files)==38
 origen=read(B/'contenido.json')
 recursos={n:pin for n,pin in origen.items()if not n.startswith('blt_once_')}
 recursos[WORLD+'/'+WRP]=read(E/'bidones.json')['salida']
 recursos.update({PR+'/'+n:p for n,p in porton()['recursos'].items()})
 for k in KS:
  dato=read(root/(k+'.json'));recursos.update({pref(k)+'/'+n:v for n,v in dato['recursos'].items()})
 assert ctrl==recursos and ctrl[WORLD+'/'+pack.NM]==M['malla']
 for n,rec in todas.items():
  ns=rec['namespace'].lower().strip('/')+'/'
  cambios={x[len(ns):]:pin for x,pin in ctrl.items() if x.startswith(ns)and pin!=origen.get(x)}
  rec.update(antes=M['archivos'][n],recursos=cambios,conservados=sum(pin==origen.get(x) for x,pin in ctrl.items() if x.startswith(ns)),modificados=sum(ns+x in origen for x in cambios),agregados=[x for x in cambios if ns+x not in origen],retirados=[x[len(ns):]for x in origen if x.startswith(ns) and x not in ctrl])
 save(root/'contenido.json',ctrl)
 meta=dict(mapa=sha(target),mundo=ctrl[WORLD+'/'+WRP],fecha='2026-12-23',unidad='Baltic-Visita',fichero=target.name,bytes=target.stat().st_size,zip_releido=True,archivos=files,pbo=todas,pruebas='pendientes')
 save(root/'instalable.json',meta)
 print('Paquete y entradas leídas',meta['mapa'],len(ctrl),flush=True)
if __name__=='__main__':
 root=caja(sys.argv[1])
 if 'zip' in sys.argv:armar(root.name)
 else:
  items={k:limpiar(k,root)for k in KS}
  paths,pins=rutas(root);save(root/'pines.json',pins)
  print('Reducción total',sum(q['ahorro'] for q in items.values()),'bytes')
