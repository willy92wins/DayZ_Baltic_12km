"""Fotografías íntegras orientadas por el guion y ligadas al hash de la sesión de DayZ."""
from arrabal import *
from verifica_plaza import relpath
from paseo import comparativas
def relacionado(s):
 t=s.lower().replace(chr(92),'/')
 return ('baltic_m01_' in t or 'baltic_moskovski_m01' in t or '/moskovski/' in t or bool(re.search(r'blt_01_002[23]|blt_10_000[12]|[ms]_02[23]_005_lc[ao]',t)))
def informes(f,visita):
 lote='baltic_moskovski_m01'
 raw,=f.glob('*.RPT')
 lr=raw.read_text('utf-8-sig',errors='replace').splitlines()
 client=read(f/'client-rpt.json')
 assert client['run']==visita['run']
 assert sha(raw)==visita['rpt']
 def resumir(items):
  propia=[];c=Counter()
  for i,s in items:
   t=s.replace('\\','/').lower()
   if relacionado(s):
    propia.append([i,s[:295]])
   elif 'anims/cfg/skeletons.anim.xml'in t:c['busqueda_skeletons']+=1
   elif 'cross_red.emat'in t:c['cross_red_personaje_de_prueba']+=1
   elif 'dayzsetting.xml'in t:c['settings']+=1
   elif 'cannot load' in t or 'cannot open' in t:c['otros_fallos_de_carga']+=1
   elif "can't load" in t:c['otros_avisos_de_carga']+=1
   else:c['otros']+=1
  return dict(menciones_al_modelo=propia,cuenta=dict(c))
 return dict(servidor=dict(sha=sha(raw),**resumir([(i,s)for i,s in enumerate(lr,1) if '(E)'in s or relacionado(s)])),cliente=[dict(sha=g['sha256'],**resumir(g['hits'])) for g in client['records']])
def visita(n):
 v=T/n;res=read(v/'prueba.json')
 f,j,_=relpath(v);z=E/n
 m=read(T/read(v/'entrada.json')['sector']/'Baltic-Moskovski.json')
 assert res['mapa']==m['mapa'] and res['mundo']==m['mundo']
 assert res['liberado'] and not res['propio_activo'] and res['estado']=='none' and res['cierre']['run_retired']
 fotos=j['mission']['only_photos']
 assert res['prueba']['estado']==('SOLO_FOTOS' if fotos else 'IDA_Y_VUELTA')
 pedidos={q['id']for q in j['mission']['views']}
 assert set(res['imagenes'])==pedidos
 for k,q in res['imagenes'].items():
  assert re.fullmatch('V[01][0-9]',k)
  bb=(f/'images'/q['archivo']).read_bytes()
  assert code(bb)==q['sha256']
  put(z/'fotos'/(k+'.jpg'),bb)
 for key in ['prueba.json','traza.json','orientacion.json','entrada.json','mision/init.c','mision/sites.csv']:
  if key!='traza.json' or not fotos:put(z/key,(v/key).read_bytes())
 for key in (v/'control').rglob('*.c'):
  put(z/'mando'/key.name,key.read_bytes())
 for key in [j['mission']['log'],j['mission']['client_log']]:
  if key==j['mission']['client_log'] and key not in read(f/'index.json')['files'] and not (f/key).exists():continue
  assert re.fullmatch('baltic_m01_(c_)?[0-9a-f]{12}.log',key)
  assert sha(f/key)==read(f/'index.json')['files'][key]
  put(z/key,(f/key).read_bytes())
 fdb=informes(f,res)
 save(z/'carga.json',fdb)
 print(n,res['run'],len(res['imagenes']),res['prueba']['estado'],fdb,flush=True)
 return res
def antes():
 cuadros=comparativas()
 mapping={};print('Las posiciones XZ y los objetivos se repiten con la altura de cada firme.')
 for n,folder,ids in [('visita07','DayZ',['V01','V08','V09']),('visita08','Plaza',['V02'])]:
  h=EXTERIOR/'evidencia'/n
  a=read(h/'prueba.json')
  doc,=[x for x in MADRE['visitas']if x['visita']==n]
  assert sha(h/'prueba.json')==doc['prueba'] and a['run']==doc['run']
  for k in ids:
   q=a['imagenes'][k]
   bb=(ANTERIOR/folder/(k+'.jpg')).read_bytes()
   assert code(bb)==q['sha256']
   put(OUT/'antes'/(k+'.jpg'),bb)
   mapping[k]=dict(q,run=a['run'],zip=a['mapa'],mundo=a['mundo'])
 assert set(mapping)==set(cuadros)
 save(E/'comparacion.json',mapping)
def reunir(*series):
 assert series
 prev=read(E/'comparacion.json')
 unidos={};fotos={};snaps=[];titulos={};origen={}
 destino=OUT/'DayZ'
 for n in series:
  res=read(E/n/'prueba.json')
  data=read(E/n/'orientacion.json')
  for sho in data['photos']:
   k=sho['id']
   assert res['imagenes'][k]['pies']==sho['feet'] and res['imagenes'][k]['foco']==sho['target']
   fotos[k]=res['imagenes'][k];origen[k]=n
   titulos[k]=dict(sho,title=data['names'][k])
  snaps.append(dict(nombre=n,run=res['run'],mapa=res['mapa'],mundo=res['mundo']))
 assert set(fotos)=={'V%02d'%i for i in range(1,16)}
 assert len(set(q['sha256']for q in fotos.values()))==len(fotos)
 for k,q in fotos.items():
  bs=(E/origen[k]/'fotos'/(k+'.jpg')).read_bytes()
  assert code(bs)==q['sha256']
  put(destino/(k+'.jpg'),bs)
  if k in prev:
   d=prev[k]
   assert d['resolucion']==q['resolucion'] and d['sha256']!=q['sha256']
   err=np.abs(np.array(q['pies'])-d['pies']);err2=np.abs(np.array(q['foco'])-d['foco'])
   assert err[[0,2]].max()<.0001 and err[1]<.1 and err2.max()<.0001
   unidos[k]=dict(altura=q['pies'][1]-d['pies'][1],antes=d['sha256'],ahora=q['sha256'],objetivo=d['foco'])
 assert len(unidos)==4
 save(E/'tomas.json',dict(series=snaps,fotos=fotos,fuentes=origen,pares=unidos,sitios=[titulos[k]for k in sorted(titulos)]))
if __name__=='__main__':{'antes':antes,'visita':visita,'reunir':reunir}[sys.argv[1]](*sys.argv[2:])
