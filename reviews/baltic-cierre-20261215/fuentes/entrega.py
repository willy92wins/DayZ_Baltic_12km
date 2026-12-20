from archivar import *
from copy import deepcopy
from banco13 import WRP
from package_approach_terrain import copy_bytes
import zipfile
base=P/'mundo04';f=base/'final';pkg=f/'Baltic-Cauce.zip'
def retention(p):
 with zipfile.ZipFile(p)as z:
  ent=z.getinfo('@BalticPondShore/Addons/narva_trial.pbo')
  with z.open(ent)as reader:
   head,tab,pr=pbo_table(reader,ent.file_size)
   tail=hashlib.sha1(head);data=hashlib.sha256()
   for k,row in tab.items():
    assert reader.tell()==row.offset
    if k=='baltic_trial.wrp':
     check=hashlib.sha256();copy_bytes(reader,None,row.size,tail,check)
     assert check.hexdigest()==WRP
    else:copy_bytes(reader,None,row.size,tail,data)
   assert reader.read(21)==bytes([0])+tail.digest() and not reader.read(1)
   return data.hexdigest()
def deliver(part,graph,drive):
 loc=base/('nav13'+part)
 gen=read(loc/'origen.json');nav=read(loc/'integrar.json');proof=read(f/'verified.json')
 origin=read(P/'obra04/previa/Baltic-Tigoda.json')
 assert proof['zip_readback'] and proof['regenerated'] and proof['sha256']==sha(pkg)
 assert origin['mundo']==WRP==proof['wrp_sha256']==gen['verification']['wrp']==nav['wrp']
 assert gen['verification']['package']==origin['mapa'] and gen['verification']['closed']
 assert nav['nav']['sha256']==proof['navmesh']!=gen['verification']['navigation']
 assert nav['engine']==gen['generated']['sha256'] and nav['nav']['tiles']==966289
 assert origin['visor_sha']==sha(O/'Baltic-Cauce.html')
 cmp=read(f/'comparacion.json');assert cmp['different']==['navmesh/baltic_trial.nm'] and cmp['retained']==16211
 stamps=read(f/'contenido.json')
 assert all(stamps[k]['ahora']==v for k,v in proof['addon_sha256'].items())
 test=read(f/('grafo-'+graph+'.json'));car=read(f/('sedan-'+drive+'.json'))
 for rec in (test['receipt'],car['receipt']):
  assert rec['package']==proof['sha256'] and rec['navigation']==proof['navmesh'] and rec['wrp']==WRP and rec['closed'] and rec['script_errors']==0
 bank=read(f/'control07.json')
 review=read(f/'desvios.json')
 assert test['total_requests']==124 and test['new_pass']==3 and test['ok_strict']==review['estrictas']==113
 assert set(test['review'])=={'changed_bank_07','new_19399104_25_back','new_19399104_25_out'}
 assert review['control']==sha(f/'control07.json') and review['origen']==sha(f/'completo-a.json')
 assert bank['receipt']['package']==proof['sha256'] and bank['receipt']['navigation']==proof['navmesh']
 assert bank['status']=='PASS_LOCAL_CONTINUITY_NAV_PATHS' and not bank['height_issues'] and len(bank['cases'])==4
 assert review['adicional']['orilla_oeste']['sumergido']==review['adicional']['regreso_oeste']['sumergido']==0
 assert len(review['desvios_secos'])==10 and all(d['sin_apoyo_en_agua_m']==0 for d in review['desvios_secos'].values())
 assert all(d['connected'] for k,d in test['new'].items() if not k.endswith('_none'))
 assert all(d['ok'] for k,d in test['new'].items() if k.endswith('_none'))
 assert car['status']=='PASS' and len(car['cases'])==6 and all(q['status']=='PASS'for q in car['cases'])
 info=read(loc/'rio.json')
 out=deepcopy(origin)
 out.update(estado='Entrega privada de terreno y navegación. Servidor probado sin cliente.',fichero=pkg.name,
  mapa=proof['sha256'],bytes=pkg.stat().st_size,archivos=proof['addon_sha256'],padre=origin['mapa'],geometria_anterior=origin['padre'],
  malla=proof['navmesh'],malla_generada_con_mundo=WRP,malla_corresponde_a_este_mundo=True,
  probado_en_servidor=True,pbo=stamps,contenido_retenido_sha=retention(pkg),comparacion_malla=cmp,
  navegacion=dict(motor=nav['engine'],version=9,teselas=nav['nav']['tiles'],poligonos=nav['nav']['declared_polygons'],
                  metodo=nav['mode'],caras_pliussa=len(info['shapes']),archivo_generacion=gen['generation']),
  pruebas=dict(rutas=dict(estrictas=test['ok_strict'],consultas=test['total_requests'],desvios_secos=review['desvios_secos'],observaciones_lector=test['review'],
                          orilla07=review['orilla07'],controles_adicionales=review['adicional'],resultado_orilla=review['veredicto_adicional'],
                          nuevas=test['new'],reporte=sha(f/('grafo-'+graph+'.json'))),
               coche=dict(estado=car['status'],recorridos=len(car['cases']),reporte=sha(f/('sedan-'+drive+'.json')))))
 assert out['malla']!=origin['malla']
 target=f/'Baltic-Cauce.json'
 save(target,out)
 for src in [pkg,target]:archive(src,O/src.name)
 archive(target,R/target.name)
 for n in ('preparar_vistas.py','entrega.py','apoyos15.py','banco07.py','orilla07.py','avisos.py','desvios.py'):
  archive(P/n,R/'fuentes'/n)
 for src in (loc,f):
  for p in src.glob('*.json'):
   if p.name!='Baltic-Cauce.json':archive(p,R/'evidencia'/src.name/p.name)
 for k,j in [('gen',part),('graph',graph),('drive',drive),('graph','b')]:
  folder=P/('banco-'+k+j);pref=read(folder/('geo-'+k+'.json'));pin=pref['pin'][:12]
  dest=R/'evidencia'/(k+j)
  package=read(Path(pref['mini']))
  for q in [folder/pref['script'],folder/'enlace.py',folder/'recibir.py',Path(pref['mini']),folder/('items-'+package['files_pin'][:12]+'.zip'),folder/('geo-'+k+'.json'),folder/'recibos'/(pin+'.json')]:
   archive(q,dest/q.name)
  sub=folder/('short-'+k+'-'+pin)
  for q in sub.rglob('*'):
   if q.is_file()and q.suffix in ('.log','.json','.jsonl') and q.stat().st_size<12*(1<<20):archive(q,dest/'registro'/q.relative_to(sub))
 print(out['mapa'],out['malla'],sha(O/target.name),out['bytes'])
if __name__=='__main__':deliver(*sys.argv[1:])
