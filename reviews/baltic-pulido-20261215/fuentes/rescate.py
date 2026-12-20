from libro import *
from pathlib import Path
src=Path(sys.argv[1])
p=Path(os.environ['PULIDO']);data=p/'edicion'
data.mkdir(parents=True,exist_ok=True)
m=read(P/'enlaces02/Baltic-Ribera.json')
refs=m['modelos_leidos'];index={}
dst=data/'modelos.zip'
# Modelos propios del mapa. Sólo MLOD y ODOL que han entrado en la entrega.
with zipfile.ZipFile(dst,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
 for tag in ['enlaces02','pilares01','canal01']:
  table=read(P/tag/'datos.json')
  for key,row in table.items():
   r=refs[key];nm=Path(r['modelo']).name;assert row['modelo']==nm
   label=tag if tag!='enlaces02'or row.get('vertedero')else 'caja03'
   for typ,sub,expected in [('mlod','project/tramos',row['mlod']),('odol','native/output',r['despues'])]:
    f=P/label/sub/nm
    if not f.exists():f=src/label/sub/nm
    raw=f.read_bytes();assert code(raw)==expected,(key,nm)
    name=typ+'/'+r['modelo'];assert name not in index
    index[name]=expected
    z.writestr(zipfile.ZipInfo(name,(2026,12,15,12,0,0)),raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=4)
   if len(index)%160==0:print(len(index)//2,flush=True)
  print(tag,len(table),flush=True)
 z.writestr('sha256.json',enc(index))
with zipfile.ZipFile(dst)as z:
 assert len(index)==2*len(refs)
 for n,pin in index.items():assert code(z.read(n))==pin
write(data/'recibo.json',enc(dict(archivo=dst.name,sha256=sha(dst),mapa=m['mapa'],modelos=len(refs),bytes=dst.stat().st_size)))
print(sha(dst),dst.stat().st_size,flush=True)
