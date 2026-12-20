"""Traslado de fotografías íntegras y actas vinculadas a la ejecución, sin copiar el entorno de la máquina."""
from revision_blender import *
from comprobar_visita import relpath
from plaza import FINAL,ARTE,MATS,PREVIA,MARCHA,KEY
CIERRE='visita08'
sector=PREVIA
art=EXT/'arte03'
patio=EXT/'patio03'
vias=EXT/'nativoVias03'
nat=EXT/'nativo02'
VISITA='visita07'
ANTES_D=['V01','V02','V07','V08','V09','V10']
ANTES_B='frente desague postigo vuelo bajoluz marquesina embocadura tejados norte alero minutero muro zocalito'.split()
def archivo_destino():
 m=read(FINAL/'Baltic-Moskovski.json')
 assert m['actualiza']==inside['mapa']and m['mapa'][:8]not in (BASE['mapa'][:8],PRIMERA['mapa'][:8],inside['mapa'][:8])
 return PUB.parent/m['mapa'][:8]
def relacionado(s):
 t=s.lower().replace(chr(92),'/')
 return ('baltic_moskovski_m01' in t or '/moskovski/' in t or bool(re.search(r'blt_01_002[23]|blt_10_000[12]',t)))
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
 assert n in (VISITA,CIERRE)
 ultima=n==CIERRE
 assert res['mapa']==read((FINAL if ultima else PREVIA)/'Baltic-Moskovski.json')['mapa']
 assert res['liberado'] and not res['propio_activo'] and res['estado']=='none' and res['cierre']['run_retired']
 assert res['prueba']['estado']==('SOLO_FOTOS' if ultima else 'IDA_Y_VUELTA') and j['mission']['only_photos']==ultima
 assert set(res['imagenes'])==({'V02','V13'} if ultima else {'V%02d'%i for i in range(1,13)})
 for k,q in res['imagenes'].items():
  assert re.fullmatch('V[01][0-9]',k)
  bb=(f/'images'/q['archivo']).read_bytes()
  assert code(bb)==q['sha256']
  put(OUT/('Plaza'if ultima else 'DayZ')/(k+'.jpg'),bb)
 for key in ['prueba.json','traza.json','orientacion.json','entrada.json','mision/init.c','mision/sites.csv']:
  if key!='traza.json' or not ultima:put(z/key,(v/key).read_bytes())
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
 prev=read(REV/'evidencia/visita03/prueba.json')
 assert sha(REV/'evidencia/visita03/prueba.json')==PRIMERA['ultima_visita']['prueba']
 assert prev['mapa']==PRIMERA['mapa'] and prev['prueba']['estado']=='IDA_Y_VUELTA'
 img={}
 for k in ANTES_D:
  bb=(ANT/'DayZ'/(k+'.jpg')).read_bytes()
  assert code(bb)==prev['imagenes'][k]['sha256']
  put(OUT/'antes'/(k+'.jpg'),bb)
  img[k]=prev['imagenes'][k]
 for nombre in ('frente','anden'):
  original=R/'referencias'/(nombre+'.jpg')
  assert sha(original)==sha(REV/'referencias'/original.name)
  put(OUT/'referencias'/original.name,original.read_bytes())
 q=EXT/'antes'
 estudio=read(OUT/'Edificio/estudio.json')
 bl={}
 for k in ANTES_B:
  data=read(q/(k+'.json'));a,=[x for x in estudio['views'] if x['id']==k]
  assert data['artifact_sha256']==inside['material_entrega']['Moskovski.blend']['sha256']
  assert a['camera']==data['camera']==data['id']==k
  src=q/(k+'.png');bb=src.read_bytes()
  assert code(bb)==data['sha256']!=a['sha256']
  assert a['samples']==data['samples']==16
  dst=OUT/'antes'/src.name
  put(dst,bb)
  with Image.open(OUT/'Edificio'/src.name)as u,Image.open(OUT/'antes'/src.name)as v:
   assert u.size==v.size
  bl[k]={i:v for i,v in data.items() if i!='path'}
 save(E/'comparacion.json',dict(mapa=prev['mapa'],mundo=prev['mundo'],partida=prev['run'],imagenes=img,estudio=bl,modelo_anterior=inside['mapa']))
 print('Comparativas',len(bl),len(img),flush=True)
def guardar():
 res=visita(VISITA)
 comp=read(E/'comparacion.json')
 assert comp['mapa']==PRIMERA['mapa']!=res['mapa'] and comp['modelo_anterior']==inside['mapa']
 assert comp['mundo']==res['mundo']==inside['mundo']
 for k,im in comp['imagenes'].items():
  assert all(im[key]==res['imagenes'][k][key]for key in ('pies','foco','resolucion')),k
 for folder,files in [(sector,'registro wrp sector recibo reloj cambios capas'),(nat,'paso odol'),(EXT/'ml02','mlod'),(T/'config','clase'),(EXT/'mat02','materia'),(vias,'vias transito'),(patio,'patio'),(EXT/'fuente','ferrocarril'),(EXT,'entorno')]:
  for key in files.split():put(E/(key+'.json'),(folder/(key+'.json')).read_bytes())
 print('Despliegue',res['mapa'][:8],res['terminal'],flush=True)
def cierre():
 res=visita(CIERRE)
 paseo=read(E/VISITA/'prueba.json')
 assert paseo['mapa']==MARCHA and paseo['mundo']==res['mundo']==inside['mundo']
 assert all(paseo['imagenes']['V02'][k]==res['imagenes']['V02'][k] for k in ('pies','foco','resolucion'))
 v=read(FINAL/'acabado.json')
 assert v['prueba']==MARCHA and v['entrega']==res['mapa'] and v['entradas']==12574
 for folder,files in ((FINAL,'cambios reloj acabado Baltic-Moskovski registro wrp recibo capas'),(MATS,'materia plaza')):
  for key in files.split():put(E/'plaza'/(key+'.json'),(folder/(key+'.json')).read_bytes())
 print('Despliegue',res['mapa'][:8],res['terminal'],flush=True)
if __name__=='__main__':
 assert len(sys.argv)==2
 {'antes':antes,'guardar':guardar,'cierre':cierre}[sys.argv[1]]()
