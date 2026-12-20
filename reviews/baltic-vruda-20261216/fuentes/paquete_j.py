from contraste import *
import mmap,copy
def paquete(root):
 assert root.resolve()==root and root.parent==D and len(root.name)<=3
 plan=read(root/'comparado.json');colors=read(root/'mezcla.json')
 assert set(map(int,plan))==set(siteids)
 mods={model(i):root/'native/output'/Path(model(i)).name for i in siteids}
 for i in siteids:
  row=plan[str(i)];assert row['antes']==code(data(model(i))) and row['despues']==sha(mods[model(i)])
  if i==19394389:
   check=read(root/'salida.json')
   assert check['id']==i and check['resultado']==row['despues'] and check['mlod']==row['mlod'] and row['ajuste_seco_verificado']
   assert check['apoyo_y_vista_iguales'] and check['bloque_memoria_igual'] and row['huella_agua_identica']
   assert all(v['cambios_humedos']==0 and v['margen_hasta_agua_m']>.95 for v in check['superficie'].values())
  else:assert row['roadway_por_material'] and row['mlod_no_visual_identico'] and row['caras_visuales_iguales']
 assert sha(root/'project'/mat)==colors['rvmat']and sha(root/'project'/mask)==colors['mascara']
 mods.update({s:root/'project'/s for s in (mat,mask)})
 dst=root/'Baltic-Vruda.zip'
 aux={};delta={};pins={};used=set()
 assert sum(p.stat().st_size for p in D.rglob('*') if p.is_file())+2400*1024**2<8*1024**3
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
       x=u[n];assert code(memoryview(new)[x.offset:x.offset+x.size])==A[key]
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
 q.update(fecha='2026-12-16',estado='Transición de la grava en nueve vistas y encuentro seco del talud del Vruda. Revisión privada. Malla pendiente.',fichero=dst.name,padre=A['mapa'],mapa=sha(dst),bytes=dst.stat().st_size,archivos=pins,zip_releido=True,probado_en_cliente=False,probado_en_servidor=False,pbo=aux,modelos_leidos=plan,mezcla=colors)
 prev=read(D/'I/Baltic-Vruda.json')
 assert prev['mapa']=='abf93fc279ef99821a3f21539a97f8363875f3be4afa4e23728e9381bb16bba0'
 diff=[name for name,h in pins.items()if prev['archivos'][name]!=h]
 assert len(diff)==1 and aux[diff[0]]['namespace']=='baltic_stream_pilot'
 q.update(intermedio=prev['mapa'],ajuste_seco=read(root/'salida.json'))
 save(dst.with_suffix('.json'),q)
 wr=root/'baltic_trial.wrp'
 if not wr.exists():os.link(B/wr.name,wr)
 assert sha(wr)==q['mundo']
if __name__=='__main__':paquete(D/sys.argv[1])
