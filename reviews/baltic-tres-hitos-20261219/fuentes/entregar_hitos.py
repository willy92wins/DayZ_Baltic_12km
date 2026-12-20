"""Vincula la entrega a las geometrías medidas, los seis PBO probados y los JPEG del portátil."""
from archivo_hitos import *
from galeria_hitos import validar_par
def archivar(rt,sec,imp,suelo,visor):
 m,ed=fuente(rt)
 hit=read(rt/'Baltic-Hitos.json')
 assert hit['mapa']==m['mapa'] and hit['mundo']==m['mundo'] and hit['integrados']==['M01',*IDS] and not hit['reservados_en_esta_rama']
 assert hit['entorno_m01']['sha']==sha(rt/'registro_plaza.json')
 anterior=OLD['registro'];actual=hit['registro_m01']
 for k in ('id','path','matrix','modelo','sha'):assert anterior[k]==actual[k]
 for c in ('testigo','intervencion'):
  p=sec/c
  ent=read(p/'entrada.json');rec=read(p/'recibo.json');plan=read(p/'sector.json')
  assert ent['input']==rec['entrada'] and rec['codigo']==0 and rec['registro']==sha(p/'binarize.log')
  assert ent['objetos']==(8550 if c=='testigo'else 8553)
  assert rec['salida']==m['terreno']['testigo'if c=='testigo'else 'zona']
  assert plan['original']==OLD['mundo'] and len(plan['toca'])==16
  for s in ('entrada.json','sector.json','recibo.json','binarize.log'):put(E/c/s,(p/s).read_bytes())
 for folder,names in [(rt,'edicion registro_plaza cartografia'),(sec,'registro seleccion wrp pasos'),(imp,'firma lugares nodos cambios'),(suelo,'capas'),(visor,'visor')]:
  for s in names.split():put(E/(s+'.json'),(folder/(s+'.json')).read_bytes())
 put(E/'compilacion.json',(rt/MANIFEST).read_bytes())
 w=read(E/'wrp.json')
 r=read(E/'registro.json')
 cap=read(E/'capas.json');delta=read(E/'cambios.json')
 assert m['terreno']==w and w['base']==OLD['mundo'] and w['wrp']==m['mundo']
 assert w['red']==OLD['terreno']['red'] and w['exteriores']==65520 and not w['banderas']['persistente']
 assert w['objetos']==OLD['terreno']['objetos']+3 and w['altas']==len(r)==3
 assert w['nodos']==195 and w['alturas']==read(E/'firma.json')['sha256']
 assert cap['antes']==MAP and cap['union']==80 and len(cap['capas'])==16
 assert w['xyz']==len({g['id']for g in delta})==len(delta)==210
 # El giro al ajustar la rasante cambia el pivote del ODOL aunque no se traslade el pie.
 # Ver entorno_hitos.py, pie(), y mundo_hitos.py, salida del WRP.
 d=sorted(math.dist(g['pie0'][:2],g['pie1'][:2]) for g in delta)
 assert w['movidos']==sum(u>.002 for u in d)==88 and max(d[:-88])<.001 and min(d[-88:])>.01
 assert {g['id']for g in r}==set(NEW.values())
 assert m['pbo'][PBO]['modificados']==18 and m['pbo'][PBO]['conservados']==12568
 assert set(m['pbo'][PBO]['recursos'])=={WRP,'config.bin',*cap['capas']}
 for n,h in OLD['archivos'].items():
  if n!=PBO:assert m['archivos'][n]==h
 assert len(m['archivos'])==6 and m['pbo'][PBO]['recursos'][WRP]==m['mundo']
 pasos=read(E/'pasos.json')
 assert pasos['entrada']==m['mundo'] and pasos['delta']==len(delta)
 for v in hit['lotes'][1:]:
  k=v['id'];u=pasos['revision'][k];g=v['registro'];p=m['pbo'][v['pbo']]
  assert g in r and g['id']==NEW[k] and g['path']==MODELOS[k] and v['clase']==CLASE[k]
  assert g['sha']==p['recursos'][CODE[k]+'.p3d'] and p['autor']==ARGS[k][6]
  assert all(t['libre'] is None or t['libre']>=t['radio']for t in u['itinerarios'].values())
  assert set(u['suelo']['accesos'])=={d['nombre']for d in v['accesos']}
  assert u['suelo']['negativo']['luz']<.025
  assert max(abs(y)for a in u['suelo']['arranques'].values()for y in a)<.016
  assert all(t['suelo_disponible']and t['luz']>.305 for t in u['suelo']['accesos'].values())
 print('Comprobadas las cuatro posiciones y el estado de las parcelas',flush=True)
