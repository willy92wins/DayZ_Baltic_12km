from rio import *
import shutil,re
archivo=Path(os.environ['NATURAL'])
def put(p,q,expect=None):
 assert p.is_file()and not p.is_symlink() and (q.is_relative_to(archivo) or q.is_relative_to(O))
 q.parent.mkdir(exist_ok=True,parents=True)
 if not q.exists():
  with p.open('rb') as src,q.open('xb') as z:shutil.copyfileobj(src,z,4*1024**2)
 assert sha(q)==sha(p) and (not expect or sha(q)==expect),q
def editable(box,dest):
 q=D/box;meta=read(q/'Baltic-Natural.json');rows=read(q/'grupo.json')
 z,index=editzip();changes={}
 assert sha(edit)==prec['sha256']
 for k,r in rows.items():
  for prefix,kind,field in [('mlod/',True,'sha'),('odol/',False,'compiled')]:
   f=arch(r,kind);key=prefix+r['name'];assert key not in changes
   assert sha(f)==r[field]
   changes[key]=f
   if int(k) in previstos:assert key in index
   else:
    assert key not in index
    assert 'path'in r or (model(int(k))==r['name'] and meta['modelos_leidos'][k]['antes']==code(actualR(int(k))))
 for k,r in meta['capas'].items():
  f=q/'layers'/Path(k).name;assert sha(f)==r['despues']
  changes['paa/'+k.removeprefix(world+'/')]=f
 dest.parent.mkdir(exist_ok=True,parents=True)
 keys=sorted(set(index)|set(changes))
 assert len([k for k in keys if k.startswith('mlod/')])==len(set(previstos)|set(map(int,rows)))
 def source(k):
  if k in changes:return changes[k].read_bytes()
  b=z.read(k);assert code(b)==index[k]
  return b
 if not dest.exists():
  with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as w:
   hashes={}
   for k in keys:
    b=source(k);hashes[k]=code(b);w.writestr(k,b)
   w.writestr('sha256.json',json.dumps(hashes,indent=2))
 with zipfile.ZipFile(dest)as w:
  pins=json.loads(w.read('sha256.json'));assert sorted(pins)==keys and len(w.namelist())==1+len(keys)
  for k in keys:assert pins[k]==code(w.read(k))==code(source(k))
 print(dest.name,Counter(k.split('/')[0] for k in keys),sha(dest),dest.stat().st_size)
 save(dest.with_suffix('.json'),dict(sha256=sha(dest),mapa=meta['mapa'],base=md['mapa'],modelos={str(i):row for i,row in previstos.items()}|meta['modelos_leidos'],control='Todas las entradas se han cotejado con sus fuentes.'))
def evidencias(boxes,letters,final=False):
 E=archivo/'evidencia';F=archivo/'fuentes'
 for a in boxes:
  d=D/a
  for p in d.glob('*.json'):put(p,E/a/p.name)
  for s in {r['serie'] for r in read(d/'grupo.json').values()}:
   for p in (D/s).iterdir():
    if p.suffix in ('.log','.json'):put(p,E/'series'/s/p.name)
 for letter in letters:
  tag='visita'+letter;d=D/tag
  for p in d.rglob('*'):
   if p.suffix.lower() in ('.json','.jpg','.py','.log','.zip','.jsonl'):put(p,archivo/tag/p.relative_to(d))
  put(D/('ruta'+letter+'.json'),F/('ruta'+letter+'.json'))
 if final:
  for p in D.iterdir():
   if not p.is_file() or p.name.startswith('qrecuperar') or re.fullmatch('q[0-9]+[.]py',p.name):continue
   if p.suffix in ('.py','.html','.cjs','.p3d') or p.name in ('local.json','notas_s.json','cotas.json'):put(p,F/p.name)
  for k in ['natural-web.json','Natural-laminas.json','natural-web-390.png','natural-web-1440.png',*[f'relieve-{i}.png' for i in range(4)]]:
   put(D/k,E/k)
def entrega(box):
 q=D/box/'Baltic-Natural.json';md=read(q)
 put(q.with_suffix('.zip'),O/'Baltic-Natural.zip',md['mapa'])
 put(q,O/'Baltic-Natural.json')
 print('Entrega',md['mapa'],sha(q))
if __name__=='__main__':
 op=sys.argv[1]
 if op=='editable':editable(sys.argv[2],archivo/'edicion'/(sys.argv[3]+'.zip'))
 if op=='ultimo':
  box=sys.argv[2];evidencias([box],sys.argv[3],True)
  entrega(box)
 if op=='visita':evidencias([sys.argv[2]],sys.argv[3])
 if op=='entrega':
  box=sys.argv[2];editable(box,archivo/'edicion'/('Natural-'+sys.argv[3][-1]+'.zip'))
  evidencias([box],sys.argv[3],True)
  entrega(box)
