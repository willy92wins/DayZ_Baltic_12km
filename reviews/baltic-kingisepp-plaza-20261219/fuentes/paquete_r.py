"""Entorno de Kingisepp. Delta cerrado sobre el mapa 8b6e3bb4 y lectura completa del ZIP."""
import plaza as pk
import paquete_k as p
from lote_k import *
from material_k import PREFIJO
from distrito_pbo import bloques
p.ANT=pk.A
def delta(root,prueba,lote,comparacion,piso):
 a=read(prueba/'obra.json')
 assert a['lote_exterior']==sha(lote/'pieza.json')
 for name in ['recorridos','vereda','paseo']:
  assert read(prueba/(name+'.json'))['geometria']==a['geometria']
 eq=read(comparacion/'equivalente.json')
 wr=read(comparacion/'wrp.json')
 assert eq['actual']==wr['wrp']and eq['objetos']==24609 and wr['base']==eq['base']==pk.A['mundo']
 assert eq['indice']==wr['ajuste_plaza']and eq['indice']['bytes_modificados']==1 and eq['indice']['indice']==36427
 assert wr['wrp']==sha(comparacion/'final'/WRP) and wr['alturas']==pk.A['terreno']['alturas'] and wr['red']==pk.A['terreno']['red']
 assert eq['ahora']==sha(comparacion/'intervencion/nativo/output'/WRP)
 repo={};nuevos=read(pk.D0/'registro_kingisepp.json')
 assert sha(pk.D0/'registro_kingisepp.json')==sha(pk.E/'registro_kingisepp.json')
 entradas=read(pk.VENTANA/'seleccion.json')['nuevos']
 for t,o,s in zip(nuevos,a['nuevos'],entradas,strict=True):
  assert t['ref']==o['ref'] and t['id']==o['id'] and dict(s,sha=o['sha'])==o
  # Matriz real binarizada del padre. En mobiliario del barrio hay redondeo de 2.4e-7.
  assert t['matrix']==o['matrix'] or (o['ref'].startswith('P')and max(abs(np.asarray(t['matrix'])-o['matrix']))<.00000025)
  if t['ref']in ADIC:
   assert eq['sustituciones'][t['path']]==[o['sha'],t['sha']]
   t['sha']=o['sha']
   path=lote/'native/output'/Path(t['path']).name
   assert sha(path)==t['sha']
   repo[t['path'][len(WORLD)+1:]]=path
  else:assert t['sha']==o['sha']
 save(root/'registro_kingisepp.json',nuevos)
 a=read(piso/'capas.json')
 assert a['antes']==pk.ID0 and a['union']==240 and len(a['capas'])==8
 with (pk.BD/PBO).open('rb') as f:
  ta=table(pk.BD/PBO)[1]
  for n,s in a['capas'].items():
   assert n.startswith('data/layers/') and n.endswith('.paa')
   assert s['antes']==code(get(f,ta[n]))!=s['despues']==sha(piso/'capas'/n)
   repo[n]=piso/'capas'/n
 mat=pk.T/'barniz1'
 add={'kingisepp/barrio_ca.paa':mat/'materiales/barrio_ca.paa'}
 assert sha(next(iter(add.values())))==read(mat/'materia.json')['paa']['barrio_ca']['paa']
 assert len(repo)==10 and len(add)==1 and not (set(repo)|set(add))&{NM,WRP,'config.bin'}
 repo[WRP]=comparacion/'final'/WRP
 return repo,add
def registro(root,met):
 hitos=read(pk.D0/'Baltic-Hitos.json')
 assert hitos['mapa']==pk.ID0 and hitos['mundo']==met['terreno']['base'] and met['mundo']==met['terreno']['wrp']
 reg={q['ref']:q for q in read(root/'registro_kingisepp.json')}
 for t in hitos['lotes']:
  if t['id']not in ADIC.values():continue
  k=t['entorno']['ref']
  assert k in ADIC and ADIC[k]==t['id']
  t['entorno']=reg[k]
 for i,q in enumerate(hitos['entornos']):
  if q.get('ref')in ADIC:hitos['entornos'][i]=reg[q['ref']]
 for q in hitos['lotes']:
  if q['id']in ADIC.values():assert q['entorno']in hitos['entornos']
 hitos['kingisepp']['sha']=sha(root/'registro_kingisepp.json')
 hitos.update(mundo=met['mundo'],mapa=met['mapa'],actualiza=pk.ID0,padre=pk.ID0)
 assert len(hitos['integrados'])==6
 save(root/'Baltic-Hitos.json',hitos)
def armar(root,prueba,lote,comparacion,piso):
 root.mkdir(exist_ok=True,parents=True)
 repo,add=delta(root,prueba,lote,comparacion,piso)
 path=root/(pk.QNAME+'.zip')
 if not path.exists():
  print('Empaquetando',path,flush=True)
  with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as z:p.armar(z,repo,add,pk.BD)
 control={}
 files,tabla=p.auditar(path,repo,add,pk.BD,control)
 wr=read(comparacion/'wrp.json')
 assert control[WORLD+'/'+WRP]==wr['wrp']and control[WORLD+'/'+NM]==pk.A['malla'] and control[WORLD+'/config.bin']==pk.A['config']
 assert set(control[s['path']]for s in read(root/'registro_kingisepp.json')[:15])=={s['sha'] for s in read(root/'registro_kingisepp.json')[:15]}
 save(root/'contenido.json',control)
 print('Paquetes leídos, recursos',len(control),flush=True)
 met={k:pk.A[k]for k in ('malla','malla_generada_con_mundo','malla_corresponde_a_este_mundo','malla_sin_regenerar','navegacion','mundo','terreno','config','plantillas')}
 met.update(mundo=wr['wrp'],terreno=wr)
 met.update(unidad=pk.QNAME,fecha='2026-12-19',estado='candidato privado de entorno de Kingisepp',actualiza=pk.ID0,padre=pk.ID0,paquete_origen=pk.A['fichero'],mapa=firma(path),fichero=path.name,archivos=files,pbo=tabla,bytes=path.stat().st_size,zip_releido=True,probado_en_servidor=False,probado_en_cliente=False)
 save(root/pk.MAN,met)
 registro(root,met)
 print('Mapa',met['mapa'],met['bytes'],flush=True)
if __name__=='__main__':armar(*(pk.T/q for q in sys.argv[1:]))
