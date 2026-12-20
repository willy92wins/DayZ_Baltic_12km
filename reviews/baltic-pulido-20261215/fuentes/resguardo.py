from conservar import *
stage=P/'remate'
store=R/'edicion'
ver=read(root/'Baltic-Ribera.json')
assert sha(O/'Baltic-Ribera.zip')==ver['mapa']
for k in ['mundo','corriente','agua']:
 for n in ('datos.json','comparacion.json','inspeccion.json','capas.json','Baltic-Ribera.json'):
  f=stage/k/n
  if f.is_file():transfer(f,proof/'remate'/k/n)
transfer(stage/'retoque.json',proof/'remate/retoque.json')
src=store/'definitivos.zip';dst=store/'Ribera.zip'
assert sha(src)==read(store/'entrega.json')['sha256']
edits=read(stage/'retoque.json');assert len(edits)==16
p=ver['modelos_leidos']
rows={k:v for t in ['mundo','corriente','agua'] for k,v in read(stage/t/'datos.json').items()}
assert set(p)==set(rows)
pins={}
def add(n,raw,pin):
 assert n not in pins and code(raw)==pin
 pins[n]=pin
 target.writestr(zipfile.ZipInfo(n,(2026,12,15,16,0,0)),raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=4)
with zipfile.ZipFile(src)as old,zipfile.ZipFile(dst,'x',zipfile.ZIP_DEFLATED)as target:
 for key,r in p.items():
  n=r['modelo'];name=Path(n).name
  for pref,sub,pin in [('mlod','project/tramos',rows[key]['mlod']),('odol','native/output',r['despues'])]:
   entry=pref+'/'+n
   b=(stage/sub/name).read_bytes()if key in edits else old.read(entry)
   add(entry,b,pin)
 for name,h in read(stage/'mundo/capas.json').items():
  add('paa/'+name,old.read('paa/'+name),h['despues'])
 target.writestr('sha256.json',enc(pins))
with zipfile.ZipFile(dst)as z:
 assert len(z.namelist())==1+2*len(p)+2
 for n,pin in pins.items():assert code(z.read(n))==pin
result=dict(archivo=dst.name,sha256=sha(dst),mapa=ver['mapa'],modelos=len(p),capas=2,bytes=dst.stat().st_size)
write(store/'Ribera.json',enc(result));print(result,flush=True)
