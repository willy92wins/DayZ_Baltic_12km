"""El paso fronterizo tiene dos hojas del mismo hueco. La terminal contigua tiene dos puertas separadas."""
from origen_v import *
from puertas_v import unir
from taller_v import *
from paridad_v import iguales,odol56
PR='baltic_narva'
PG=PR+'.pbo'
GATE='narva_fortified_gate_main.p3d'
J='doorstwin1'
def reparar(src):
 # Fuente recuperada con hash conocido. Solo el primer edificio en model.cfg y en la clase de vehículos.
 config=src/'config.cpp';model=src/'model.cfg'
 assert sha(config)=='ea7b11174874a12c72f2920ead7c608de0dc1d442fee956943fb4a59b1f1be30'
 assert sha(model)=='19da157782818288b1713ad2529892009c749c296a212e359dbfd00b78b08b01'
 assert sha(src/GATE)=='7d84536b1f84dfdd23e6b38504a9d20618f9d9d33afe04c525f84bf16e6616cd'
 v=config.read_text('utf-8-sig').splitlines(keepends=True)
 assert [v[n-1].strip()for n in (21,34,47,107,168,228,232)]==['class doors1','class doors2','};','class doors1','class doors2','};','class Land_Narva_Sign_Direction: HouseNoDestruct']
 assert ''.join(v[20:33])==''.join(v[33:46]).replace('doors2','doors1')
 assert ''.join(v[106:167])==''.join(v[167:228]).replace('doors2','doors1')
 door=''.join(v[20:33]).replace('doors1',J).replace('doorMetalGate','doorMetalTwinBig')
 zone=''.join(v[106:167]).replace('class doors1','class twin1').replace('"doors1"','"'+J+'"')
 output(config,''.join(v[:20])+door+''.join(v[46:106])+zone+''.join(v[228:]))
 a,b=model.read_text('utf-8-sig').split('class Narva_Sign_Direction:',1)
 a,n=re.subn('source="doors[12]"','source="'+J+'"',a)
 assert n==2
 output(model,a+'class Narva_Sign_Direction:'+b)
 with open(src/GATE,'rb')as f:m=py.P3D(f)
 unir(m,J,('doors1','doors2'))
 with open(src/GATE,'wb')as f:m.write(f)
 with open(src/GATE,'rb')as f:m._verify_against(py.P3D(f))
 return m
def fuente(d):
 src=d/'proyecto'/PR
 assert d.is_relative_to(T)and not d.exists()and d.resolve()==d
 with zipfile.ZipFile(B/'Baltic-Edicion.zip')as z:
  base='cuatro/autor/'+PR+'/'
  for n in z.namelist():
   if n.startswith(base)and not n.endswith('/'):
    sub=Path(n[len(base):])
    assert not sub.is_absolute()and '..'not in sub.parts
    if sub.name in ('config.cpp','model.cfg')or sub.parts[0]=='data':output(src/sub,z.read(n))
  output(src/GATE,z.read('mlod/'+PR+'/'+GATE))
 return src,reparar(src)
def crear(v):
 import _winapi
 assert re.fullmatch('v[0-9]{2}',v)
 d=T/'narva'/v;src,m=fuente(d)
 binarizado=d/'binarizado';stage=d/'stage'/PR;zipdir=d/'Addons';res=d/'maps'
 for p in (binarizado,stage,zipdir,res):p.mkdir(parents=True)
 project=src.parent;dz=project/'dz'
 _winapi.CreateJunction(str((DZ/'dz').resolve()),str(dz))
 assert dz.is_junction() and dz.samefile(DZ/'dz')
 try:
  exe=BIN/'Binarize/binarize.exe'
  cmd=f'"{exe}" -targetBonesInterval=56 -maxProcesses=1 -always -silent -addon="{project}" -textures="{res}" -binpath="{exe.parent}" "{src}" "{binarizado}" "{GATE}"'
  logrun(cmd,project,d/'binarizar.log')
 finally:
  if dz.is_junction() and dz.parent.resolve()==project and dz.samefile(DZ/'dz'):os.rmdir(dz)
 gate=stage/GATE;shutil.copyfile(next(binarizado.rglob(GATE)),gate)
 logrun([BIN/'CfgConvert/CfgConvert.exe','-bin','-dst',stage/'config.bin',src/'config.cpp'],src,d/'cfg.log')
 assert sha(original(PG))==M['archivos'][PG]
 _,old,a=pack.table(original(PG))
 pins=read(B/'contenido.json');esperado={};antes={}
 with original(PG).open('rb') as fb:
  for n,u in old.items():
   fb.seek(u.offset);raw=fb.read(u.size)
   antes[n]=code(raw)
   assert antes[n]==pins[PR+'/'+n]
   if n not in (GATE,'config.bin'):output(stage/n,raw)
   esperado[n]=sha(stage/n)
 assert {n for n in antes if antes[n]!=esperado[n]}=={GATE,'config.bin'}
 logrun([BIN/'PboUtils/FileBank.exe','-property','product=dayz ugc','-property','prefix='+PR,'-dst',zipdir,stage],d,d/'pbo.log')
 pkg=zipdir/PG
 h,tabla,attrs=pack.table(pkg)
 assert attrs['prefix']==PR and set(tabla)==set(old)
 ha=hashlib.sha1()
 with pkg.open('rb') as fb:
  assert fb.read(len(h))==h;ha.update(h)
  for n,b in tabla.items():
   assert b.offset==fb.tell()
   raw=fb.read(b.size);ha.update(raw)
   assert code(raw)==esperado[n]
  assert fb.read()==b'\0'+ha.digest()
 def cotejo(mo):
  assert len(mo.animations.classes)==2
  ang=[a.angle1 for a in mo.animations.classes]
  assert abs(sum(ang))<1e-5 and abs(abs(ang[0])-1.54)<.00001
  assert [a.anim_source.lower()for a in mo.animations.classes]==[J,J]
  for l in mo.lods:
   r=kind(l)
   if r in [GEOM,FIRE,VIEW,MEM]:
    sel={s.name:s for s in l.named_selections}
    for nm in ('selected_faces','selected_vertices'):
     i,j,k=[set(getattr(sel[a],nm))for a in ('doors1','doors2',J)]
     assert i|j==k and not i&j
    if r==MEM:assert len(sel[J+'_action'].selected_vertices)==1
  return ang
 def concordancia(est):
  mo=odol56(gate,est);ang=cotejo(mo)
  ls={kind(l):l for l in mo.lods}
  return ang,[iguales(q,mo,ls[kind(q)]) for q in m.lods if kind(q)in (0,1,4,GEOM,VIEW,FIRE)]
 for est in (False,True):
  ang,vs=concordancia(est)
  if all(u['error']<=.00005 and u['solo_nativo']==u['solo_fuente']==0 for u in vs):break
 else:raise ValueError(vs)
 meta=dict(version=v,pbo=sha(pkg),previo=M['archivos'][PG],modelo=sha(gate),mlod=sha(src/GATE),recursos=esperado,angulos=ang,lectura=est,concordancia=vs,conservados=len(old)-2)
 save(d/'porton.json',meta)
 print('Narva',v,meta['pbo'],ang,meta['conservados'],'conservados')
 save(T/'narva/actual.json',meta)
if __name__=='__main__':crear(sys.argv[1])
