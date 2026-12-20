from contrastar51 import *
from sMundo import nombre,reemplazos
from sBTaller import arena,capaN
import mmap,copy
idsN=list(map(int,read(D/'V/modificados.json')))
baseM=Path(r'E:\codex-tmp\baltic-51-1612\publicar\U')
indiceM=read(D/'U/Riberas51-U.json')
def deltas(root):
 assert sha(baseM/'Riberas51-U.zip')==indiceM['sha256']
 plan=read(root/'comparado.json')
 assert len(plan)==229 and len(read(root/'invariantesT.json')['piezas_identicas'])==121
 assert read(root/'invariantesT.json')['mundo_T']==sha(root/'baltic_trial.wrp')
 assert read(root/'invariantesT.json')['alturas_en_los_cruces_identicas'] and len(read(root/'rios.json')['codo_bajo']['compilado'])==2
 assert all(not a[3]for side in read(root/'surcos.json').values()for arr in side.values()for a in arr)
 return list(map(int,plan))
def paquete(root):
 assert root.resolve()==root and root.parent==D and len(root.name)<=3
 siteids=deltas(root)
 wr=read(root/'mundo.json');assert wr['antes']==A['mundo'] and wr['despues']==sha(root/'baltic_trial.wrp')=='8e225e8af4d87a7928622f2105bd01c08c879de1fe9b89227f5ecba15220b5b8'
 assert len(read(root/'rios.json')['zonas'])==23 and not read(root/'rios.json')['orillas_finales']['excepciones']
 assert len(read(root/'rios.json')['orillas_finales']['piezas'])==31
 plan=read(root/'comparado.json');colors=read(root/'mezcla.json')
 assert set(map(int,plan))==set(siteids)
 mods={nombre(i):root/'native/output'/Path(nombre(i)).name for i in siteids}
 for i in siteids:
  row=plan[str(i)];assert row['antes']==code(data(model(i))) and row['despues']==sha(mods[nombre(i)])
  if i in idsN:assert row['mlod']==sha(root/'project/tramos'/Path(nombre(i)).name)
  else:assert row['mlod']==indiceM['modelos'][str(i)]['fuente']
 mods.update({world+'/baltic_trial.wrp':root/'baltic_trial.wrp'})
 assert sha(root/'project'/mat)==colors['rvmat']and sha(root/'project'/mask)==colors['mascara']
 extra=read(root/'orlasT.json')
 colors.update(ligera=extra['ligera'],arena=extra['arena'],recursos_arena=extra['recursos'])
 assert sha(root/'project'/arena)==colors['arena']
 assert sha(root/'project'/capaN)==colors['ligera']
 mods.update({s:root/'project'/s for s in (mat,mask,capaN,arena)})
 layers=read(root/'capas_T.json')
 for name,d in layers['archivos'].items():
  assert code(data(name))==d['origen']and sha(root/'project'/name)==d['resultado']
  mods[name]=root/'project'/name
 entrega=baseM.parent/'V';entrega.mkdir(exist_ok=True,parents=True)
 assert entrega.resolve()==entrega
 dst=entrega/'Baltic-Riberas51.zip'
 aux={};delta={};pins={};used=set()
 def volumen():
  d={}
  for p in D.rglob('*'):
   if p.is_file():
    s=p.stat();d[s.st_dev,s.st_ino]=s.st_size
  return sum(d.values())
 print('GiB iniciales',round(volumen()/2**30,3))
 assert volumen()+742*1024**2<8*1024**3 and shutil.disk_usage(entrega).free>8*1024**3
 with zipfile.ZipFile(dst,'x') as out:
  for ns,(f,h,t,props) in tables().items():
   assert sha(f)==A['archivos'][f.name],f.name
   head=bytearray(h);prefix=ns+'/'
   alter={k[len(prefix):]:v for k,v in mods.items() if k.startswith(prefix)}
   fresh=sorted(alter.keys()-t.keys())
   assert set(fresh)==({a[len(prefix):]for a in [mat,mask,capaN,arena]} if ns==world else {a[len(prefix):]for a in reemplazos.values()if a.startswith(prefix)})
   before={}
   for k,v in alter.items():
    if k in t:
     x=t[k]
     if x.original:struct.pack_into('<I',head,x.fields+4,v.stat().st_size)
     struct.pack_into('<I',head,x.fields+16,v.stat().st_size)
    used.add(prefix+k)
   assert head[-21:]==b'\0'*21
   head[-21:-21]=b''.join(n.encode('ascii')+b'\0'+struct.pack('<5I',0,0,0,0,alter[n].stat().st_size)for n in fresh)
   length=len(head)+sum(alter[n].stat().st_size if n in alter else t[n].size for n in list(t)+fresh)+21
   assert 0<length<1650*1024**2
   with f.open('rb') as src,mmap.mmap(src.fileno(),0,access=mmap.ACCESS_READ)as original:
    assert original[-21:]==b'\0'+hashlib.sha1(memoryview(original)[:-21]).digest()
    with mmap.mmap(-1,length)as fh:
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
     assert fh.tell()==length
     fh.seek(0)
     a=new=fh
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
     info=zipfile.ZipInfo('@BalticPondShore/Addons/'+f.name,(2026,12,16,12,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info._compresslevel=4
     fh.seek(0)
     with out.open(info,'w')as writer:shutil.copyfileobj(fh,writer,4<<20)
   aux[f.name]=dict(namespace=ns,padre=sha(f),ahora=pins[f.name],antes=before,modelos={k:delta[prefix+k]for k in alter},nuevos=fresh,conservados=len(t)-len(before),cabecera=code(head))
   print(f.name,pins[f.name][:10],len(before),len(fresh),aux[f.name]['conservados'],flush=True)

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
 q['integridad_cruces']=sha(root/'invariantesT.json')
 q['control_previo']=sha(root/'controlR.json')
 q['control_final']=sha(root/'orillasT.json')
 q['accesos']=read(root/'despeje.json')
 q['capas_T']=layers
 q['transiciones_V']=read(root/'orillasV.json')
 assert q['transiciones_V']['contacto_identico'] and q['transiciones_V']['mundo'] == q['mundo']
 q['prefinal']=read(D/'U/Baltic-Riberas51.json')['mapa']
 assert {k for k in pins if pins[k]!=read(D/'U/Baltic-Riberas51.json')['archivos'][k]}=={'baltic_water_v30.pbo','narva_trial.pbo'}
 save(dst.with_suffix('.json'),q)
 save(root/dst.with_suffix('.json').name,q)
 wr=root/'baltic_trial.wrp'
 assert sha(wr)==q['mundo']
 if not (entrega/wr.name).exists():shutil.copyfile(wr,entrega/wr.name)
 assert sha(entrega/wr.name)==q['mundo']
if __name__=='__main__':paquete(D/sys.argv[1])
