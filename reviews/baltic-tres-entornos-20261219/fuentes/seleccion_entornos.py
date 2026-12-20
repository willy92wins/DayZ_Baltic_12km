"""Trazabilidad por fotografía. Misma cámara, dos visitas distintas y el estado de partida jugado."""
from solar_base import *
from camaras_entornos import PARES,PRINCIPALES
PREV='16b19dedfcc159fe76a966471051ae88d41e99b970892a135491f2accc1bfa2c'
ARM='f55bd7bca68c1dd9f6ffaba3a2eca93be73aa46abf2e9bff1c50d2bb2d150407'
ORDEN='V19 V02 V01 V25 V04 V26 V07 V28 V06 V11 V20 V27 V13 V29 V14 V30 V18 V15 V24'.split()
REPETIDAS=set('V19 V25 V26 V07 V27 V13 V18 V24 V30'.split())
def contrapunto(a,b):
 x=np.asarray(a['pies']);y=np.asarray(b['pies'])
 assert a['zona']==b['zona']and a['antes']and not b['antes']
 assert a['mapa']!=b['mapa'] and a['sha256']!=b['sha256']
 assert max(abs((x-y)[::2]))<.0002 and abs(x[1]-y[1])<.061 and max(abs(np.asarray(a['foco'])-b['foco']))<.0002
 assert np.max(np.abs(np.asarray(a['real'])[::2]-np.array(b['real'])[::2]))<.30
 return dict(antes=a['id'],ahora=b['id'],cota_m=float(y[1]-x[1]),diferencia_xz_m=float(np.linalg.norm((np.asarray(a['real'])-b['real'])[::2])))
def revisar(n,m):
 v=read(E/n/'prueba.json')
 c=v['cierre'];t=v['prueba']
 assert v['run']==c['run_id'] and c['run_retired'] and c['graceful'] and c['exit_metrics_valid']
 assert {x['role']for x in c['roles'] if x['termination_line']}=={'client','server'}
 assert v['servidor']['complete'] and v['servidor']['script_errors']==0
 assert v['liberado']and not v['propio_activo'] and v['estado']=='none'
 assert t['estado']=='SOLO_FOTOS'and not(t['omitidas']or t['sin_foto'])
 assert v['mapa']==m['mapa'] and v['mundo']==m['mundo']and v['addons']==m['archivos']
 assert v['terminal']=='END;'+str(len(v['imagenes']))
 for k,a in v['imagenes'].items():assert sha(E/n/'fotos'/(k+'.jpg'))==a['sha256']
 return dict(visita=n,paquete=v['mapa'],mundo=v['mundo'],run=v['run'],recibo='CLEAN_TERMINAL',fotos=len(v['imagenes']),tomas=sorted(v['imagenes']),cierre=c['stop_method'],cierre_ordenado=c['graceful'],fin=v['terminal'],trabajo=v['job'],prueba=sha(E/n/'prueba.json'),carga=sha(E/n/'carga.json'),indice=v['indice'],liberado=v['liberado'])
def reunir():
 assert __debug__ and set(ORDEN)==PRINCIPALES
 fotos={};fuentes={};visitas=[];etiquetas={};sesiones=[];archivo={};pin={}
 for n,entrega,ver,esperada in [('visita13','entrega01',PREV,PRINCIPALES),('visita14','entrega02',ARM,REPETIDAS)]:
  r=read(E/n/'prueba.json')
  assert r['mapa']==ver and set(r['imagenes'])==esperada
  sesiones.append(revisar(n,read(Z/entrega/ALB)))
  info=read(E/n/'orientacion.json')
  photos={q['id']:q for q in info['photos']}
  for k,q in r['imagenes'].items():
   frm=photos[k];assert frm['feet']==q['pies'] and frm['target']==q['foco']
   sit,=[b for b in info['support'] if b['id']==k]
   etiquetas[k]=dict(titulo=info['names'][k],zona=sit['sector'],sitio=sit)
   fotos[k]=q
   fuentes[k]=n
  visitas.append({k:r[k]for k in ('nombre','run','mapa','mundo','job','terminal','liberado')})
 base=read(FASE/'evidencia/tomas.json')
 assert {a['mapa']for a in base['series']}=={MAP}
 assert all(a['liberado'] for a in base['series'])
 def mi(k,h,p,src=0):
  if src==1:
   u=base['fotos'][k];cor=next(d for d in base['series'] if d['nombre']==base['fuentes'][k])
   assert base['etiquetas'][k]['zona']==etiquetas[k]['zona']
   origen=ROOT/'outputs/Baltic-Tres-Hitos/DayZ'/(k+'.jpg')
  else:
   n='visita13'if src==2 else fuentes[k]
   u=read(E/n/'prueba.json')['imagenes'][k]
   cor=next(d for d in visitas if d['nombre']==n)
   origen=E/n/'fotos'/(k+'.jpg')
  assert h not in archivo and u['resolucion']==[1600,900] and u['sha256']==sha(origen)
  assert u['sha256']not in pin.values() and p not in pin
  v=dict(id=h,original=k,zona=etiquetas[k]['zona'],antes=src>0,archivo=p,sha256=u['sha256'],mapa=cor['mapa'],sesion=cor['run'],mundo=cor['mundo'],pies=u['pies'],real=u['leidos'][0][:3],foco=u['foco'],error_grados=u['error_angular'],tiempo=u['tiempo'])
  if src==0:v['tipo']='Final'if v['mapa']==ARM else 'Primera pasada'
  else:v['tipo']='Antes'if src==1 else 'Sin retocar'
  archivo[h]=v;pin[p]=u['sha256']
  put(OUT/p,origen.read_bytes())
 for k in ORDEN:mi(k,k,'DayZ/'+k+'.jpg')
 for k in ORDEN:
  if k in REPETIDAS:mi(k,'R'+k[1:],'Primera/'+k+'.jpg',2)
 for k in ORDEN:
  if int(k[1:])in PARES:mi(k,'A'+k[1:],'Antes/'+k+'.jpg',1)
 assert len(archivo)==41 and sum(q['mapa']==ARM for q in archivo.values())==9
 pares={a['id']:contrapunto(a,archivo[a['original']]) for a in archivo.values() if a['antes']}
 assert len(pares)==22
 save(E/'tomas.json',dict(series=visitas,fotos=fotos,fuentes=fuentes,etiquetas=etiquetas,sesiones=sesiones,archivo=archivo,pares=pares,firmas=pin))
 print('Fotos',len(pin),'pares',len(pares),'altura máxima',max(abs(p['cota_m'])for p in pares.values()),'X/Z',max(p['diferencia_xz_m']for p in pares.values()))
if __name__=='__main__':reunir()
