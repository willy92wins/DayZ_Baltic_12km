from inventario_archivo import *
def tabla():
 c=json.loads((p/'inventario_archivo_E.json').read_text('utf8'))
 old=('60e57013','45b4194c','2f5d8eea','bf7b112d','16685721','1b3d9e12','d95adf91','b87d5a4f')
 grupos={k:v for k,v in c.items()if k.split('/')[-1]in old}
 assert len(grupos)==len(old)and set(grupos).isdisjoint(protegidos)
 return grupos
def firmas(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def usar(v,catches,zips,cat,idx):
 for n,t in v.items():
  if not n.lower().endswith('.zip')or n in ('Baltic-Sectores.zip','Baltic-Poblacion.zip','Baltic-Moskovski.zip','Baltic-Fotos.zip'):continue
  if ('sin_coincidencia' not in t)or t['total']!=t['en_indice']+1:
   raise ValueError((cat,n,t['total'],t['ext']))
  for r,q in t['sin_coincidencia'].items():
   assert isinstance(q,str) and len(q)==64 and int(q,16)>=0
   ext=Path(r).suffix.lower()
   opciones=[r]
   if n.startswith('Moskovski-'):
    opciones=['moskovski/'+r,'plaza/'+r]
    if r.startswith('listo/'):opciones.append(('odol/'if ext=='.p3d'else 'material/')+r[6:])
    if r.startswith('mlod/'):opciones.append(r)
   mismos=[a for a in opciones if a in idx]
   if mismos and ext in {'.paa','.p3d','.wrp','.bin','.tga','.png','.rvmat','.blend'}:
    zips['sustituidas'].append([cat,n,r,q,mismos[0],idx[mismos[0]]])
   else:catches.setdefault(q,[]).append([cat,n,r])
def reservar(producir=False):
 data=tabla()
 idx=leer(final/'Baltic-Edicion.zip')
 assert len(idx)==5510
 actual=set(idx.values())
 caches={}
 ctrl={'sustituidas':[]}
 for k,lot in sorted(data.items()):usar(lot,caches,ctrl,k,idx)
 print('Fuentes a proteger',len(caches),list(collections.Counter(Path(v[0][-1]).suffix.lower()for v in caches.values()).items()),flush=True)
 for q,v in caches.items():
  if Path(v[0][-1]).suffix.lower()in('.blend','.zip','.wrp','.pbo','.nm'):raise ValueError(v[0])
 assert actual.isdisjoint(caches)
 info=dict()
 assert len(idx)==5510
 for k,lot in data.items():
  for n,m in lot.items():
   if n=='Baltic-Fotos.zip' or not n.endswith('.zip'):continue
   need=[(r,q) for q,v in caches.items()for a,b,r in v[:1]if a==k and b==n]
   if not need:continue
   a=h/k/n
   with zipfile.ZipFile(a)as arch:
    for r,q in need:
     x=arch.getinfo(r)
     info[q]=dict(bytes=x.file_size,packed=x.compress_size,origen=[k,n,r],referencias=caches[q])
 assert set(info)==set(caches)
 stats=collections.defaultdict(int)
 for v in info.values():stats[Path(v['origen'][-1]).suffix.lower()]+=v['packed']
 print(len(ctrl['sustituidas']),'derivados con sucesor en la misma ruta.',len(info),'restantes únicos.',dict(stats),flush=True)
 ruta=p/'reserva_archivo_E.zip'
 if producir:
  assert sum(stats.values())<140*1024**2 and not any(k in stats for k in ('.blend','.wrp','.pbo','.nm','.zip'))
  if not ruta.exists():
   with zipfile.ZipFile(ruta,'x',zipfile.ZIP_DEFLATED)as out:
    sources=collections.defaultdict(list)
    for q,t in info.items():
     k,n,r=t['origen'];sources[(k,n)].append((r,q))
    for (k,n),u in sources.items():
     with zipfile.ZipFile(h/k/n)as arch:
      for r,q in u:
       b=arch.read(r);assert hashlib.sha256(b).hexdigest()==q
       out.writestr(q+Path(r).suffix.lower(),b)
    out.writestr('origen.json',json.dumps(info,ensure_ascii=False,indent=2).encode('utf-8'))
  with zipfile.ZipFile(ruta)as z:
   assert json.loads(z.read('origen.json'))==info and len(z.namelist())==1+len(info)
   for q,t in info.items():assert hashlib.sha256(z.read(q+Path(t['origen'][-1]).suffix.lower())).hexdigest()==q
  ctrl.update(reserva=ruta.name,sha=firmas(ruta),total=ruta.stat().st_size)
 ctrl['unicos']=info
 (p/('reserva_archivo_E.json' if producir else 'estudio_archivo_E.json')).write_text(json.dumps(ctrl,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':
 import sys
 reservar('--reserva'in sys.argv)
