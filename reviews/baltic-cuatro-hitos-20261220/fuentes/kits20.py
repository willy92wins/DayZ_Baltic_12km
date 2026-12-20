"""Verificar las piezas de ambiente y extraer únicamente la fuente y el PBO declarados."""
from entradas20 import *
from control20 import contrastar
from campo20 import save as constancia
from formas20 import Forma
TEMP=Z/'ambiente'
FICHAS=read(F/'pliegos20.json')|read(F/'serie20.json')
def entrada(q):
  raiz=PUB/'Vida'if q['pre'].startswith('blt_vida_')else OUT.parents[3]
  path=raiz/q['path']
  assert path.resolve().is_relative_to(raiz.resolve()) and path.name.endswith('.zip')
  return path
def incorporar(id):
  q=FICHAS[id];pre=q['pre'];pin=q['pin'];pref=q['src']
  path=entrada(q)
  assert sha(path)==q['zip']
  assert re.fullmatch('baltic_[a-z0-9_]+',pre) or pre=='blt_vida_'+id
  assert len(q['blend'])+len(q['local'])==1
  for n,b in q['local'].items():
   assert Path(n).name==n and n.endswith('.blend')and sha(path.parent/n)==b
  clases={}
  with zipfile.ZipFile(path) as f:
   assert not f.testzip() and len(set(n.casefold()for n in f.namelist()))==len(f.namelist())
   for n,b in q['blend'].items():assert n.endswith('.blend') and code(f.read(n))==b
   if 'SHA256SUMS.txt'in f.namelist():
    for line in f.read('SHA256SUMS.txt').decode('utf-8-sig').splitlines():
     if not line.strip():continue
     a,b=line.strip().split(maxsplit=1)
     assert code(f.read(b.replace(chr(92),'/')))==a.lower(),b
   data=arch(f,pre+'.pbo');assert code(data)==pin
   p=grabar(BASE/(pre+'.pbo'),data)
   src={}
   for t in f.namelist():
    if not t.startswith(pref)or t.endswith('/'):continue
    name=t[len(pref):];dest=AUT/pre/name
    assert (AUT/pre).resolve()in dest.resolve().parents and '..'not in Path(name).parts
    b=f.read(t);grabar(dest,b);src[name]=code(b)
  head,ta,at=table(p)
  assert norm(at['prefix'])==pre
  tb={}
  for k,o in ta.items():
   assert '..'not in Path(k).parts and (PRO/pre).resolve()in (PRO/pre/k).resolve().parents
   b=get(io.BytesIO(data),o)
   if k.endswith('.p3d'):assert b[:4]==b'ODOL'and struct.unpack_from('<I',b,4)[0]==56
   assert norm(k) not in tb
   grabar(PRO/pre/norm(k),b);tb[norm(k)]=code(b)
  for n in ('config.cpp','model.cfg'):
   grabar(PRO/pre/n,(AUT/pre/n).read_bytes())
  grabar(PRO/pre/'$PBOPREFIX$',at['prefix'].encode('ascii'))
  a=cfg(PRO/pre/'config.bin',TEMP/pre/'archivo.cpp','-txt')
  cfg(AUT/pre/'config.cpp',TEMP/pre/'compara.bin')
  b=cfg(TEMP/pre/'compara.bin',TEMP/pre/'fuente.cpp','-txt')
  print(pre,at['prefix'],len(tb),'config',a==b,flush=True)
  assert a==b,pre
  s=a.decode('utf-8-sig')
  patch=re.search(r'class\s+CfgPatches\s*\{\s*class\s+(\w+)',s,re.I)[1]
  assert patch.lower()==pre
  groups=re.findall(r'class\s+(\w+)\s*:\s*HouseNoDestruct\s*\{[^{}]*?model\s*=\s*"([^"]+)"',s,re.I)
  assert groups,(pre,s[:540])
  for cl,pt in groups:
   g=norm(pt)
   assert cl not in clases
   if g.startswith('dz/'):assert (Path('P:/')/g).is_file()
   else:assert g.startswith(pre+'/') and g.split('/',1)[1]in tb
   clases[cl]=g

  from campo20 import N
  assert not (set(N) & set(clases.values()))
  compar={};formas={}
  for n in src:
   if not n.lower().endswith('.p3d'):continue
   path0,k=contrastar(AUT/pre/n)
   assert path0 in clases.values()
   # Los volúmenes SHADOW de autor no viajan como LOD en estos ODOL 56.
   # Registrar la diferencia y rechazar la pérdida de cualquier otro nivel.
   shadow=[d['nivel']for d in k['lods'] if d['tipo']=='shadowvolume']
   assert set(k['extra'])<=set(shadow)
   assert all(d['caras']==d['final']for d in k['lods'] if d['tipo']!='shadowvolume' and d['caras'])
   k['sombras_solo_fuente']=k['extra']
   assert all(not l['huerfanos']for l in k['lods'])
   assert all(l.get('error_caja',0)<.002 for l in k['lods'])
   compar[path0]=k;formas[path0]=Forma(path0).log()
   print(id,path0,formas[path0]['cajas']['V'],formas[path0]['centro'],list(formas[path0]['cajas']))
  assert len(clases)==len(formas)and len(formas)>0
  item=dict(archivo=path.name,zip=q['zip'],paquete=p.name,pbo=pin,prefijo=at['prefix'],clase=patch,compilado=tb,fuente=src,lectura=code(a))
  return constancia(EV/'encargos'/('pieza-'+id+'.json'),dict(ficha=q,paquete=item,modelos=clases,comparacion=compar,formas=formas))
if __name__=='__main__':
 import traceback
 fallos=[]
 for k in sys.argv[1:]or FICHAS:
  try:incorporar(k)
  except Exception:
   print('revisar',k);traceback.print_exc(limit=3);fallos.append(k)
 assert not fallos,fallos
