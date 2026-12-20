"""Compara el WRP del Tigoda y las 16.211 entradas del PBO que deben conservarse."""
from prueba13 import *
import math,struct,ast,shutil
import cauce13 as c
sys.path.insert(0,str(c.W/'tools/terrain'))
from package_approach_terrain import pbo_table,require,copy_bytes
ROOT=V/'mundo04'
PACK=c.H/'geo-paquete/pack.py'
NM='navmesh/baltic_trial.nm'
MAIN='narva_trial.pbo'
parent='877bfd463e30dbf639b4f4325573ee1763d25ed4bd086dc3c5e7a592caaa83c8'
def structural(f,h):
 # Solo necesitamos inspect_mesh del empaquetador anterior, no su pipeline GIS de construcción.
 assert sha(PACK)=='4100d11d3521009bb76511a28409b1fb3ea23ab2b1f9015c9bfbc132ce1d8315'
 astroot=ast.parse(PACK.read_bytes())
 fun,=[n for n in astroot.body if isinstance(n,ast.FunctionDef) and n.name=='inspect_mesh']
 ctx=dict(math=math,struct=struct,MIB=2**20,require=require,hashlib=hashlib)
 exec(compile(ast.Module(body=[fun],type_ignores=[]),str(PACK),'exec'),ctx)
 return ctx['inspect_mesh'](f,h)
def gen(part):
 file,evidence,plan,run=receipt('gen',part)
 assert evidence['package']==parent and run['request']['navmesh_data_server']
 assert sha(O/'Baltic-Tigoda.zip')==parent
 gen=get(file('generation/generation.json'));inv=get(file('invocation.json'))
 assert gen['inputs_unchanged'] and gen['returncode']==0 and gen['expected_format_version']==9
 assert gen['run_id']==evidence['run']==inv['run_id'] and not gen['failure_reasons'] and run['before']==inv['snap']
 assert gen['inputs']==inv['inputs'] and inv['wrp']==run['wrp']==WRP and gen['generator_sha256']==inv['generator']
 assert {Path(k).name:v for k,v in gen['inputs'].items()}==run['inputs']==plan['graph']['addons']
 mesh=file('generation/baltic_trial.nm')
 h=gen['navmesh_sha256']
 assert h==sha(mesh)==run['mesh']!=plan['graph']['navigation'] and gen['navmesh_bytes']==mesh.stat().st_size
 nav=structural(mesh,h)
 loc=ROOT/('nav13'+part);loc.mkdir(exist_ok=True)
 put(loc/'origen.json',enc(dict(verification=evidence,generated=nav,generation=run['generation'],file=str(mesh))))
 print('motor',h,nav['tiles'],nav['declared_polygons'],'RPT',evidence['rpt_matches'],flush=True)
 return loc,mesh,h
def reclassify(src,dest,info,source):
 # No se usa ningún desplazamiento de otra compilación. Misma regla local que en paso13.py 102-125.
 assert sha(src)==source and info==json.loads(enc(c.classify(src,c.native()))) and info['decks'] and info['donors']
 changes={}
 for row in info['shapes']:
  assert row['eligible'] and row['flags']==row['area']==1 and row['wet_share']>.60
  at=row['offset'];changes[at+28]=17;changes[at+31]=2
 assert len(changes)==2*len(info['shapes']) and changes
 def compare(writing):
  count=off=0
  with src.open('rb') as a, dest.open('xb'if writing else 'rb')as b:
   while chunk:=a.read(4<<20):
    buf=bytearray(chunk)
    for k,j in changes.items():
     if off<=k<off+len(buf):
      assert buf[k-off]==1;buf[k-off]=j;count+=1
    if writing:b.write(buf)
    else:assert b.read(len(buf))==buf
    off+=len(buf)
   assert off==src.stat().st_size and count==len(changes)
   if not writing:assert not b.read(1)
 if not dest.exists():compare(True)
 compare(False)
 check=c.classify(dest,c.native())
 assert not check['shapes'] and check['decks']==info['decks'] and check['donors']==info['donors']
 assert sha(src)==source
 return dict(parent=source,modified=sha(dest),bytes=dest.stat().st_size,edits=changes,classification=info)
def inspect(part):
 loc,mesh,h=gen(part)
 info=c.report(mesh)
 put(loc/'rio.json',enc(info))
def prepare(part,mode):
 loc=ROOT/('nav13'+part)
 rec=get(loc/'origen.json');mesh=Path(rec['file']);h=rec['generated']['sha256']
 assert sha(mesh)==h and rec['verification']['wrp']==WRP
 info=get(loc/'rio.json')
 if mode=='agua':
  final=loc/'baltic_trial.nm'
  meta=reclassify(mesh,final,info,h)
  put(loc/'cauce.json',enc(meta));nav=structural(final,meta['modified'])
 elif mode=='motor':
  final=mesh;nav=rec['generated']
 else:raise ValueError(mode)
 assert nav['tiles']==966289
 put(loc/'integrar.json',enc(dict(mesh=str(final),nav=nav,mode=mode,engine=h,part=part,wrp=WRP)))
 print(mode,nav['sha256'],nav['bytes'])
