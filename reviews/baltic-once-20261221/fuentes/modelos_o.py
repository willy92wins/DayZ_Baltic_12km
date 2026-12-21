"""Control del paquete entregado por cada autor. Del ZIP a la clase, materiales y pose real del ODOL."""
from base_o import *
from odol_reader import ODOL
from entradas20 import cfg,norm
from PIL import Image
from pathlib import PurePosixPath
def carpeta(k,pin=None):
 return T/'recibidos'/k/(pin or sha(entrega(k)))[:14]
def valido(n):
 p=PurePosixPath(n)
 return bool(p.name)and not p.is_absolute() and all(q not in ('..','.')and not q.endswith((' ','.'))for q in p.parts) and not re.search(r'[\\:\x00-\x1f]',n)
def abrir(k):
 pre=pref(k);pkg=entrega(k);blob=pkg.read_bytes();pin=code(blob);r=carpeta(k,pin)
 with zipfile.ZipFile(io.BytesIO(blob))as z:
  entradas=[q for q in z.infolist()if not q.is_dir()]
  nombres=[v.filename for v in entradas]
  assert all(valido(n)for n in nombres) and len({n.lower()for n in nombres})==len(nombres)
  assert len(nombres)<700 and sum(q.file_size for q in entradas)<950*(1<<20)
  assert not any(n.lower().endswith(('.blend1','.exe','.dll','.pyd','.whl','.pyc','.pbo.bak','.url','.lnk')) or '/__pycache__/'in n.lower() or 'dz' in n.lower().split('/') for n in nombres)
  assert z.testzip()is None
  src='Fuente/'+pre+'/'
  ruta='@'+pre+'/Addons/'+pre+'.pbo'
  assert [i for i in nombres if i.lower().endswith('.pbo')]==[ruta]
  assert [i for i in nombres if i.lower().endswith('.blend')]==['Modelo/'+k+'.blend']
  assert {'Ficha.md','Modelo/'+k+'.blend',*[src+n for n in ('config.cpp','model.cfg','$PBOPREFIX$',pre+'.p3d')]}<=set(nombres)
  assert len(z.read('Ficha.md'))>300
  assert norm(z.read(src+'$PBOPREFIX$').decode('utf-8-sig').strip()).rstrip('/')==pre
  assert z.read(src+pre+'.p3d')[:4]==b'MLOD'
  vis=[]
  for nom in ['Referencias/'+k]+['Capturas/'+s for s in ['01-Fachada','02-Patio','03-Paso'if k in EX else'03-Interior','04-Detalle']]:
   files=[p for p in nombres if p.rsplit('.',1)[0].casefold()==nom.casefold() and p.rsplit('.',1)[1].lower()in ('png','jpg','jpeg','webp')]
   assert len(files)==1,(k,nom,files)
   data=z.read(files[0])
   with Image.open(io.BytesIO(data))as im:
    im.load();w,h=im.size
    if nom.startswith('Capturas/'):assert w>=1440 and h>=810
    else:assert max(w,h)>=1200 and min(w,h)>=768
    assert im.getextrema()!=[(0,0)]*len(im.getbands())
    vis.append(dict(ruta=files[0],px=[w,h],huella=code(data),formato=im.format))
  assert len({v['huella']for v in vis})==5
  pbo=z.read(ruta)
  poner(r/(pre+'.pbo'),pbo)
  digest={n:code(z.read(n))for n in nombres}
  for n in nombres:
   if not n.startswith(src):continue
   name=n[len(src):]
   assert valido(name)and Path(name).suffix.lower()in('.cpp','.p3d','.rvmat','.paa','.cfg','.hpp','.txt','')and not name.lower().startswith('dz/')
   poner(r/'Fuente'/pre/name,z.read(n))
  fuentes=sorted(n for n in nombres if n.lower().endswith(('.py','.ps1','.js','.mjs')))
  assert fuentes,(k,'fuente de generación')
 return dict(ref=k,archivo=pkg.name,zip=pin,pbo=code(pbo),bytes=len(blob),archivos=digest,vistas=vis,fuentes=fuentes)