def sesion(n,m):
 v=read(E/n/'prueba.json')
 c=v['cierre'];t=v['prueba']
 assert v['run']==c['run_id'] and c['run_retired'] and c['graceful'] and c['exit_metrics_valid']
 assert {x['role']for x in c['roles'] if x['termination_line']}=={'client','server'}
 assert v['servidor']['complete'] and v['servidor']['script_errors']==0
 assert v['liberado']and not v['propio_activo'] and v['estado']=='none'
 assert t['estado']=='SOLO_FOTOS'and not(t['omitidas']or t['sin_foto'])
 assert v['mapa']==m['mapa'] and v['mundo']==m['mundo']and v['addons']==m['archivos']
 assert v['terminal']=='END;'+str(len(v['imagenes']))
 for k,a in v['imagenes'].items():assert sha(E/n/'fotos'/(k+'.jpg'))==a['sha256']==sha(OUT/'DayZ'/(k+'.jpg'))
 return dict(visita=n,paquete=v['mapa'],mundo=v['mundo'],run=v['run'],recibo='CLEAN_TERMINAL',fotos=len(v['imagenes']),tomas=sorted(v['imagenes']),cierre=c['stop_method'],cierre_ordenado=c['graceful'],fin=v['terminal'],trabajo=v['job'],ruta=t,prueba=sha(E/n/'prueba.json'),carga=sha(E/n/'carga.json'),liberado=v['liberado'])
def galeria(m):
 visor=read(E/'visor.json')
 assert visor['pares']==list(IDS)and not visor['exterior']
 assert visor['anchos']==[1440,1024,768,390,340] and visor['sha256']==sha(OUT/'index.html')
 visits=[sesion(n,m)for n in ('visita11','visita12')]
 labels=['V%02d'%i for i in range(1,25)]
 assert [s for q in visits for s in q['tomas']]==labels and len(set(u['run']for u in visits))==2
 assert sorted(tuple(p) for p in visor['puntos'])==[(w,k)for w in (390,1440)for k in labels]
 inv=read(OUT/'Registro.json');idmap={a['id']:a for a in inv['fotos']}
 assert inv['mapa']==m['mapa']and inv['mundo']==m['mundo'] and len(idmap)==visor['vistas']==27
 for z,p in inv['pares'].items():
  assert validar_par(idmap[p['antes']],idmap[p['ahora']])==p and idmap[p['antes']]['zona']==z
 for u in visits:
  for k in u['tomas']:
   a=idmap[k]
   assert a['sesion']==u['run']and a['mapa']==u['paquete']and a['mundo']==u['mundo']and not a['antes']
 files=read(OUT/'Archivos.json')
 assert files=={a['archivo']:a['sha256']for a in inv['fotos']}
 for item in ('index.html','Registro.json','Archivos.json','Baltic-Hitos.json'):files[item]=sha(OUT/item)
 for k,h in files.items():
  assert (OUT/k).resolve().is_relative_to(OUT.resolve()) and sha(OUT/k)==h,k
 album=OUT/'Baltic-Fotos.zip'
 if not album.exists():
  with zipfile.ZipFile(album,'x',zipfile.ZIP_STORED)as ar:
   for k in sorted(files):ar.write(OUT/k,k)
 with zipfile.ZipFile(album)as ar:
  assert sorted(ar.namelist())==sorted(files)
  for k,h in files.items():assert code(ar.read(k))==h,k
 validar_directorio()
 grabar(DEST/album.name,album.read_bytes())
 assert sha(album)==sha(DEST/album.name)
 g=dict(archivo=album.name,firmas='SHA256SUMS.txt',indice=ficha(OUT/'index.html'),portada=ficha(OUT/idmap[inv['portada']]['archivo']),revision=ficha(E/'visor.json'),pares=inv['pares'],zip=ficha(album))
 save(E/'album.json',g);save(E/'visitas.json',visits)
 print('Galería local',g['zip'],'y',len(files),'entradas. Dos cierres con liberación.',flush=True)
if __name__=='__main__':
 archivar(*(Z/n for n in sys.argv[1:]))
 galeria(read(E/'compilacion.json'))
