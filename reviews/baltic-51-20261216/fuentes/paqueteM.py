from contrastar51 import *
import mmap,copy
def deltas(root):
 base=D/'K2'
 prev=read(base/'comparado.json');edit=read(root/'compilados.json')
 assert len(edit)==4 and all(t['via']=='O-H'for t in edit.values())
 for k,r in edit.items():
  assert prev[k]['antes']==r['antes'] and prev[k]['despues']!=r['despues']
  assert max(r['bordes_m'])<.00004 and r['puerto_m']<.00004 and r['secciones']<500
  r['prefinal']=prev[k]['despues']
  r['serie']='doble51'
 for n in ('mundo.json','baltic_trial.wrp','rios.json','surcos.json','mezcla.json','project/'+mat,'project/'+mask):
  a,b=base/n,root/n;b.parent.mkdir(exist_ok=True,parents=True)
  if not b.exists():os.link(a,b)
  assert sha(a)==sha(b)
 for i,r in prev.items():
  if i in edit:continue
  name=Path(r['modelo']).name
  a=base/'native/output'/name;b=root/'native/output'/name
  if not b.exists():os.link(a,b)
  assert sha(a)==sha(b)==r['despues']
 for m in ['colision','rodadura']:
  before=read(D/(m+('-K' if m=='colision'else '-R2')+'.json'))
  after=read(root/(m+'-L.json'))
  for j,b in enumerate(before['rows']):
   a=after['rows'][j]
   if b['key']=='O-H':
    assert a['drive']['slope_change_pct'][0]<b['drive']['slope_change_pct'][0] and a['drive']['curvature_km'][0]<b['drive']['curvature_km'][0]
   else:assert a==b
 assert 'PerfWarning'not in(root/'native.log').read_text('latin1')
 plan={**prev,**edit}
 save(root/'comparado.json',plan)
 return list(map(int,plan))
