from ribazos_x import *
md=mdw
import shutil,re
archivo=Path(os.environ['RECORRIDO'])
def put(p,q,expect=None):
 assert p.is_file()and not p.is_symlink() and (q.is_relative_to(archivo) or q.is_relative_to(O))
 q.parent.mkdir(exist_ok=True,parents=True)
 if not q.exists():
  with p.open('rb') as src,q.open('xb') as z:shutil.copyfileobj(src,z,4*1024**2)
 assert sha(q)==sha(p) and (not expect or sha(q)==expect),q
def editable(box,dest):
 q=D/box;meta=read(q/'Baltic-Recorrido.json');rows=read(q/'grupo.json')
 z,index=editW();changes={}
 assert sha(ent/'edicion/Natural-W.zip')==read(ent/'edicion/Natural-W.json')['sha256']
 for k,r in rows.items():
  for prefix,kind,field in [('mlod/',True,'sha'),('odol/',False,'compiled')]:
   f=arch(r,kind);key=prefix+r['name'];assert key not in changes
   assert sha(f)==r[field]
   changes[key]=f
   if int(k) in registro:assert key in index
   else:
    assert key not in index
    assert 'path'in r or (model(int(k))==r['name'] and meta['modelos_leidos'][k]['antes']==code(actualW(int(k))))
 for k,r in meta['capas'].items():
  f=q/'layers'/Path(k).name;assert sha(f)==r['despues']
  changes['paa/'+k.removeprefix(world+'/')]=f
 dest.parent.mkdir(exist_ok=True,parents=True)
 keys=sorted(set(index)|set(changes))
 assert len([k for k in keys if k.startswith('mlod/')])==len(set(registro)|set(map(int,rows)))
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
 save(dest.with_suffix('.json'),dict(sha256=sha(dest),mapa=meta['mapa'],base=md['mapa'],modelos={str(i):row for i,row in registro.items()}|meta['modelos_leidos'],control='Todas las entradas se han cotejado con sus fuentes.'))
def cerrar(box,tag):
 root=D/box
 q=read(root/'Baltic-Recorrido.json');edit=archivo/'edicion'
 editable(box,edit/('Recorrido-'+tag+'.zip'))
 put(root/'edicion.npz',edit/'alturas-y-plantas.npz',q['terreno']['edicion'])
 for ext in ('.json','.zip'):
  f=root/('Baltic-Recorrido'+ext);put(f,O/f.name,q['mapa'] if ext=='.zip'else None)
def documentar(box,letters):
 k=archivo/'evidencia';f=archivo/'fuentes'
 for p in (D/box).glob('*.json'):put(p,k/p.name)
 for serie in set(r['serie']for r in read(D/box/'grupo.json').values()):
  for p in (D/serie).iterdir():
   if p.suffix in ('.log','.json'):put(p,k/serie/p.name)
 for p in D.iterdir():
  if not p.is_file()or re.fullmatch('q[0-9]+[.]py',p.name):continue
  if p.suffix in ('.py','.html','.cjs','.json'):put(p,f/p.name)
 for letter in letters:
  name='visita'+letter;d=D/name
  for p in d.rglob('*'):
   if p.suffix.lower() in ('.json','.jpg','.py','.log','.zip','.jsonl'):put(p,archivo/name/p.relative_to(d))
 for n in ('laderas.png','resultado.png','orillas4.png','recorrido-web-1440.png','recorrido-web-390.png','recorrido-sectores.png','relieve-5.png','perfil-relieve-3.png','perfil-relieve-10.png','perfil-relieve-11.png','perfil-relieve-12.png','3d-0foto.png','3d-0reset.png','3d-1reset.png','3d-2reset.png'):
  if (D/n).is_file():put(D/n,k/n)
if __name__=='__main__':
 if sys.argv[1]=='entrega':cerrar(*sys.argv[2:])
 else:documentar(*sys.argv[2:])
