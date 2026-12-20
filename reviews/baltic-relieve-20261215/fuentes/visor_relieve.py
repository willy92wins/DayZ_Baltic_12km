from mapa import *
import libro,copy,base64,sys
def parcial(k,job):
 fol=k/('short-views-'+job);idx=read(fol/'huellas_parciales.json')
 assert read(k/'recibos'/(job+'.json'))['verdict']=='INCONCLUSIVE'
 plan=read(k/('mini-'+job+'.json'))
 for name,h in idx.items():assert sha(fol/name)==h
 inst=read(fol/'installed.json');assert inst['addons']==plan['graph']['addons'] and inst['files']==plan['mission']['files']
 run=read(fol/'run.json')['run_id']
 assert read(fol/'close.json')['run']==run
 rec=dict(run=run,files=idx)
 ev=[e for e in map(json.loads,(fol/'events.jsonl').read_bytes().splitlines())if e['event']=='IMAGE']
 result={}
 for s in plan['mission']['views']:
  f=libro.unpack(s,plan,fol,rec)
  if f:
   assert any(e['site']==s['id']and e['sha']==f['sha'] and e['candidate'] for e in ev)
   result[s['id']]=f
 assert len(result)==28
 return result
def cargar(letter):
 k=D/('visita'+letter)
 p=read(k/'geo-views.json');pin=p['pin'];job=pin[:12];plan=k/('mini-'+job+'.json')
 assert sha(plan)==pin
 a=read(plan);assert p['package']==a['graph']['package']
 check=read(k/'recibos'/(job+'.json'));car=k/('short-views-'+job)
 files=parcial(k,job) if letter=='P' else libro.sample(k,job)
 close=read(car/'close.json');assert close['released']['ok'] and not close['ownedAlive'] and close['post_check']['matching']==0
 rec=dict(visita=letter,paquete=p['package'],tarea=pin,wrp=a['graph']['wrp'],pbo=a['graph']['addons'],sitios=list(files),solicitadas=len(a['mission']['views']),cierre=check['verdict'],mcp=close['post_check'],gracia=close['close']['graceful'],recibo=sha(k/'recibos'/(job+'.json')))
 return files,rec
def bundle(box,letters,checkonly=False):
 orig=O/'Baltic-Union-Fotos';doc=read(orig/'indice.json')
 assert doc['package']==nmeta['mapa']
 meta=read(D/box/'Baltic-Ribera.json');doc.update(package=meta['mapa'])
 dest=O;photos=dest/'Baltic-Relieve-Fotos'
 by={s['id']:s for s in doc['items']}
 paths={};visits=[]
 for item in doc['items']:
  for f in item['frames']:
   p=orig/f['file'];assert sha(p)==f['sha']
   paths[f['sha']]=p
   if f['label']=='Entrega':f['label']='Unión'
   elif f['label']=='Última vista':f['label']='Visita anterior'
 assert len(paths)==114
 for ix,letter in enumerate(letters):
  a,r=cargar(letter);visits.append(r)
  print(letter,len(a),r['cierre'])
  for k,f in a.items():
   assert f['sha']not in paths
   paths[f['sha']]=Path(f['path'])
   lab='Relieve'if f['package']==meta['mapa']else 'Vuelta '+str(ix+1)
   row=dict(label=lab,version=f['package'][:8],**{t:v for t,v in f.items()if t not in ('path','source')})
   by[k]['frames'].insert(0,row)
 # Se muestra la última imagen de la visita incompleta en el historial y nunca como validación.
 fol=D/'visitaP'/'short-views-c88eebedd4aa'
 outlier,=[f for f in map(json.loads,(fol/'frames.jsonl').read_bytes().splitlines())if not f['stable_candidate']]
 assert outlier['site']=='ORE3' and not outlier['in_window']
 stray=fol/'images'/outlier['source'];h=sha(stray);assert h==outlier['sha'] and h not in paths
 where0=by['ORE3'];paths[h]=stray
 when=visits[1]['paquete']
 where0['frames'].append(dict(label='Fuera de tiempo',site='ORE3',version=when[:8],package=when,sha=h,run=outlier['run'],target=where0['target'],at=outlier['at'],feet=list(map(float,outlier['stage'].split(';')[3:6])),angle=outlier['feedback']['error_final_deg'],incidencia=True))
 if checkonly:return
 assert visits[-1]['paquete']==meta['mapa']and visits[-1]['pbo']==meta['archivos']
 assert len(set(k for v in visits for k in v['sitios']))==47
 caption=read(D/'pies.json')
 for i,item in enumerate(doc['items'],1):
  if item['id']in caption:item['note']=caption[item['id']]
  for j,f in enumerate(item['frames']):
   assert f['site']==item['id']
   nm='' if not j else f"-{f['version']}-{j}"
   f['file']=f"{i:02d}-{item['id']}{nm}.jpg"
  assert len({f['label']for f in item['frames']})==len(item['frames'])
 photos.mkdir(exist_ok=True)
 for item in doc['items']:
  for f in item['frames']:libro.write(photos/f['file'],paths[f['sha']].read_bytes())
 save(dest/'Baltic-Relieve-Visitas.json',dict(mapa=meta['mapa'],sesiones=visits,mundo=meta['mundo'],malla=meta['malla'],malla_de=meta['malla_generada_con_mundo'],malla_actual=False,alcance='Visita visual por PBO y ZIP verificados. El campo de procedencia de la malla de las plantillas de visita es heredado. Estas visitas no prueban la malla de navegación.',nota='La segunda vuelta se interrumpió en ORE3. Solo se incluyen como vistas válidas las 28 fotos anteriores, con puntería estable y hash cotejado por separado. La imagen de ORE3 fuera de tiempo se conserva en el historial y no cuenta como válida.'))
 files=[f for a in doc['items']for f in a['frames']]
 assert len(files)==len(paths)==115+sum(len(v["sitios"]) for v in visits) and len({f['file']for f in files})==len(files)
 cat=photos/'indice.json';cat.write_bytes(libro.enc(doc))
 album=dest/'Baltic-Relieve-Fotos.zip'
 with zipfile.ZipFile(album,'w',zipfile.ZIP_STORED)as z:
  for f in files:z.write(photos/f['file'],f['file'])
  z.write(cat,'indice.json')
 with zipfile.ZipFile(album)as z:
  for f in files:assert code(z.read(f['file']))==f['sha']
 print(len(files),'fotos verificadas',len(doc['items']),'puntos',sum(a['frames'][0]['package']==meta['mapa']for a in doc['items']),'de entrega')
 for f in files:f['src']='data:image/jpeg;base64,'+base64.b64encode((photos/f['file']).read_bytes()).decode('ascii')
 template=(D/'relieve.html').read_text('utf8');assert template.count('__DATA__')==1
 (dest/'Baltic-Relieve.html').write_text(template.replace('__DATA__',json.dumps(doc,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')),encoding='utf8')

if __name__=='__main__':bundle(sys.argv[1],sys.argv[2],len(sys.argv)>3)
