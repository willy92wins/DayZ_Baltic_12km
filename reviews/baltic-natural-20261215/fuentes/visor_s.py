from rio import *
import libro,copy,base64,sys
def cargar(letter):
 k=D/('visita'+letter)
 p=read(k/'geo-views.json');pin=p['pin'];job=pin[:12];plan=k/('mini-'+job+'.json')
 assert sha(plan)==pin
 a=read(plan);assert p['package']==a['graph']['package']
 check=read(k/'recibos'/(job+'.json'));car=k/('short-views-'+job)
 files=libro.sample(k,job)
 close=read(car/'close.json');assert close['released']['ok'] and not close['ownedAlive'] and close['post_check']['matching']==0
 rec=dict(visita=letter,paquete=p['package'],tarea=pin,wrp=a['graph']['wrp'],pbo=a['graph']['addons'],sitios=list(files),solicitadas=len(a['mission']['views']),cierre=check['verdict'],mcp=close['post_check'],gracia=close['close']['graceful'],recibo=sha(k/'recibos'/(job+'.json')))
 return files,rec
def armar(box,letters):
 orig=O/'Baltic-Relieve-Fotos';doc=read(orig/'indice.json');assert doc['package']==md['mapa']
 meta=read(D/box/'Baltic-Natural.json')
 doc.update(package=meta['mapa'],date='15 dic 2026')
 dest=O;photos=dest/'Baltic-Natural-Fotos'
 by={s['id']:s for s in doc['items']}
 paths={};visits=[]
 for item in doc['items']:
  for f in item['frames']:
   p=orig/f['file'];assert sha(p)==f['sha']
   paths[f['sha']]=p
 assert len(paths)==222
 keys=['T106B','T106','T107N','T105','ORE1','ORER','OR113']
 for letter in letters:
  a,r=cargar(letter);visits.append(r)
  print(letter,len(a),r['cierre'])
  for k,f in a.items():
   assert f['sha']not in paths and k in keys
   paths[f['sha']]=Path(f['path'])
   lab='Natural' if f['package']==meta['mapa']else 'Visita '+letter
   row=dict(label=lab,version=f['package'][:8],**{t:v for t,v in f.items()if t not in ('path','source')})
   if k not in by:
    assert k in ('T107N','ORER')
    sector,title=('Tigoda','Tigoda · Desde el norte')if k=='T107N'else('Lyuta y Orédezh','Orédezh · Aguas abajo')
    by[k]=dict(id=k,title=title,sector=sector,target=f['target'],frames=[])
   by[k]['frames'].insert(0,row)
 assert visits[-1]['paquete']==meta['mapa']and visits[-1]['pbo']==meta['archivos']
 assert set(keys)==set(k for v in visits for k in v['sitios'])
 caption=read(D/'notas_s.json')
 doc['items']=[by[k]for k in keys]+[s for k,s in by.items()if k not in keys]
 for i,item in enumerate(doc['items'],1):
  item['current']=item['id']in keys
  if item['current']:
   item['note']=caption[item['id']]
   hist=next((j for j,f in enumerate(item['frames']) if f['package'] not in {v['paquete'] for v in visits}),None)
   if hist:
    item['frames'][hist]['label']='Antes'
   item['compare']=hist or 1
   for frame in item['frames'][1:]:
    if frame['label'] in ('Visita U','Visita V'):frame['label']=frame['label'].replace('Visita','Intermedia')
  for j,f in enumerate(item['frames']):
   assert f['site']==item['id']
   nm='' if not j else f"-{f['version']}-{j}"
   f['file']=f"{i:02d}-{item['id']}{nm}.jpg"
  assert len({f['label']for f in item['frames']})==len(item['frames']),item['id']
 photos.mkdir(exist_ok=True)
 for item in doc['items']:
  for f in item['frames']:libro.write(photos/f['file'],paths[f['sha']].read_bytes())
 save(dest/'Baltic-Natural-Visitas.json',dict(mapa=meta['mapa'],sesiones=visits,mundo=meta['mundo'],malla=meta['malla'],malla_de=meta['malla_generada_con_mundo'],malla_actual=False,alcance='Visita visual. Las fotos anteriores proceden del índice de Relieve y conservan sus huellas y versiones. La toma histórica fuera de tiempo de ORE3 figura como incidencia.',indice_anterior=sha(orig/'indice.json')))
 files=[f for a in doc['items']for f in a['frames']]
 assert len(files)==len(paths)==222+sum(len(v["sitios"]) for v in visits) and len({f['file']for f in files})==len(files)
 cat=photos/'indice.json';cat.write_bytes(libro.enc(doc))
 album=dest/'Baltic-Natural-Fotos.zip'
 with zipfile.ZipFile(album,'w',zipfile.ZIP_STORED)as z:
  for f in files:z.write(photos/f['file'],f['file'])
  z.write(cat,'indice.json')
 with zipfile.ZipFile(album)as z:
  for f in files:assert code(z.read(f['file']))==f['sha']
 print(len(files),'fotos verificadas',len(doc['items']),'puntos',sum(a['frames'][0]['package']==meta['mapa']for a in doc['items']),'de entrega')
 for f in files:f['src']='data:image/jpeg;base64,'+base64.b64encode((photos/f['file']).read_bytes()).decode('ascii')
 template=(D/'natural.html').read_text('utf8');assert template.count('__DATA__')==1
 (dest/'Baltic-Natural.html').write_text(template.replace('__DATA__',json.dumps(doc,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')),encoding='utf8')


if __name__=='__main__':armar(*sys.argv[1:])
