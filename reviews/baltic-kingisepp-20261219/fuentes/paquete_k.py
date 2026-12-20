"""Una entrega acumulada con el WRP, la config, ocho capas de terreno y un subdirectorio nuevo dentro de narva_trial."""
from lote_k import *
from material_k import SUB
from distrito_pbo import bloques
from identidad_hitos import CFG
import re
NOMBRE=NAME
def cabecera(hd,t,repo,add):
 assert hd[-21:]==bytes(21) and not set(t)&set(add)
 q=bytearray(hd[:-21])
 for n,p in repo.items():
  assert not t[n].original
  struct.pack_into('<I',q,t[n].fields+16,p.stat().st_size)
 for n,p in add.items():
  assert re.fullmatch(r'kingisepp/[a-z_0-9]+\.(p3d|paa|rvmat)',n)
  q+=n.replace('/','\\').encode('ascii')+b'\0'+struct.pack('<5I',0,0,0,0,p.stat().st_size)
 q+=bytes(21)
 return bytes(q)
def insumos(sector,mat,piso):
 esc=read(sector/'seleccion.json')
 wr=read(sector/'wrp.json')
 reg=read(sector/'registro.json')
 solares=Z/esc['obra']
 lote=read(solares/'obra.json')
 build,ext=(Z/f for f in esc['lotes'])
 cfg=solares/'cfg';ctrl=read(cfg/'clases.json')
 paso=read(solares/'recorridos.json')
 assert paso['geometria']==lote['geometria']and len(paso['rutas'])==8
 assert len(lote['nuevos'])==len(reg)==wr['altas']and all(a['id']==b['id'] and a['path']==b['path']and np.max(abs(np.subtract(a['matrix'],b['matrix'])))<.00005 for a,b in zip(lote['nuevos'],reg))
 repo={WRP:sector/'final'/WRP,'config.bin':cfg/'config.bin'}
 assert wr['base']==ANT['mundo']and firma(repo[WRP])==wr['wrp']
 assert wr['nodos']==0 and wr['movidos']==len(esc['cambios']) and wr['objetos']==ANT['terreno']['objetos']+len(reg)
 assert sha(repo['config.bin'])==ctrl['bin']and sha(cfg/'config.cpp')==ctrl['cpp']
 assert (wr['red'],wr['alturas'])==(ANT['terreno']['red'],ANT['terreno']['alturas'])
 tabla=table(PRIV/PBO)[1]
 with (PRIV/PBO).open('rb') as f:
  assert code(get(f,tabla['config.bin']))==ANT['config']==sha(CFG/'config.bin')
  assert sha(CFG/'config.cpp')==ANT['plantillas']
  capas=read(Z/'suelos1/capas.json')
  assert capas['antes']==MAP and capas['union']==240 and len(capas['capas'])==8
  for n,a in sorted(capas['capas'].items()):
   assert re.fullmatch(r'data/layers/[ms]_0(?:09|10)_01[34]_lc[ao]\.paa',n)
   assert a['antes']==code(get(f,tabla[n])) and a['exterior']==0 and a['pixeles']>0
   repo[n]=Z/'suelos1/capas'/n
   assert sha(repo[n])==a['despues']!=a['antes']
  assert len(repo)==10
  paso_calle=read(solares/'vereda.json')
  assert paso_calle['geometria']==lote['geometria']and paso_calle['max_m']<.01 and paso_calle['delta']<.04
 add={}
 for con,materia in [(build,mat),(ext,piso)]:
  src=read(con/'pieza.json');material=read(materia/'materia.json')
  assert src['materia']==sha(materia/'materia.json')
  for u in reg:
   k=u['ref']
   if k not in MODS or asignar(k,build,ext)!=con:continue
   name=Path(u['path']).name
   path=con/'native/output'/name
   assert sha(path)==src['ficheros'][path.stem]['odol']==u['sha']
   assert u['path']==PREFIJO+'/'+name
   add[SUB+'/'+name]=path
  for suf,grupo,key in [('paa','paa','paa'),('rvmat','mat','bin')]:
   for n,o in sorted(material[grupo].items()):
    path=materia/'materiales'/(n+'.'+suf)
    assert sha(path)==o[key]==sha(ext/'project'/PREFIJO/path.name)
    add[SUB+'/'+path.name]=path
 assert len(add)==49 and not set(add)&set(tabla)
 ref=read(mat/'materia.json')['referencias']
 assert len(ref)==25 and all(n.startswith('dz/structures/data/')and firma(Path('P:/')/n)==h for n,h in ref.items())
 assert all(n.startswith(SUB+'/')for n in add)
 assert not any(n.split('/')[-1] in {'ladrillo_co.paa','lonja_co.paa'} for n in add)
 for q in reg:
  if q['ref']in MODS:
   assert sha(sector/'intervencion/project'/q['path'])==q['sha']
  else:assert q['path'].startswith('dz/') and sha(Path('P:/')/q['path'])==q['sha']
 return repo,add