def auditar(o):
 from correspondencia_o import cotejo,lectura_estandar
 k=o['ref'];pre=pref(k);r=carpeta(k,o['zip'])
 p=r/(pre+'.pbo');bb=p.read_bytes()
 assert code(bb)==o['pbo']
 _,tabla,_=q.pbo_table(io.BytesIO(bb),len(bb))
 info,=[i for n,i in tabla.items()if norm(n)==pre+'.p3d']
 raw=q.get(io.BytesIO(bb),info)
 comp=cotejo(k,(r/'Fuente'/modelo(k)).read_bytes(),raw)
 guardar(r/'caras.json',comp)
 with lectura_estandar(comp['variante']=='estandar',raw):
  return verificar(o)
def verificar(o):
 k=o['ref'];pre=pref(k);r=carpeta(k,o['zip']);src=r/'Fuente'/pre;dest=r/'project'/pre
 p=r/(pre+'.pbo');bb=p.read_bytes()
 assert code(bb)==o['pbo'] and bb[-21:]==b'\0'+hashlib.sha1(bb[:-21]).digest()
 h,t,a=q.pbo_table(io.BytesIO(bb),len(bb))
 assert norm(a['prefix'])==pre
 assert len(h)==min(x.offset for x in t.values()) and sum(x.size for x in t.values())+len(h)==len(bb)-21
 assert len(set(map(norm,t)))==len(t)
 assert [norm(n)for n in t if n.lower().endswith('.p3d')]==[pre+'.p3d']
 comp={}
 for n,i in t.items():
  g=norm(n)
  assert valido(g) and Path(g).suffix.lower()in('.p3d','.paa','.rvmat','.bin')and g.split('/')[0]!='dz'
  raw=q.get(io.BytesIO(bb),i)
  poner(dest/g,raw);comp[g]=code(raw)
  if g.endswith('.paa'):assert sha(src/g)==comp[g],(k,g)
 for n in ('config.cpp','model.cfg','$PBOPREFIX$'):poner(dest/n,(src/n).read_bytes())
 x=cfg(dest/'config.bin',r/'pbo.cpp','-txt')
 cfg(src/'config.cpp',r/'fuente.bin')
 y=cfg(r/'fuente.bin',r/'fuente.cpp','-txt')
 assert x==y,(x[:128],y[:128])
 s=x.decode('utf-8-sig')
 assert not re.search('CfgMods|CfgWorlds|CfgSounds',s,re.I)
 assert re.search(r'class\s+CfgPatches\s*\{\s*class\s+(\w+)',s,re.I)[1].lower()==pre
 grupos=re.findall(r'class\s+(\w+)\s*:\s*HouseNoDestruct\s*\{[^{}]*?model\s*=\s*"([^"]+)"',s,re.I)
 assert len(grupos)==1 and grupos[0][0]==clase(k) and norm(grupos[0][1])==modelo(k),(k,grupos,s[:720])
 raw=(dest/(pre+'.p3d')).read_bytes()
 assert raw[:8]==b'ODOL'+struct.pack('<I',56)
 m=ODOL.from_bytes(raw,strict=True)
 assert not m.lod_errors and m.n_lods==len(m.lods)
 f=Forma(modelo(k),raw)
 assert not f.auto and f.pr.get('class','').lower()=='house' and str(f.pr.get('autocenter'))=='0',f.pr
 assert 'G'in f.v and (k=='AL01'or'W'in f.v)
 alts=f.aabb()
 sl=ficha(k)
 assert (np.max(abs(alts[:,::2]),axis=0)<np.array([sl['ancho'],sl['fondo']])/2+.003).all(),(k,alts)
 rot=mat(sl['giro']);mx=f.matrix(sl['origen'],rot)
 assert np.max(abs(f.mundo(mx)-f.v['V']@rot-sl['origen']))<.00075
 externo=set();propio=set()
 def ref(n):
  if not n or n.startswith('#'):return
  t=norm(n)
  assert valido(t)
  if t.startswith('dz/'):
   assert (Path('P:/')/t).is_file(),(k,t)
   externo.add(t)
  else:
   assert t.startswith(pre+'/') and t[len(pre)+1:] in comp,(k,t)
   propio.add(t)
 lods=[];visibles=[]
 for j,l in enumerate(m.lods):
  # El índice de vértice ya separado por normal y UV es distinto al recuento de puntos de la malla de autor.
  assert 0<len(l.vertices)<65535 and not l.proxies
  for tex in l.textures:ref(tex)
  for mt in l.materials:
   ref(mt.material_name);ref(mt.surface_file)
   for stage in mt.stage_textures+([mt.stage_ti] if mt.stage_ti else []):ref(stage.texture)
  data=dict(nivel=l.resolution,vertices=len(l.vertices),triangulos=sum(len(ta.vertex_indices)-2 for ta in l.faces),secciones=len(l.sections))
  if l.resolution<1000:
   uv=l.uv_sets[0];bounds=np.array([uv.min_u,uv.min_v,uv.max_u,uv.max_v])
   assert np.isfinite(bounds).all() and (bounds[2:]>bounds[:2]).all() and uv.n_vertices==len(l.vertices)
   data.update(uv=bounds);visibles.append(data['triangulos'])
  lods.append(data)
 for n in comp:
  if n.endswith('.rvmat'):
   for path in re.findall(rb'(?i)texture\s*=\s*"([^"]*)"',(dest/n).read_bytes()):ref(path.decode('ascii'))
 assert len(visibles)>=2 and visibles[0]>visibles[-1]>0
 # Binarize de DayZ omite en sus ODOL56 los volúmenes de sombra de autor, también en kits20.py:74-81.
 import control20
 control20.AUT=r/'Fuente';control20.PRO=r/'project'
 path,comparacion=control20.contrastar(src/(pre+'.p3d'))
 assert path==modelo(k) and comparacion['odol']==code(raw)
 shadow=[u for u in comparacion['lods'] if 9990<=u['nivel']<11000]
 assert shadow and all(u['caras']>0 for u in shadow)
 assert set(comparacion['extra'])<=set(u['nivel']for u in shadow),comparacion['extra']
 for u in comparacion['lods']:
  if not u['caras']:continue
  assert not u['huerfanos'] and u.get('error_caja',0)<.002,(k,u)
  if u not in shadow:assert u['caras']==u['final'],(k,u)
 o.update(comparacion=comparacion)
 assert externo and any(n.endswith('.paa')for n in externo)
 ruta=modelo(k)
 o.update(patch=pre,clase=clase(k),ruta=ruta,modelo=code(raw),compilados=comp,materiales=sorted(propio),vanilla=sorted(externo),cfg=code(x),lods=lods,forma=f.log(),pose=mx,origen=sl['origen'],lugar=sl['ciudad'],titulo=sl['nombre'])
 guardar(r/'verificado.json',o)
 print(k,'ODOL',visibles,'centro',f.c.round(3),'materiales',len(externo),len(propio),'propiedades',f.pr,'zip',o['zip'],flush=True)
 return o
def dato(k):
 o=read(carpeta(k)/'verificado.json')
 assert o['ref']==k and o['zip']==sha(entrega(k))
 return o
def forma(k):
 d=dato(k);raw=(carpeta(k)/'project'/d['ruta']).read_bytes()
 assert code(raw)==d['modelo']
 from correspondencia_o import lectura_estandar
 comp=read(carpeta(k)/'caras.json')
 assert comp['ref']==k and comp['odol']==code(raw) and comp['mlod']==d['archivos']['Fuente/'+modelo(k)]
 with lectura_estandar(comp['variante']=='estandar',raw):return Forma(d['ruta'],raw)
if __name__=='__main__':
 for k in sys.argv[1:]:auditar(abrir(k))
