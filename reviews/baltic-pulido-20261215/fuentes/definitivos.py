from libro import *
src=Path(sys.argv[1])/'mat02'
data=Path(os.environ['PULIDO'])/'edicion'
r=P/'acabado'
m=read(r/'agua/Baltic-Ribera.json')
refs=m['modelos_leidos'];index={}
dst=data/'definitivos.zip'
prev=read(data/'recibo.json')
assert sha(data/prev['archivo'])==prev['sha256']
changed=read(src/'datos.json')
assert set(changed)<=set(refs)
masks=read(r/'mundo/capas.json')
tables={}
for key in ('agua','corriente','mundo'):
 d=read(r/key/'datos.json');assert not (tables.keys()&d.keys())
 tables.update(d)
assert set(tables)==set(refs)
def add(name,raw,expected):
 assert name not in index and code(raw)==expected,(name,code(raw),expected)
 index[name]=expected
 z.writestr(zipfile.ZipInfo(name,(2026,12,15,15,0,0)),raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=4)
with zipfile.ZipFile(data/prev['archivo'])as base,zipfile.ZipFile(dst,'x',zipfile.ZIP_DEFLATED)as z:
 for key,t in tables.items():
  info=refs[key];nm=Path(info['modelo']).name;assert t['modelo']==nm
  for typ,sub,expected in [('mlod','project/tramos',t['mlod']),('odol','native/output',info['despues'])]:
   name=typ+'/'+info['modelo']
   raw=(src/sub/nm).read_bytes() if key in changed else base.read(name)
   add(name,raw,expected)
  if len(index)%160==0:print(len(index)//2,flush=True)
 for name,info in masks.items():
  add('paa/'+name,(r/'mundo/native/output'/Path(name).name).read_bytes(),info['despues'])
 z.writestr('sha256.json',enc(index))
with zipfile.ZipFile(dst)as z:
 assert len(index)==2*len(refs)+len(masks) and len(z.namelist())==1+len(index)
 assert json.loads(z.read('sha256.json'))==index
 for n,pin in index.items():assert code(z.read(n))==pin
write(data/'entrega.json',enc(dict(archivo=dst.name,sha256=sha(dst),mapa=m['mapa'],modelos=len(refs),capas=len(masks),bytes=dst.stat().st_size)))
print(sha(dst),dst.stat().st_size,flush=True)
