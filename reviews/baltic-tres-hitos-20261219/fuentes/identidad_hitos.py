"""Importación aislada, reversible y de ancho constante. Ningún cambio en las entregas del autor."""
from eje_hitos import *
from materiales_juego import convertir
AUTOR=Z/'autor'
PRJ=Z/'project'
ADD=Z/'addons'
CFG=Z/'config'
def normal(n):return n.replace('\\','/').lstrip('/').lower()
def plano_pbo(b):
 assert b[-21:]==b'\0'+hashlib.sha1(b[:-21]).digest()
 h,t,a=pbo_table(io.BytesIO(b),len(b))
 assert len(h)==min(x.offset for x in t.values())
 assert sum(x.size for x in t.values())+len(h)==len(b)-21
 assert len(set(normal(n) for n in t))==len(t)
 assert all(normal(n)==n.lower() and '..' not in n and ':' not in n and Path(n).suffix.lower()in('.bin','.paa','.rvmat','.p3d')for n in t)
 return h,t,a
def transformar(b,orig,dest,inverso=False):
 if orig==dest:return b
 assert orig.lower()!=dest.lower() and len(orig)==len(dest)
 low=orig.lower().encode(); pat=re.compile(low,re.I)
 assert dest.lower().encode()not in b.lower()
 r=b.replace(orig.encode(),dest.encode()).replace(low,dest.lower().encode())
 assert len(r)==len(b) and not pat.search(r)
 if not inverso:assert transformar(r,dest,orig,True)==b
 return r
def cambio_pbo(bb,orig,dest):
 h,t,a=plano_pbo(bb)
 assert a['prefix']==orig.lower()
 if orig==dest:return bb,{}
 c=transformar(h,orig,dest)
 cu={'cabecera':h.lower().count(orig.lower().encode())}
 for n,r in sorted(t.items(),key=lambda x:x[1].offset):
  assert len(c)==r.offset
  d=bb[r.offset:r.offset+r.size]
  if n.lower().endswith(('.rvmat','.p3d')):
   old=orig.lower().encode()
   assert d.lower().count(old)==d.count(old+b'\\')
  e=transformar(d,orig,dest)
  if e!=d:
   assert n.lower().endswith(('.rvmat','.p3d'))or n.lower()=='config.bin'
   cu[n]=d.lower().count(orig.lower().encode())
  c+=e
 out=c+b'\0'+hashlib.sha1(c).digest()
 assert len(out)==len(bb)and orig.lower().encode()not in out.lower()
 return out,cu
def autorizado(b,k):
 d=set();proxies=set();cuenta={};desc={}
 _,t,a=plano_pbo(b)
 pre=CODE[k];assert a['prefix']==pre
 filelist={pre+'/'+normal(n)for n in t}
 def ref(q):
  if not q or q.startswith('#'):return
  r=normal(q)
  if r.startswith('dz/'):assert (DZ.parent/r).is_file(),r
  else:assert r in filelist,(k,r)
  d.add(r)
 for n,i in t.items():
  g=b[i.offset:i.offset+i.size]
  cuenta[n]=code(g)
  grabar(PRJ/pre/n,g)
  if n.lower().endswith('.rvmat'):
   for path in re.findall(rb'(?i)texture\s*=\s*"([^"]*)"',g):ref(path.decode('ascii'))
  if not n.lower().endswith('.p3d'):continue
  p=od.ODOL.from_bytes(g,strict=True);m=p.model_info
  assert not p.lod_errors and p.n_lods==len(p.lods)
  lods=[]
  for l in p.lods:
   for q in l.textures:ref(q)
   for mat in l.materials:
    ref(mat.material_name);ref(mat.surface_file)
    for stage in mat.stage_textures+([mat.stage_ti] if mat.stage_ti else []):ref(stage.texture)
   for x in l.proxies:
    path=normal(x.model);sel=l.named_selections[x.named_selection_index].name.lower()
    assert sel=='proxy:'+x.model.lower()+'.%03d'%x.sequence_id, (sel,x.model,x.sequence_id)
    ref(path+'.p3d');proxies.add(path+'.p3d')
   lods.append([l.resolution,len(l.vertices),len(l.faces),len(l.proxies)])
  if n==pre+'.p3d':
   assert not m.auto_center and xyz(m.bounding_center)==[0,0,0]
   assert nearlod(p,1e13) and nearlod(p,3e15)
  v=np.asarray([xyz(q)for q in p.lods[0].vertices])
  desc[n]=dict(sha256=code(g),LOD=lods,centro=xyz(m.bounding_center),auto=m.auto_center,map_type=m.map_type,caja=[v.min(0),v.max(0)])
 assert proxies==({pre+'/'+x+'.p3d' for x in ('offices','stations')}if k=='U01'else set())
 assert set(desc)=={Path(x).name for x in proxies}|{pre+'.p3d'}
 return dict(inventario=cuenta,modelos=desc,proxies=sorted(proxies),dependencias=sorted(d),no_usado=sorted(x for x in filelist-d if x.endswith(('.paa','.rvmat'))))