def armar(z,repo,add,base_elegida=PRIV):
 for n,pin in ANT['archivos'].items():
  path=base_elegida/n
  h,t,a=table(path)
  q=cabecera(h,t,repo,add)if n==PBO else h
  entry=zipfile.ZipInfo(RUTA+n,(2026,12,19,0,0,0));entry.compress_type=zipfile.ZIP_DEFLATED
  ha=hashlib.sha1();hb=hashlib.sha256()
  with path.open('rb') as f,z.open(entry,'w')as g:
   def dar(b):
    ha.update(b);g.write(b)
   def fichero(p):
    with p.open('rb')as nuevo:
     for b in bloques(nuevo,p.stat().st_size):dar(b)
   assert f.read(len(h))==h
   hb.update(h);dar(q)
   for k,v in t.items():
    assert f.tell()==v.offset
    cambio=n==PBO and k in repo
    for b in bloques(f,v.size):
     hb.update(b)
     if not cambio:dar(b)
    if cambio:fichero(repo[k])
   if n==PBO:
    for s in add.values():fichero(s)
   fin=f.read()
   assert len(fin)==21
   hb.update(fin);assert hb.hexdigest()==pin
   g.write(b'\0'+ha.digest())
  print(n,'incluido',flush=True)
def auditar(p,repo,add,base_elegida=PRIV,control=None):
 files={};todas={}
 with zipfile.ZipFile(p)as z:
  assert z.namelist()==[RUTA+n for n in ANT['archivos']]
  for n,pin in ANT['archivos'].items():
   path=base_elegida/n
   h,t,a=table(path)
   delta={**repo,**add}if n==PBO else {}
   size=z.getinfo(RUTA+n).file_size
   ha=hashlib.sha1();hb=hashlib.sha256()
   with z.open(RUTA+n)as f:
    q,s,attr=pbo_table(f,size)
    assert a==attr and q==(cabecera(h,t,repo,add)if n==PBO else h)
    assert list(s)==list(t)+ (list(add)if n==PBO else [])
    ha.update(q);hb.update(q)
    with path.open('rb')as base:
     base.seek(len(h))
     if f.tell()!=len(q):f.seek(len(q))
     for k,v in s.items():
      assert f.tell()==v.offset
      if k in t:assert base.tell()==t[k].offset
      if k in delta and k in t:base.seek(t[k].size,1)
      ctrl=hashlib.sha256()
      for b in bloques(f,v.size):
       ha.update(b);hb.update(b)
       if k not in delta:assert b==base.read(len(b)),k
       if control is not None or k in delta or k==NM:ctrl.update(b)
      if control is not None:
       clave=a['prefix'].replace(chr(92),'/').lower().strip('/')+'/'+k
       assert clave not in control
       control[clave]=ctrl.hexdigest()
      if k==NM:assert ctrl.hexdigest()==ANT['malla']
      if k in delta:assert ctrl.hexdigest()==sha(delta[k])
    fin=f.read()
    assert fin==b'\0'+ha.digest()
    hb.update(fin)
   files[n]=hb.hexdigest()
   if n!=PBO:assert files[n]==pin
   todas[n]=dict(antes=pin,ahora=files[n],bytes=size,namespace=attr['prefix'].replace('\\','/'),cabecera=code(q),conservados=len(t)-(len(repo)if n==PBO else 0),modificados=len(repo)if n==PBO else 0,agregados=list(add)if n==PBO else [],recursos={k:sha(v)for k,v in delta.items()})
   print('releído',n,files[n],flush=True)
 assert len(files)==6
 return files,todas
def hacer(root,sector,mat,piso):
 root.mkdir(parents=True,exist_ok=True)
 t0=time.monotonic();repo,add=insumos(sector,mat,piso)
 cfg=Z/read(sector/'seleccion.json')['obra']/'cfg'
 p=root/(NOMBRE+'.zip')
 if not p.exists():
  print('ensamblando',p,flush=True)
  with zipfile.ZipFile(p,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
    armar(z,repo,add)
 print('lectura completa',p.stat().st_size,'s',round(time.monotonic()-t0,1),flush=True)
 files,tabla=auditar(p,repo,add)
 wr=read(sector/'wrp.json')
 met=dict(unidad=NOMBRE,fecha='2026-12-19',estado='candidato privado de Kingisepp',actualiza=MAP,padre=ANT['mapa'],paquete_origen=ANT['fichero'],malla=ANT['malla'],malla_generada_con_mundo=ANT['malla_generada_con_mundo'],malla_corresponde_a_este_mundo=False,malla_sin_regenerar=True,navegacion='IA aplazada hasta el final del mapa',mapa=firma(p),fichero=p.name,mundo=wr['wrp'],terreno=wr,archivos=files,pbo=tabla,config=sha(cfg/'config.bin'),plantillas=sha(cfg/'config.cpp'),bytes=p.stat().st_size,zip_releido=True,probado_en_servidor=False,probado_en_cliente=False)
 save(root/(NOMBRE+'.json'),met)
 print('paquete',met['mapa'],round(time.monotonic()-t0,1),flush=True)
if __name__=='__main__':hacer(*(Z/p for p in sys.argv[1:]))
