from cartografia import *
def evaluar(root,visita):
 paquete=read(root/'Baltic-Poblacion.json')
 ruta=read(root/'recorrido.json')
 mini=read(visita/'geo-views.json');pin=mini['pin']
 recibo=visita/'recibos'/(pin[:12]+'.json')
 r=read(recibo)
 assert r['verdict']=='CLEAN_TERMINAL' and r['done'] and r['clean'] and not r['errors']
 assert r['job']==pin and r['terminal']=='END;'+str(len(ruta))
 ri=visita/('short-views-'+pin[:12]);ins=read(ri/'installed.json')
 assert ins['addons']==paquete['archivos'] and ins['job']==pin
 task=read(visita/('mini-'+pin[:12]+'.json'))
 assert task['graph']['wrp']==paquete['mundo']and task['graph']['navigation']==paquete['malla']and task['graph']['package']==paquete['mapa']
 assert task['graph']['addons']==ins['addons']and task['graph']['mod']==ins['mod']
 assert task['mission']['mission']==ins['mission']
 assert task['mission']['views']==[{k:v[k]for k in ('id','feet','target')} for v in ruta]
 index=read(ri/'index.json');cl=read(ri/'close.json')
 assert r['run']==index['run']==cl['run']==cl['close']['run_id']
 assert sha(ri/'index.json')==r['index_sha256'] and index['job']==pin
 assert cl['released']['ok']and cl['close']['run_retired']and not cl['ownedAlive'] and cl['self']['state']=='none'
 assert cl['post']['ok']and cl['post']['self']=='none'and not cl['post']['matching']and not cl['pending']and not cl['degraded']
 for n,huella in index['files'].items():assert sha(ri/n)==huella,n
 log=(ri/task['mission']['log']).read_text('utf8').splitlines()
 assert log[-1]==r['terminal']
 stage=[v for v in log if v.startswith('READY;')]
 finales=[v for v in log if v.startswith('LEAVE;')]
 registro=[json.loads(line)for line in (ri/'frames.jsonl').read_text('utf8').splitlines()]
 buenas=read(visita/'lecturas.json')
 ids=[v['id']for v in ruta]
 assert set(buenas)==set(ids)
 assert [v.split(';')[1]for v in stage]==ids==[v.split(';')[1]for v in finales]
 toma=[]
 for escena,ini,fin in zip(ruta,stage,finales,strict=True):
  k=escena['id'];sha0=buenas[k]['sha']
  m=[q for q in registro if q['site']==k and q['sha']==sha0 and q['stable_candidate']and q['in_window']and q['aim']and q['feedback']['converged']]
  assert m,(k,sha0)
  row=m[-1];assert row['run']==r['run']and row['stage']==ini
  foto=ri/'images'/row['source']
  assert sha(foto)==sha0 and 'images/'+row['source']in index['files']
  with Image.open(foto)as im:assert im.size==(1600,900)and im.format=='JPEG'
  def sitio(s):
   a=s.split(';');assert a[8:10]==['false','false']
   return matriz([a[3],a[6],a[5]])
  p=sitio(ini);p1=sitio(fin)
  assert norm(p-p1)<.07
  posibles=matriz([escena['feet'],*escena.get('alts',[])])
  j=int(np.argmin(norm(p-posibles)))
  assert norm(p-posibles[j])<.11,(k,p,posibles[j])
  toma.append(dict(id=k,nombre=escena['nombre'],loc=escena['loc'],sha=sha0,foto=str(foto),feet=posibles[j],target=escena['target'],alternativa=j,real=p,fin=p1,hora=row['at'],error_grados=row['feedback']['error_final_deg'],estable=True))
 assert len(set(q['sha']for q in toma))==len(ruta)
 resumen=dict(mapa=paquete['mapa'],mundo=paquete['mundo'],addons=ins['addons'],mod=ins['mod'],host=ins['host'],terminal=r['terminal'],run=r['run'],encargo=r['job'],recibo=sha(recibo),control=sha(ri/'installed.json'),registro=sha(ri/'index.json'),cierre=cl['close']['stop_method'],liberado=cl['released']['ok'],post=cl['post'],tomas=toma)
 print('visita',r['run'],r['terminal'],max(q['error_grados']for q in toma),[q['id']for q in toma if q['alternativa']])
 return resumen