def snapshot(archive,pins,nmh,preview):
 # Snapshot the shipped PBO stream in the ZIP. Exclude only the actual navmesh and its two length fields.
 from zipfile import ZipFile
 with ZipFile(archive)as z:
  prefix='@BalticPondShore/Addons/'
  assert len(z.infolist())==3 and set(z.namelist())=={prefix+n for n in pins}
  for name in pins:
   if name!=MAIN:
    with z.open(prefix+name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==pins[name]
  ent=z.getinfo(prefix+MAIN)
  with z.open(ent)as f:
   hdr,table,pr=pbo_table(f,ent.file_size)
   assert len(table)==16212 and f.tell()==len(hdr)
   i=table[NM].fields
   normalized=hdr[:i+4]+hdr[i+8:i+16]+hdr[i+20:]
   retained=hashlib.sha256();tail=hashlib.sha1(hdr);pin=hashlib.sha256(hdr)
   for key,row in table.items():
    assert f.tell()==row.offset
    check=hashlib.sha256()
    if key==NM:
     copy_bytes(f,None,row.size,tail,pin,check)
     assert check.hexdigest()==nmh
    else:
     copy_bytes(f,None,row.size,tail,pin,retained,check)
     if key=='baltic_trial.wrp':assert check.hexdigest()==WRP
   end=f.read(21);assert end==bytes([0])+tail.digest() and not f.read(1)
   pin.update(end)
   assert pin.hexdigest()==pins[MAIN]
  return dict(header=code(normalized),prefix=pr['prefix'],payload=retained.hexdigest(),retained=len(table)-1)
def build(part):
 import paquete_norte as pk
 from zipfile import ZipFile,ZIP_DEFLATED
 before=checked(ROOT/'privado/verified.json','9b9dfd6cdfd0d44641826305f0b1bdd3a04c2dc421d37569e6ec5d3868608b36')
 verified=get(O/'Baltic-Tigoda.json')
 assert before['sha256']==parent==sha(Path(before['package']))==verified['mapa'] and verified['mundo']==WRP==before['wrp_sha256']
 where=ROOT/'final';src=get(ROOT/('nav13'+part)/'integrar.json')
 mesh=Path(src['mesh']);nav=src['nav']
 assert sha(mesh)==nav['sha256']!=before['navmesh'] and src['wrp']==WRP and nav['tiles']==966289
 assert sha(pk.root/'certified.wrp')==WRP
 where.mkdir(exist_ok=True)
 pkg=where/'Baltic-Cauce.zip'
 names=before['addon_sha256']
 original=snapshot(Path(before['package']),names,before['navmesh'],True)
 assert original['retained']==16211
 stamps={}
 if not pkg.exists():
  with ZipFile(pkg,'x',compression=ZIP_DEFLATED,compresslevel=5) as z:
   for ns,f in zip(pk.namespaces,pk.src):
    changes={k[len(ns)+1:]:v for k,v in pk.selected().items() if k.startswith(ns+'/')}
    if f.name==MAIN:changes.update({pk.MAP:pk.root/'certified.wrp',NM:mesh})
    stamps[f.name]=pk.build(f,ns,changes,z)
    print(f.name,stamps[f.name]['conservados'],stamps[f.name]['ahora'][:12])
  put(where/'contenido.json',enc(stamps))
 stamps=get(where/'contenido.json')
 assert set(stamps[MAIN]['modelos'])=={pk.MAP,NM} and stamps[MAIN]['modelos'][NM]==nav['sha256']
 pins={n:d['ahora']for n,d in stamps.items()}
 assert {n for n,h in names.items()if pins[n]!=h}=={MAIN}
 assert snapshot(pkg,pins,nav['sha256'],False)==original
 audit=dict(expected=sha(pkg),before=parent,different=[NM],retained=original['retained'],payload_combined=original['payload'],
      normalized_header=original['header'],old=before['navmesh'],new=nav['sha256'],wrp=WRP,zip_readback=True)
 meta=dict(sha256=audit['expected'],wrp_sha256=WRP,verified=True,regenerated=True,navmesh=nav['sha256'],addon_sha256=pins,
   package=str(pkg),zip_readback=True,road_models=get(V/'soportes15.json')['modelos_y_poses'],bytes=pkg.stat().st_size)
 put(where/'comparacion.json',enc(audit));put(where/'verified.json',enc(meta))
 print('entrega',audit['expected'],audit['retained'],nav['sha256'])
if __name__=='__main__':
 assert __debug__
 dict(inspect=inspect,prepare=prepare,build=build)[sys.argv[1]](*sys.argv[2:])
