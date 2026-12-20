from mezcla51 import *
from sMundo import nombre
from sBTaller import capaN,arena
def reconstruye(letra):
 assert letra=='U'
 idsN=list(map(int,read(D/'U/modificados.json')))
 nuevos=set(idsN)-set(map(int,read(D/'T/Riberas51-T.json')['modelos']))
 assert not nuevos
 root=D/letra
 pub=Path(r'E:\codex-tmp\baltic-51-1612\publicar\U')
 q=read(root/'Baltic-Riberas51.json')
 assert q['mapa']==sha(pub/q['fichero']) and q['padre']==A['mapa']
 src=pub.parent/'T/Riberas51-T.zip';h=read(src.with_suffix('.json'))
 assert h['mapa']==q['prefinal'] and sha(src)==h['sha256']
 cat=h['modelos']
 assert len(cat)==767 and len(q['modelos_leidos'])==229
 extra=h['materiales'].copy();updates={}
 with zipfile.ZipFile(src)as old:
  idx=json.loads(old.read('sha256.json'))
  assert len(idx)+1==len(old.namelist())==1583
  for k,a in cat.items():
   n=a['modelo']
   assert a['despues']==idx['odol/'+n] and a['fuente']==idx['mlod/'+n],(k,n)
  print('Base cotejada',len(cat),flush=True)
  for k,a in q['modelos_leidos'].items():
   n=a['modelo'];i=int(k)
   assert n==nombre(i)and a['antes']==code(data(model(i)))and ((i in nuevos and k not in cat and 'mlod/'+n not in idx)or(i not in nuevos and cat[k]['modelo']==n))
   if i not in idsN:
    assert idx['mlod/'+n]==a['mlod']and idx['odol/'+n]==a['despues']
    continue
   if i in hcat:
    assert hcat[i]['compiled']==a['antes']
    if 'fuenteJ'in a:assert hcat[i]['sha']==a['fuenteJ']
   for prefix,b,key in [('mlod/',root/'project/tramos'/Path(n).name,'mlod'),('odol/',root/'native/output'/Path(n).name,'despues')]:
    assert a[key]==sha(b)
    updates[prefix+n]=b
   cat[k]=dict(modelo=n,id=i,antes=a['antes'],despues=a['despues'],fuente=a['mlod'],previo=model(i),serie=a.get('serie','riberas')+'-'+letra)
  for n,prefix,key in [(mat,'rvmat/','rvmat'),(mask,'paa/','mascara'),(capaN,'rvmat/','ligera'),(arena,'rvmat/','arena')]:
   k=prefix+n[len(world)+1:]
   assert k in idx
   b=root/'project'/n
   assert sha(b)==q['mezcla'][key]
   updates[k]=b;extra[k]=dict(ruta=n,sha256=sha(b))
  assert len(cat)==767 and len(updates)==2*len(idsN)+4
  layers=q['capas_T']['archivos']
  for n,m in layers.items():
   k='paa/'+n[len(world)+1:]
   assert idx[k]==m['resultado']
   b=root/'project'/n
   assert sha(b)==m['resultado']
   updates[k]=b;extra[k]=dict(ruta=n,sha256=sha(b))
  for key,hash0 in idx.items():
   if key.startswith(('rvmat/','paa/')) and key not in extra:
    n=world+'/'+key.split('/',1)[1]
    assert code(data(n))==hash0,(key,n)
    extra[key]=dict(ruta=n,sha256=hash0)
  assert len(extra)==48
  dst=pub/('Riberas51-'+letra+'.zip')
  assert set(idx).isdisjoint({'sha256.json'})
  def item0(n):
   x=zipfile.ZipInfo(n,(2026,12,16,12,0,0));x.compress_type=zipfile.ZIP_DEFLATED;x._compresslevel=3
   return x
  current={}
  if not dst.is_file():
   with zipfile.ZipFile(dst,'x') as out:
    for n in sorted(set(idx)|set(updates)):
     if n in updates:b=updates[n].read_bytes()
     else:
      b=old.read(n);assert code(b)==idx[n]
     current[n]=code(b);out.writestr(item0(n),b)
    out.writestr(item0('sha256.json'),json.dumps(current,indent=2).encode())
  else:
   current.update(idx);current.update({n:sha(b)for n,b in updates.items()})
 assert len(current)==len(idx)==1582
 assert all(current[key]==rec['sha256']for key,rec in extra.items())
 with zipfile.ZipFile(dst)as new:
  assert sorted(new.namelist())==sorted([*current,'sha256.json'])
  assert json.loads(new.read('sha256.json'))==current
  for n,x in current.items():
   with new.open(n) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==x,n
  assert len(set(a['modelo']for a in cat.values()))==767
  for k,a in cat.items():
   n=a['modelo'];assert current['mlod/'+n]==a['fuente'] and current['odol/'+n]==a['despues']
 res=dict(sha256=sha(dst),mapa=q['mapa'],base=q['padre'],archivo_anterior=h['sha256'],modelos=cat,materiales=extra,control=f'{len(current)} entradas cotejadas con sus fuentes y releídas en el ZIP.')
 save(dst.with_suffix('.json'),res)
 save(root/dst.with_suffix('.json').name,res)
 print('Edición',dst.name,res['sha256'],dst.stat().st_size,len(cat))
if __name__=='__main__':reconstruye(sys.argv[1])
