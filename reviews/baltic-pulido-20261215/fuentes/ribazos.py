from fundir import *
def retoque(aux):
 types=aux/'project/tramos';types.mkdir(parents=True,exist_ok=False)
 for n in [material,world+'/streams/data/grava13_mask.paa']:
  f=aux/'project'/n;f.parent.mkdir(parents=True,exist_ok=True)
  raw=data(n);assert raw==(V/'proyecto04'/n).read_bytes()
  f.write_bytes(raw)
 changes=[zt,16823924,16824012]
 q=surface_distance();rows={}
 with zipfile.ZipFile(ref)as z:
  for i in changes:rows[i]=remap(z,i,types,q)
 save(aux/'datos.json',rows)
 compile_models(aux)
 with zipfile.ZipFile(ref)as z:
  for i in changes:
   n=rows[i]['modelo']
   print(validar(i,(aux/'native/output'/n).read_bytes(),inputbytes(z,i,'odol'),z)['modelo'],flush=True)
def integrar(aux,root):
 rows=read(root/'datos.json')
 for i,r in read(aux/'datos.json').items():
  assert i not in rows
  for sub in ['project/tramos','native/output']:
   f=aux/sub/r['modelo'];dst=root/sub/r['modelo']
   if not dst.exists():shutil.copyfile(f,dst)
   assert sha(f)==sha(dst)
  rows[i]=r
 save(root/'datos.json',rows)
if __name__=='__main__':
 aux=E/'mat03';main=E/'mat02'
 if not aux.exists():retoque(aux)
 if len(sys.argv)>1:integrar(aux,main)