def paquete(root):
 assert root.resolve()==root and root.parent==D and len(root.name)<=3
 siteids=deltas(root)
 wr=read(root/'mundo.json');assert wr['antes']==A['mundo'] and wr['despues']==sha(root/'baltic_trial.wrp')=='74eea8bf991cf639fedaea7b96ca0bb39f9136cd9e3f4546c3dd7de8e53902fd'
 assert len(read(root/'rios.json')['zonas'])==23
 plan=read(root/'comparado.json');colors=read(root/'mezcla.json')
 assert set(map(int,plan))==set(siteids)
 mods={model(i):root/'native/output'/Path(model(i)).name for i in siteids}
 for i in siteids:
  row=plan[str(i)];assert row['antes']==code(data(model(i))) and row['despues']==sha(mods[model(i)])
  assert row['mlod']==sha((root if 'prefinal'in row else D/'K2')/'project/tramos'/Path(model(i)).name)
 mods.update({world+'/baltic_trial.wrp':root/'baltic_trial.wrp'})
 assert sha(root/'project'/mat)==colors['rvmat']and sha(root/'project'/mask)==colors['mascara']
 mods.update({s:root/'project'/s for s in (mat,mask)})
 dst=root/'Baltic-Riberas51.zip'
 aux={};delta={};pins={};used=set()
 def volumen():
  d={}
  for p in D.rglob('*'):
   if p.is_file():
    s=p.stat();d[s.st_dev,s.st_ino]=s.st_size
  return sum(d.values())
 print('GiB iniciales',round(volumen()/2**30,3))
 assert volumen()+2060*1024**2<8*1024**3
 with zipfile.ZipFile(dst,'x') as out:
  for ns,(f,h,t,props) in tables().items():
   assert sha(f)==A['archivos'][f.name],f.name
   head=bytearray(h);prefix=ns+'/'
   alter={k[len(prefix):]:v for k,v in mods.items() if k.startswith(prefix)}
   fresh=sorted(alter.keys()-t.keys())
   assert set(fresh)==({mat[len(prefix):],mask[len(prefix):]} if ns==world else set())
   before={}
   for k,v in alter.items():
    if k in t:
     x=t[k]
     if x.original:struct.pack_into('<I',head,x.fields+4,v.stat().st_size)
     struct.pack_into('<I',head,x.fields+16,v.stat().st_size)
    used.add(prefix+k)
   assert head[-21:]==b'\0'*21
   head[-21:-21]=b''.join(n.encode('ascii')+b'\0'+struct.pack('<5I',0,0,0,0,alter[n].stat().st_size)for n in fresh)
   path=root/('new_'+f.name)
   assert not path.exists()
   with f.open('rb') as src,mmap.mmap(src.fileno(),0,access=mmap.ACCESS_READ)as original:
    assert original[-21:]==b'\0'+hashlib.sha1(memoryview(original)[:-21]).digest()
    with path.open('xb') as fh:
     digest=hashlib.sha1()
     def write(b):
      digest.update(b);fh.write(b)
     write(head)
     for n,x in t.items():
      if n in alter:
       before[n]=code(memoryview(original)[x.offset:x.offset+x.size])
       assert before[n]!=sha(alter[n]);write(alter[n].read_bytes())
      else:write(memoryview(original)[x.offset:x.offset+x.size])
     for n in fresh:write(alter[n].read_bytes())
     fh.write(b'\0'+digest.digest())
    with path.open('rb')as a,mmap.mmap(a.fileno(),0,access=mmap.ACCESS_READ)as new:
     hh,u,props2=pbo_table(a,len(new))
     assert hh==head and props==props2 and list(u)==list(t)+fresh
     assert new[-21:]==b'\0'+hashlib.sha1(memoryview(new)[:-21]).digest()
     for n,x in u.items():
      if n in alter:
       delta[prefix+n]=code(memoryview(new)[x.offset:x.offset+x.size])
       assert delta[prefix+n]==sha(alter[n])
      else:
       y=t[n];assert x.size==y.size
       for j in range(0,y.size,4<<20):
        end=min(y.size,j+(4<<20))
        assert original[y.offset+j:y.offset+end]==new[x.offset+j:x.offset+end]
     if ns==world:
      for n,key in [('navmesh/baltic_trial.nm','malla'),('baltic_trial.wrp','mundo')]:
       x=u[n];assert code(memoryview(new)[x.offset:x.offset+x.size])==(A[key]if key=='malla'else wr['despues'])
     pins[f.name]=code(new)
   aux[f.name]=dict(namespace=ns,padre=sha(f),ahora=pins[f.name],antes=before,modelos={k:delta[prefix+k]for k in alter},nuevos=fresh,conservados=len(t)-len(before),cabecera=code(head))
   print(f.name,pins[f.name][:10],len(before),len(fresh),aux[f.name]['conservados'],flush=True)
   info=zipfile.ZipInfo('@BalticPondShore/Addons/'+f.name,(2026,12,16,12,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info._compresslevel=4
   with path.open('rb')as src,out.open(info,'w')as writer:shutil.copyfileobj(src,writer,4<<20)
   assert path.resolve()==path and path.parent==root and path.name=='new_'+f.name and root.parent==D
   path.unlink()
 assert used==set(mods)==set(delta)
 with zipfile.ZipFile(dst) as z:
  assert z.namelist()==['@BalticPondShore/Addons/'+n for n in pins]
  for n,h in pins.items():
   with z.open('@BalticPondShore/Addons/'+n)as s:assert hashlib.file_digest(s,'sha256').hexdigest()==h
 print('ZIP',sha(dst),dst.stat().st_size,flush=True)
 q={k:copy.deepcopy(A[k]) for k in ('unidad','mundo','malla','malla_generada_con_mundo','malla_corresponde_a_este_mundo','malla_sin_regenerar','navegacion','terreno','capas')}
 q.update(fecha='2026-12-16',estado='Orillas, taludes y continuidad de rasante en los pasos a nivel. Revisión privada. Malla de navegación pendiente.',fichero=dst.name,padre=A['mapa'],mapa=sha(dst),bytes=dst.stat().st_size,archivos=pins,zip_releido=True,probado_en_cliente=False,probado_en_servidor=False,pbo=aux,modelos_leidos=plan,mezcla=colors)
 q['mundo']=q['terreno']['wrp']=wr['despues']
 q['terreno']['ajuste51']=wr
 q['malla_sin_regenerar']=True
 q['malla_corresponde_a_este_mundo']=False
 q['terreno']['procedencia_estudio_anterior']=q['padre']
 q['terreno']['alturas_previas']=q['terreno']['alturas']
 q['terreno']['nodos_modificados_en_esta_revision']=len(wr['nodos'])
 q['terreno']['cambio_de_cota']=wr['nodos']
 q['control_rios']=sha(root/'rios.json')
 q['control_pasos']=sha(root/'rodadura-L.json')
 q['control_colision']=sha(root/'colision-L.json')
 q['prefinal']=read(D/'K2/Baltic-Riberas51.json')['mapa']
 assert {k for k in pins if pins[k]!=read(D/'K2/Baltic-Riberas51.json')['archivos'][k]}=={'narva_trial.pbo'}
 save(dst.with_suffix('.json'),q)
 wr=root/'baltic_trial.wrp'
 if not wr.exists():os.link(B/wr.name,wr)
 assert sha(wr)==q['mundo']
if __name__=='__main__':paquete(D/sys.argv[1])
