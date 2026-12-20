"""Conservar los fotogramas de la misión y separar la evidencia de cada versión."""
from kingisepp import *
from verifica20 import relpath
import re
from collections import Counter
PRINCIPALES={'V%02d'%j for j in range(1,28)}
def relacionado(s):
 return bool(re.search(r'koporie|kpribera|hitos20|blc_|mga_ctc|baltic_ladoga|baltic_narva|narva_customs|narva_fortified|ivangorod|bl_ahumadero|bl_varadero|bl_pescado|kingisepp|bazaar|delivery_yard|devanado|begunitsy|baltic_(?:harbour|logyard|ustluga)|offices[.]p3d|stations[.]p3d|baltic_m01_|baltic_entornos_|baltic_dk_plaza|entornos|baldosa|oficios|brotes|rodera|ornato',s,re.I))
def informes(f,visita):
 raw,=f.glob('*.RPT')
 lr=raw.read_text('utf-8-sig',errors='replace').splitlines()
 client=read(f/'client-rpt.json')
 assert client['run']==visita['run']
 assert sha(raw)==visita['rpt']
 def resumir(items):
  propia=[];c=Counter()
  for i,s in items:
   t=s.replace('\\','/').lower()
   if '-mod=' in t or '-profiles='in t:continue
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
 v=Z/n;res=read(v/'prueba.json')
 f,j,_=relpath(v);z=E/n
 m=read(Z/read(v/'entrada.json')['sector']/ALB)
 assert res['mapa']==m['mapa'] and res['mundo']==m['mundo']
 assert res['liberado'] and not res['propio_activo'] and res['estado']=='none' and res['cierre']['run_retired']
 fotos=j['mission']['only_photos']
 assert fotos and res['prueba']['estado']=='SOLO_FOTOS'
 pedidos={q['id']for q in j['mission']['views']}
 assert set(res['imagenes'])|set(res['prueba']['sin_foto'])==pedidos
 for k,q in res['imagenes'].items():
  assert re.fullmatch('V[0123][0-9]',k)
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
 print(n,res['run'],len(res['imagenes']),res['prueba'],len(fdb['cliente']),flush=True)
 return res
