from mezcla51 import *
def reconstruye(letra):
 assert letra.isalpha() and len(letra)==1
 root=D/letra
 q=read(root/'Baltic-Riberas51.json')
 assert q['mapa']==sha(root/q['fichero']) and q['padre']==A['mapa']
 h=read(archive.with_suffix('.json'))
 assert h['mapa']==q['padre'] and sha(archive)==h['sha256']
 cat=h['modelos']
 assert len(cat)==652 and len(q['modelos_leidos'])==156
 expected=len(set(cat)|set(q['modelos_leidos']))
 extra=h.get('materiales',{}).copy();updates={}
 with zipfile.ZipFile(archive)as old:
  idx=json.loads(old.read('sha256.json'))
  assert len(idx)+1==len(old.namelist())==1349
  for k,a in cat.items():
   n=a['modelo']
   assert a['despues']==idx['odol/'+n]==code(data(n)),(k,n)
   f=idx['mlod/'+n];assert f==a.get('fuente',f)
   a.update(fuente=f,id=int(k))
  print('Base cotejada',len(cat),flush=True)
  for k,a in q['modelos_leidos'].items():
   n=a['modelo'];i=int(k)
   assert n==model(i) and a['antes']==code(data(n))
   if i in hcat:
    assert hcat[i]['compiled']==a['antes']
    if 'fuenteJ'in a:assert hcat[i]['sha']==a['fuenteJ']
    if 'original'in a:assert hcat[i]['sha']==a['original']
   for prefix,b,key in [('mlod/',(root if 'prefinal'in a else D/'K2')/'project/tramos'/Path(n).name,'mlod'),('odol/',root/'native/output'/Path(n).name,'despues')]:
    assert a[key]==sha(b)
    updates[prefix+n]=b
   cat[k]=dict(modelo=n,id=i,antes=a['antes'],despues=a['despues'],fuente=a['mlod'],previo=n,serie=a.get('serie','riberas')+'-'+letra)
  for n,prefix,key in [(mat,'rvmat/','rvmat'),(mask,'paa/','mascara')]:
   k=prefix+n[len(world)+1:];assert k not in idx
   b=root/'project'/n
   assert sha(b)==q['mezcla'][key]
   updates[k]=b;extra[k]=dict(ruta=n,sha256=sha(b))
  assert len(cat)==expected and len(updates)==314
  for k in idx:
   if k.startswith('paa/'):assert idx[k]==code(data(world+'/'+k[4:])),k
  dst=root/('Riberas51-'+letra+'.zip')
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
 assert len(current)==1348+2*(expected-652)+2
 with zipfile.ZipFile(dst)as new:
  assert sorted(new.namelist())==sorted([*current,'sha256.json'])
  assert json.loads(new.read('sha256.json'))==current
  for n,x in current.items():
   with new.open(n) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==x,n
  assert len(set(a['modelo']for a in cat.values()))==expected
  for k,a in cat.items():
   n=a['modelo'];assert current['mlod/'+n]==a['fuente'] and current['odol/'+n]==a['despues']
 res=dict(sha256=sha(dst),mapa=q['mapa'],base=q['padre'],archivo_anterior=h['sha256'],modelos=cat,materiales=extra,control=f'{len(current)} entradas cotejadas con sus fuentes y releídas en el ZIP.')
 save(dst.with_suffix('.json'),res)
 print('Edición',dst.name,res['sha256'],dst.stat().st_size,len(cat))
if __name__=='__main__':reconstruye(sys.argv[1])
