"""Traslado de fotografías íntegras y actas vinculadas a la ejecución, sin copiar el entorno de la máquina."""
from base_m01 import *
from comprobar_visita import relpath
sector=T/'bancoSala03'
art=T/'acabado04'
nat=T/'nativoSala03'
PASEO='visita04'
SALA='visita05'
VISITA='visita06'
DETALLES=('vano','umbral_oeste','paso')
def archivo_destino():
 m=read(sector/'Baltic-Moskovski.json')
 assert m['actualiza']==PRIMERA['mapa']and m['mapa'][:8]not in (BASE['mapa'][:8],PRIMERA['mapa'][:8])
 return PUB.parent/m['mapa'][:8]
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
   if lote in t or '/moskovski/'in t:
    propia.append([i,s[:295]])
   elif 'anims/cfg/skeletons.anim.xml'in t:c['busqueda_skeletons']+=1
   elif 'cross_red.emat'in t:c['cross_red_personaje_de_prueba']+=1
   elif 'dayzsetting.xml'in t:c['settings']+=1
   elif 'cannot load' in t or 'cannot open' in t:c['otros_fallos_de_carga']+=1
   elif "can't load" in t:c['otros_avisos_de_carga']+=1
   else:c['otros']+=1
  return dict(menciones_al_modelo=propia,cuenta=dict(c))
 return dict(servidor=dict(sha=sha(raw),**resumir([(i,s)for i,s in enumerate(lr,1) if '(E)'in s or lote in s.lower()or 'moskovski/'in s.lower().replace('\\','/')])),cliente=[dict(sha=g['sha256'],**resumir(g['hits'])) for g in client['records']])
def visita(n):
 v=T/n;res=read(v/'prueba.json')
 f,j,_=relpath(v);z=E/n
 assert n==VISITA
 assert res['mapa']==read(sector/'Baltic-Moskovski.json')['mapa']
 assert res['liberado'] and not res['propio_activo'] and res['estado']=='none' and res['prueba']=={'estado':'SOLO_FOTOS'} and j['mission']['only_photos']
 assert set(res['imagenes'])=={'V01','V03','V05','V11','V12','V13'}
 for k,q in res['imagenes'].items():
  assert re.fullmatch('V[01][0-9]',k)
  bb=(f/'images'/q['archivo']).read_bytes()
  assert code(bb)==q['sha256']
  put(OUT/'cierre'/(k+'.jpg'),bb)
 for key in ['prueba.json','orientacion.json','entrada.json','mision/init.c','mision/sites.csv']:
  put(z/key,(v/key).read_bytes())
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
ANTES_B=['sala','mostrador','boveda','plazadentro','archivo','espera','zocalo','mosaico','andendentro','boleto']
ANTES_D=[f'V{i:02}'for i in range(3,7)]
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
 for nombre in ('sala','sala_a'):
  original=R/'referencias'/(nombre+'.jpg')
  assert sha(original)==sha(REV/'referencias'/original.name)
  put(OUT/'referencias'/original.name,original.read_bytes())
 q=T/'previoIgual'
 estudio=read(OUT/'definitivo/estudio.json')
 bl={}
 for k in ANTES_B:
  data=read(q/(k+'.json'));a,=[x for x in estudio['views'] if x['id']==k]
  assert data['artifact_sha256']==PRIMERA['material_entrega']['Moskovski.blend']['sha256']
  assert a['camera']==data['camera']==data['id']==k
  src=q/(k+'.png');bb=src.read_bytes()
  assert code(bb)==data['sha256']!=a['sha256']
  assert a['samples']==data['samples']==16
  dst=OUT/'antes'/src.name
  put(dst,bb)
  with Image.open(OUT/'definitivo'/src.name)as u,Image.open(OUT/'antes'/src.name)as v:
   assert u.size==v.size
  bl[k]={i:v for i,v in data.items() if i!='path'}
 save(E/'comparacion.json',dict(mapa=prev['mapa'],mundo=prev['mundo'],partida=prev['run'],imagenes=img,estudio=bl))
 previos=read(E/SALA/'estudio/estudio.json')
 assert previos['artifact']['sha256']==sha(T/'acabado03/Moskovski.blend')
 detalle={}
 for k in DETALLES:
  r=read(T/'acabado03'/(k+'.json'))
  assert r['artifact_sha256']==previos['artifact']['sha256'] and r['id']==r['camera']==k
  a,=[v for v in estudio['views']if v['id']==k]
  src=T/'acabado03'/(k+'.png');dst=OUT/'ensayo'/src.name
  assert r['samples']==a['samples']==16 and r['sha256']==sha(src)!=a['sha256']
  put(dst,src.read_bytes())
  detalle[k]={n:w for n,w in r.items()if n!='path'}
 save(E/'comparacion-detalle.json',dict(mapa=read(E/SALA/'prueba.json')['mapa'],estudio=detalle))
 print('Pares preparados',len(bl),len(img),len(detalle),flush=True)
