"""Traslado de fotografías íntegras y actas vinculadas a la ejecución, sin copiar el entorno de la máquina."""
from base_m01 import *
from comprobar_visita import relpath
sector=T/'sector02'
art=T/'edicion03'
nat=T/'nativo05'
destino=PUB.parent/'16685721'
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
 nueva=n=='visita03'
 assert res['mapa']==read(T/('sector02'if nueva else 'sector01')/'Baltic-Moskovski.json')['mapa']
 assert res['liberado'] and not res['propio_activo'] and res['estado']=='none' and res['prueba']['estado']=='IDA_Y_VUELTA'
 assert len(res['imagenes'])==(10 if nueva else 9)
 for k,q in res['imagenes'].items():
  assert re.fullmatch('V[01][0-9]',k)
  bb=(f/'images'/q['archivo']).read_bytes()
  assert code(bb)==q['sha256']
  put(OUT/('DayZ'if nueva else 'antes')/(k+'.jpg'),bb)
 for key in ['prueba.json','traza.json','orientacion.json','entrada.json','mision/init.c','mision/sites.csv']:
  put(z/key,(v/key).read_bytes())
 for key in (v/'control').rglob('*.c'):
  put(z/'mando'/key.name,key.read_bytes())
 for key in [j['mission']['log'],j['mission']['client_log']]:
  assert re.fullmatch('baltic_m01_(c_)?[0-9a-f]{12}.log',key)
  assert sha(f/key)==read(f/'index.json')['files'][key]
  put(z/key,(f/key).read_bytes())
 fdb=informes(f,res)
 save(z/'carga.json',fdb)
 print(n,res['run'],len(res['imagenes']),res['prueba']['movimiento_xz_m'],fdb,flush=True)
 return res
def guardar():
 for n in ('visita03','visita02'):visita(n)
 for nombre in ('frente','sala','anden','sala_a','anden_a'):
  put(OUT/'referencias'/(nombre+'.jpg'),(R/'referencias'/(nombre+'.jpg')).read_bytes())
 for folder,files in [(sector,'registro wrp sector recibo reloj'),(nat,'paso odol'),(T/'p3d05','mlod'),(T/'config','clase'),(T/'juego03','materia')]:
  for key in files.split():put(E/(key+'.json'),(folder/(key+'.json')).read_bytes())
 for ind in ('frente','sala','anden'):
  r=D/'conceptos'/ind
  put(E/'gemini'/ind/'recibo.json',(r/'recibo.json').read_bytes())
  put(E/'gemini'/ind/'encargo.txt',(r/'encargo.txt').read_bytes())
 save(E/'gemini/referencias.json',dict(solicitud='Nano Banana 3',version_devuelta=None,imagenes={p.name:sha(p)for p in (R/'referencias').glob('*.jpg')}))
if __name__=='__main__':guardar()
