from biomas import *
from package_approach_terrain import pbo_table
import mmap
def pbo(w,fn,mods,root):
 path=P/'origen'/fn
 assert sha(path)==nmeta['archivos'][fn]
 with path.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)as src:
  hd,t,props=pbo_table(f,len(src))
  pre=props['prefix'].replace('\\','/')+'/'
  files={k.removeprefix(pre):v for k,v in mods.items() if k.startswith(pre)}
  assert files
  if fn=='narva_trial.pbo':
   e=t['navmesh/baltic_trial.nm'];assert code(memoryview(src)[e.offset:e.offset+e.size])==nmeta['malla']
  fresh=sorted(set(files)-set(t))
  assert all(q.startswith('rl_')and q.endswith('.p3d') for q in fresh)
  for n,x in files.items():
   if n in t:
    e=t[n]
    if e.original:struct.pack_into('<I',hd,e.fields+4,x.stat().st_size)
    struct.pack_into('<I',hd,e.fields+16,x.stat().st_size)
  assert hd[-21:]==b'\0'*21
  hd[-21:-21]=b''.join(q.encode('ascii')+b'\0'+struct.pack('<5I',0,0,0,0,files[q].stat().st_size)for q in fresh)
  temp=root/('new_'+fn)
  before={};after={};digest=hashlib.sha1()
  with temp.open('xb') as out:
   def write(b):
    digest.update(b);out.write(b)
   write(hd)
   for n,e in t.items():
    if n in files:
     b=files[n].read_bytes();after[n]=code(b);before[n]=code(memoryview(src)[e.offset:e.offset+e.size])
     assert after[n]!=before[n],n
     write(b)
    else:write(memoryview(src)[e.offset:e.offset+e.size])
   for n in fresh:
    b=files[n].read_bytes();after[n]=code(b);write(b)
   out.write(b'\0'+digest.digest())
  with temp.open('rb')as f2,mmap.mmap(f2.fileno(),0,access=mmap.ACCESS_READ)as new:
   hh,u,p=pbo_table(f2,len(new))
   assert p==props and list(t)+fresh==list(u) and hd==hh
   assert new[-21:]==b'\0'+hashlib.sha1(memoryview(new)[:-21]).digest()
   for n,e in u.items():
    if n in files:
     assert code(memoryview(new)[e.offset:e.offset+e.size])==sha(files[n])==after[n]
    else:
     a=t[n];assert a.size==e.size
     for i in range(0,e.size,4194304):
      stop=min(e.size,i+4194304)
      assert src[a.offset+i:a.offset+stop]==new[e.offset+i:e.offset+stop]
   now=code(new)
  print(fn,'verificado',now[:10],len(files),len(fresh),flush=True)
  info=zipfile.ZipInfo('@BalticPondShore/Addons/'+fn,(2026,12,15,12,0,0))
  info.compress_type=zipfile.ZIP_DEFLATED;info._compresslevel=4
  with w.open(info,'w')as dst,temp.open('rb')as r:
   while chunk:=r.read(4194304):dst.write(chunk)
  assert temp.parent==root and temp.is_file()and temp.resolve()==temp and temp.name=='new_'+fn and root.is_relative_to(D)
  temp.unlink()
  return dict(namespace=pre[:-1],padre=nmeta['archivos'][fn],ahora=now,antes=before,modelos=after,nuevos=fresh,conservados=len(u)-len(files),cabecera=code(hd))
def run(name):
 root=D/name;assert root.resolve()==root and root.parent==D
 cert=read(root/'terreno.json');masks=read(root/'mascaras.json');cat=grupo()
 sec=read(root/'pases.json')
 assert all(v['seco']==0 for p in sec.values()for v in p.values())
 assert sha(root/'baltic_trial.wrp')==cert['wrp']
 mods={world+'/baltic_trial.wrp':root/'baltic_trial.wrp'}
 for k,r in masks.items():
  b=root/'layers'/Path(k).name;assert sha(b)==r['despues'] and code(data(k))==r['antes']
  mods[k]=b
 rows={}
 for i,r in cat.items():
  assert sha(arch(r))==r['compiled']and sha(arch(r,True))==r['sha']
  assert r['name'] not in mods;mods[r['name']]=arch(r)
  rows[i]=dict(modelo=r['name'],id=i,antes=code(raw(i)),despues=r['compiled'],fuente=r['sha'],previo=r['original'],serie=r['serie'])
 assert sorted([r['name']for r in cat.values()if 'path'in r])==cert['catalogo']
 save(root/'grupo.json',cat)
 zpath=root/'Baltic-Ribera.zip';pins={};addons={}
 with zipfile.ZipFile(zpath,'x')as w:
  for n in nmeta['archivos']:
   r=pbo(w,n,mods,root);pins[n]=r['ahora'];addons[n]=r
 assert sum(len(r['modelos'])for r in addons.values())==len(mods)
 with zipfile.ZipFile(zpath)as z:
  assert z.namelist()==['@BalticPondShore/Addons/'+n for n in pins]
  for n,h in pins.items():
   with z.open('@BalticPondShore/Addons/'+n)as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h
 print('ZIP',sha(zpath),zpath.stat().st_size)
 q=dict(unidad=nmeta['unidad'],fecha='2026-12-15',estado='Revisión visual de cauces, taludes y puentes. Uso privado. Malla pendiente.',fichero='Baltic-Relieve.zip',padre=nmeta['mapa'],mapa=sha(zpath),bytes=zpath.stat().st_size,archivos=pins,zip_releido=True,probado_en_cliente=False,probado_en_servidor=False,mundo=cert['wrp'],malla=nmeta['malla'],malla_generada_con_mundo=nmeta['malla_generada_con_mundo'],malla_corresponde_a_este_mundo=False,malla_sin_regenerar='Malla de la versión anterior incluida para revisión visual. Regenerar al terminar de editar el terreno.',navegacion=nmeta['navegacion'],pbo=addons,modelos_leidos=rows,terreno=cert,capas=masks,control_geometrico=sec)
 save(zpath.with_suffix('.json'),q)
if __name__=='__main__':run(sys.argv[1])