def guardar():
 res=visita(VISITA)
 origen=read(E/PASEO/'prueba.json');sala=read(E/SALA/'prueba.json')
 assert origen['mapa']=='e03ffe52748e0043ff98b82e39b50d722667f6827b25f1156652bdf32e6fc85b' and sala['mapa']=='84a289d15af960ce008b2f87379d24d6d082e826eceec71669b64aea014b2bab'!=res['mapa']
 assert origen['prueba']['estado']=='IDA_Y_VUELTA' and origen['mundo']==res['mundo']
 a=read(E/PASEO/'cambios.json');b=read(sector/'cambios.json')
 assert a['entrega']==origen['mapa'] and b['entrega']==res['mapa']
 for k in ('anterior','iguales','comunes','simulacion'):assert a[k]==b[k],k
 assert a['capas']['coinciden']==b['capas']['coinciden']==read(sector/'capas.json')['coinciden']
 assert set(origen['imagenes'])==set(sala['imagenes']) and sala['mundo']==res['mundo']
 c=read(E/SALA/'cambios.json')
 assert c['entrega']==sala['mapa']and c['simulacion']==b['simulacion']and c['comunes']==b['comunes']
 assert c['capas']['coinciden']==b['capas']['coinciden']
 assert read(sector/'dinteles.json')['despues']['modelo']==b['capas']['nuevo']
 assert read(sector/'dinteles.json')['antes']['modelo']==c['capas']['nuevo']
 actuales={**sala['imagenes'],**res['imagenes']}
 for k,im in origen['imagenes'].items():
  assert all(im[key]==sala['imagenes'][k][key]==actuales[k][key] for key in ('pies','foco','resolucion')),k
  assert sha(OUT/'DayZ'/(k+'.jpg'))==sala['imagenes'][k]['sha256']
  src=E/PASEO/'DayZ'/(k+'.jpg')
  assert sha(src)==im['sha256']
  put(OUT/'ensayo'/src.name,src.read_bytes())
 comp=read(E/'comparacion.json')
 assert comp['mapa']==PRIMERA['mapa']!=res['mapa']
 assert comp['mundo']==res['mundo']==PRIMERA['mundo']
 for k,im in comp['imagenes'].items():
  assert all(im[key]==actuales[k][key]for key in ('pies','foco','resolucion')),k
 for folder,files in [(sector,'registro wrp sector recibo reloj cambios capas interior dinteles'),(nat,'paso odol'),(T/'p3dSala03','mlod'),(T/'config','clase'),(T/'matSala03','materia')]:
  for key in files.split():put(E/(key+'.json'),(folder/(key+'.json')).read_bytes())
if __name__=='__main__':
 assert sys.argv[1:] in (['antes'],['guardar'])
 (antes if sys.argv[1]=='antes' else guardar)()
