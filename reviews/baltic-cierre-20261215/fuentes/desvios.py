from orilla07 import *
from pathlib import Path
w=V/'mundo04/final'
from apoyos15 import current,selected,profile,vector
from verify_v30_acceptance import verify
import shapely as sh
import numpy as np
def examine():
 r=get(w/'grafo-a.json')
 u=get(w/'completo-a.json')
 t=get(w/'trazas-a.json')
 assert u['source']==sha(w/'grafo-a.json') and u['wrp']==WRP and u['log']==r['log']
 rr=get(w/'control07.json')
 f,info,plan,run=receipt('graph','a')
 header=plan['mission']['log']
 rows=f(header).read_text('utf-8-sig').splitlines()
 assert info['package']==rr['receipt']['package']==r['receipt']['package'] and rr['receipt']['closed']
 ref=get(Path(os.environ['BALTIC_H'])/'narva/ia1212/reference.json')
 k='changed_bank_07';q,=[s for s in ref['queries'] if s['name']==k]
 text=['BALTIC_V30_ACCEPTANCE_V1;BalticTrial',*[row for row in rows if row.split(';')[1]==k],'END;1']
 assert len(text)==14
 case=verify(dict(queries=[q],limits=ref['limits']),'\n'.join(text))['cases'][0]
 errors=[k for k,v in case['checks'].items()if not v]
 assert errors==['complete_endpoints']
 a=math.dist(vector(text[-2].split(';')[3]),q['end'])
 assert a>2.1
 check=get(w/'control07.json')
 f,rec,plan,run=receipt('graph','b')
 rows=f(plan['mission']['log']).read_text('utf-8-sig').splitlines()
 paths={n:[vector(s.split(';')[3])for s in rows if s.startswith('P;'+n+';')] for n in ('orilla_oeste','regreso_oeste','orilla_opuesta')}
 lines=sh.union_all([sh.LineString(np.array(seq)[:,::2])for seq in paths.values()if len(seq)>1])
 tri,water,models,inventory=current(lines)
 actual={}
 for label,seq in paths.items():
  if len(seq)<2:continue
  route=sh.LineString(np.array(seq)[:,::2])
  stats,chunks=profile(None,seq,selected(tri,route),selected(water,route))
  actual[label]=dict(distancia=stats['total_m'],sumergido=stats['wet_missing_m'],profundidad=stats['water_minus_support'])
  print(label,actual[label])
 departures={}
 for label,data in u['routes'].items():
  if label==k:continue
  ok=(r['new'][label]['connected'] if label in r['new'] else t['all_queries'][label]['flags']==['true']*3)
  assert ok and data['wet_missing_m']==0 and data['water_minus_support']<0
  assert data['dry_missing_m']>0
  departures[label]=dict(fuera_de_plataforma_m=data['dry_missing_m'],desnivel_m=data['largest_support_step'],sobre_agua_m=data['wet_m'],sin_apoyo_en_agua_m=data['wet_missing_m'])
 assert len(departures)==10 and len(departures)+1+r['ok_strict']==r['total_requests']
 negative={n:val['ok'] for n,val in r['new'].items() if n.endswith('_none')}
 assert all(negative.values()) and len(negative)==3
 from piezas import Y,heights
 xy=np.array([q['end'][::2]])
 depth=float((heights(water,xy)-Y(xy))[0]);assert depth>.9
 report=dict(original=r['total_requests'],estrictas=r['ok_strict'],desvios_secos=departures,negativos_viales=negative,
     orilla07=dict(solicitud=q,error=errors,distancia_al_final_m=a,limite_m=2.1,profundidad_destino_m=depth,humedo_en_recorrido_m=u['routes'][k]['wet_missing_m']),
     adicional=actual,veredicto_adicional=check['status'],control=sha(w/'control07.json'),origen=sha(w/'completo-a.json'))
 print(r['ok_strict'],len(departures),round(a,4),max(d['desnivel_m']for d in departures.values()))
 put(w/'desvios.json',enc(report))
if __name__=='__main__':examine()