def fuente(k):
 z,a,src,cl,nm,p,hh,g=ARGS[k];pre=CODE[k]
 assert sha(z)==p and sha(a)==g
 with zipfile.ZipFile(z)as f:
  b=f.read(next(n for n in f.namelist()if n.lower().endswith('.pbo')))
  assert code(b)==hh and sum(n.lower().endswith('.pbo')for n in f.namelist())==1
  assert not any(n.lower().endswith('.bisign') for n in f.namelist())
 nuevo,cuenta=cambio_pbo(b,cl,nm)
 assert cambio_pbo(nuevo,nm,cl)[0]==b
 ficha=autorizado(nuevo,k);pin=code(nuevo)
 grabar(ADD/(pre+'.pbo'),nuevo)
 assert sha(ADD/(pre+'.pbo'))==pin
 ed={}
 with zipfile.ZipFile(a)as w:
  d,=[n[:-10] for n in w.namelist()if n.lower().endswith('/config.cpp')]
  assert d.endswith('/'+src+'/')
  for o in w.namelist():
   if not o.startswith(d) or o.endswith('/'):continue
   n=o[len(d):].replace(src,pre);assert not n.startswith('/') and '..'not in n and ':'not in n and '\\' not in n
   data=w.read(o)
   if n.endswith('.p3d'):assert data.startswith(b'MLOD')
   elif n.endswith('.paa'):assert data==(PRJ/pre/n).read_bytes()
   else:assert n in ('$PBOPREFIX$','config.cpp','model.cfg')or n.endswith('.rvmat')
   out=transformar(data,cl,nm)
   grabar(AUTOR/pre/n,out);ed[n]=code(out)
 assert (AUTOR/pre/'$PBOPREFIX$').read_bytes().strip()==pre.encode()
 assert set(x for x in ed if x.endswith('.p3d'))==set(ficha['modelos'])
 for n in ('config.cpp','model.cfg','$PBOPREFIX$'):put(PRJ/pre/n,(AUTOR/pre/n).read_bytes())
 print(k,'PBO',pin[:12],'proxies',len(ficha['proxies']),'refs',len(ficha['dependencias']),'sin uso',len(ficha['no_usado']),flush=True)
 f=CFG/pre;f.mkdir(exist_ok=True,parents=True)
 return dict(archivo=z.name,zip=p,zip_fuentes=g,origen=hh,clase=CLASE[k],nuevo=pin,prefijo=pre,reemplazos=cuenta,reversible=True,editable=ed,**ficha)
def convierte(p,q,operacion='-bin'):
 if not q.exists():convertir(p,q,operacion)
 assert q.stat().st_size>30
 return q.read_bytes()
def comprobar_config(k):
 pre=CODE[k];f=CFG/pre
 a=convierte(PRJ/pre/'config.bin',f/'lectura.cpp','-txt')
 b=convierte(AUTOR/pre/'config.cpp',f/'prueba.bin')
 c=convierte(f/'prueba.bin',f/'prueba.cpp','-txt')
 assert a==c,(a[:456],c[:456])
 cfg=a.decode('utf-8-sig')
 assert normal('\\'+MODELOS[k].replace('/','\\'))in normal(cfg) and ('class '+CLASE[k]+': HouseNoDestruct')in cfg
 assert re.search(r'class\s+'+pre+r'\s*\{',cfg,re.I)
 return dict(igual_semantica=True,lectura=code(a),bin_fuente=code(b),bin_instalado=sha(PRJ/pre/'config.bin'))
def world_cfg():
 pre=T/'config/config.cpp'
 x=pre.read_bytes()
 assert sha(T/'config/config.bin')==sha(DAT/'config.bin')==OLD['cambios']['comunes']['config.bin']
 assert convierte(pre,CFG/'antiguo.bin')==(DAT/'config.bin').read_bytes()
 antes=b'"Baltic_Stream_Pilot"'
 nl=b'\r\n' if b'\r\n'in x else b'\n'
 extra=b''.join(b','+nl+b'\t\t\t"'+pre.encode()+b'"'for pre in CODE.values())
 assert x.count(antes)==1 and all(n.encode() not in x.lower()for n in CODE.values())
 nuevo=x.replace(antes,antes+extra)
 put(CFG/'config.cpp',nuevo)
 m=convierte(CFG/'config.cpp',CFG/'config.bin')
 raw=convierte(CFG/'config.bin',CFG/'nuevo.cpp','-txt')
 antes_txt=convierte(DAT/'config.bin',CFG/'anterior.cpp','-txt')
 extra_txt=extra.replace(nl,b'\r\n' if b'\r\n'in raw else b'\n')
 assert raw.replace(antes+extra_txt,antes)==antes_txt and raw!=antes_txt
 print('Mapa. Config',code(m)[:16])
 return dict(antes=sha(DAT/'config.bin'),actual=code(m),fuente_anterior=code(x),fuente=code(nuevo),dependencias=list(CODE.values()))
def construir():
 res={k:fuente(k) for k in IDS}
 for k in IDS:res[k]['configuracion']=comprobar_config(k)
 assert len(set(MODELOS.values()))==len(set(CODE.values()))==len(set(CLASE.values()))==3
 save(E/'identidades.json',dict(entrada=MAP,edificios=res,mundo=world_cfg()))
if __name__=='__main__':construir()
