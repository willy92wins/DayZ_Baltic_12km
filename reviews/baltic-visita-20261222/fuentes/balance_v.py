from lote_v import *
from banco_v import apoyo_vise,paso_escala
def medir_lote(name):
 r=caja(name);f=read(r/'instalable.json');paquetes=read(r/'pines.json')
 assert f['archivos']==paquetes and sha(r/'Baltic-Visita.zip')==f['mapa']
 resultado={};vanilla={}
 for k in KS:
  info=read(r/(k+'.json'));a=registro(k);n=read(raiz(k)/'nativo.json');p=read(raiz(k)/'paridad.json')
  c=read(RES/(k+'-contactos.json'));e=read(RES/(k+'-encaje.json'))
  assert n['sha']==p['odol']==c['odol']==e['modelo']==info['modelo'] and info['pbo']==paquetes[paquete(k)]
  assert n['pbo']==info['origen'] and V[k]==n['caja']==c['fichero']==info['version']
  assert e['base']==f['mundo'] and e['anterior']==M['mundo']
  assert not c['barridos']
  assert len(c['puertas'])==len(e.get('centro_cerrado',[]))
  for rec in p['alternativas'][str(p['estandar'])].values():
   assert rec['error']<=.00005 and rec['solo_fuente']==rec['solo_nativo']==0
  for x in c['candidatos']:
   # Revisar las tolerancias del volumen físico del objeto de DayZ contra el apoyo visible.
   candidatos=[q for q in (x['a'],x['b'])if '#'in q]
   if k=='KR01' and set(candidatos)=={'visual_vise#9','workbench_dz#8'}:
    vis=apoyo_vise()
    assert vis['contactos']>=8 and vis['superficie']>.025 and vis['separacion']>.04
    x.update(ajuste=vis,interpretacion='La manivela baja por delante del canto. El pie de la mordaza queda apoyado en la madera.')
    continue
   assert k in ('PU01','VO01') and x['alto']<.012
   prim=next(q for q in candidatos if q.startswith(('student_desk#','teacher_desk#','milkbot','class_case_a_closed#')))
   ix=int(prim.split('#')[1])
   z=a['proxies'][ix]['pie'][2]
   assert abs(min(x['caja'][1][2],x['otra'][1][2])-z)<.0008,(k,prim,z,x)
   x.update(apoyo_z=z,interpretacion='El volumen nativo de contacto rebasa su base visible en el plano de apoyo.')
  loc=[]
  for q in a['proxies']:
   nativo=q['path'].replace(chr(92),'/').lower()
   if nativo not in vanilla:vanilla[nativo]=sha(DZ/nativo)
   assert nativo.startswith('dz/') and vanilla[nativo]==q['pin']
   loc.append(dict(modelo=nativo,pie=q['pie'],giro=q['yaw'],cabeceo=q['pitch'],geometria=GEOM in q['niveles']))
  dato=dict(modelo=info['modelo'],paquete=info['pbo'],niveles=n['lods'],lectura=p,vanilla=loc,puertas=a['puertas'],corredor=e,contactos=c,detalles=a['pruebas'],omitidos=info['omitidos'])
  if k in ('TO01','SL01','PU01','KR01'):
   esc=read(RES/(k+'-escaleras.json'))
   assert esc['odol']==n['sha'] and all(not x['sin_apoyo'] and x['techo']>=2 for x in esc['muestras'])
   assert esc['muestras'][0]['salto']<=.182
   dato['escalera']=esc
  if k=='KR01':
   tr=paso_escala()
   assert all(x['ancho']>.89 for x in tr)
   dato['paso_lateral_y_giro']=tr
  resultado[k]=dato
 pasos=[a for dato in resultado.values()for a in dato['corredor'].get('centro_cerrado',[])]
 piezas=[q for dato in resultado.values()for q in dato['vanilla']]
 contactos=sum(len(x['contactos']['candidatos'])for x in resultado.values())
 informe=dict(mapa=f['mapa'],mundo=f['mundo'],anterior=MP,materiales_de_juego=vanilla,modelos=resultado,resumen=dict(modelos=len(resultado),proxies=len(piezas),geometria=sum(q['geometria']for q in piezas),distintos=len(vanilla),puertas=len(pasos),hojas=sum(len(q['puertas'])for q in resultado.values()),cantos_apoyados=contactos,paso_minimo=min(q['paso_abierto']for q in pasos)*2,omitidos=sum(len(x['omitidos'])for x in resultado.values()),ahorro=sum(read(r/(k+'.json'))['ahorro']for k in KS)))
 narva=porton()
 assert paquetes[PG]==narva['pbo']
 informe['porton_narva']=narva
 informe['resumen'].update(dobles_once=informe['resumen']['hojas']-len(pasos),dobles_narva=1)
 print(informe['resumen'])
 save(r/'control.json',informe)
if __name__=='__main__':medir_lote(sys.argv[1])