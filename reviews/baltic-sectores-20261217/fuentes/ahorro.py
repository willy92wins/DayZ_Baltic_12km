from textura import *
orden_archivos=('baltic_water_v30.pbo','baltic_stream_pilot.pbo','narva_trial.pbo')
def origenes_pbo():
 for n in orden_archivos:
  src,hd,t,props=tabla(n)
  yield props['prefix'].replace('\\','/').lower(),src,hd,t,props
def cabecera(f):
 with f.open('rb') as a:ini=a.read(31<<20)
 inv='0b7d297cf1acda3dff65e4f7715b5e24fc389b4e1db3e0434745d619f33aff23'
 assert code(b''.join(n.encode('ascii')+b'\0'for n in sorted(ns)))==inv
 assert vv.LARGE_MODEL_INVENTORIES.setdefault(len(ns),inv)==inv
 v=vv.world_sections(ini,f.stat().st_size)[0]
 assert v['names']==ns and v['count']==len(ob)
 pos=sum(len(s)for s in v['sections'].values())
 assert v['sections']['height']==list(v['sections'].values())[-1]
 assert ini[:pos]==b''.join(v['sections'].values())
 return ini,v,pos
def transformar(raw,tras):
 # Conservar la topología de ramas. Cada hoja contiene dos índices de 16 bits.
 buf=bytearray(raw);off=1
 def hoja():
  nonlocal off
  x,y=struct.unpack_from('<HH',raw,off)
  struct.pack_into('<HH',buf,off,tras[x],tras[y])
  off+=4
 def nodo():
  nonlocal off
  flags=struct.unpack_from('<H',raw,off)[0];off+=2
  for i in range(16):(nodo if flags&(1<<i)else hoja)()
 assert raw[0]==1
 nodo()
 assert len(raw)==off
 return bytes(buf)
def rejilla(b):
 a=vv.Reader(b,time.monotonic()+80.)
 v=a.tree(2,256,256);assert a.pos==len(b)
 return v
def nombres(d):
 return struct.pack('<I',len(d))+b''.join(p+b'\0'+bytes([b])for p,b in d)
def equivalentes(sc):
 orig=sc['materials']
 assert not any(b for n,b in orig)and orig[0]==(b'',0)
 assert [n.decode('ascii').replace('\\','/').lower()for n,b in orig]==rnames
 fuente,hd,tab,props=tabla()
 tabla_id={};payload={};partes=defaultdict(list)
 with fuente.open('rb')as a:
  for i,n in enumerate(rnames[1:],1):
   assert n.startswith(world+'/data/layers/')and n.endswith('.rvmat')
   s=tab[n[len(world)+1:]];a.seek(s.offset)
   dato=a.read(s.size)
   k=code(dato);payload[i]=dato;partes[k].append(i)
   assert tabla_id.setdefault(i,k)==k
 print('materiales por contenido',len(orig)-1,len(partes),Counter(map(len,partes.values())),flush=True)
 assert len(partes)<=len(orig)-1
 perm=np.zeros(len(orig),np.uint16)
 reproduccion=[0];baja={};detalle=[]
 for n,(k,ism)in enumerate(partes.items(),1):
  # El primer nombre de cada familia tiende a ser L00. No basarse en dicho sufijo para inferir igualdad.
  primera=min(ism,key=lambda i:(not rnames[i].endswith('l00.rvmat'),i))
  reproduccion.append(primera)
  for i in ism:
   assert payload[i]==payload[primera]and Path(rnames[i]).parent==Path(rnames[primera]).parent
   perm[i]=n
   if i!=primera:baja[rnames[i]]=dict(igual=rnames[primera],sha256=k,bytes=len(payload[i]))
  detalle.append(dict(recurso=rnames[primera],sha256=k,copias=len(ism)))
 prev=rejilla(sc['sections']['materials'])
 assert np.array_equal(prev,mat) and np.array_equal(np.unique(prev),np.arange(1,len(orig)))
 g=transformar(sc['sections']['materials'],perm)
 futuro=rejilla(g);assert np.array_equal(futuro,perm[prev])
 nuevos=[orig[i]for i in reproduccion]
 assert int(futuro.min())==1 and int(futuro.max())==len(nuevos)-1
 # Cotejo por ubicación, no por el número de materiales.
 for a,b in set(zip(prev.ravel(),futuro.ravel())):assert payload[a]==payload[reproduccion[b]]
 assert len(baja)+len(nuevos)==len(orig)
 return nuevos,g,baja,detalle,perm
def buscar_referencias(baja):
 # Referencias directas relativas y absolutas, tanto del mundo como de sus otros dos addons.
 archivos=Counter();menciones=[]
 expr=re.compile(rb'p_[0-9]+[-_][0-9]+_[a-z0-9_]+\.rvmat')
 patrones={Path(p).name.encode()for p in baja};assert len(patrones)==len(baja)
 def analizar(k,p):
  vistos=set(expr.findall(p.lower()))
  archivos['menciones']+=len(vistos)
  if vistos&patrones:menciones.append((k,len(vistos&patrones)))
 for prefix,s,hd,t,pp in origenes_pbo():
  assert sha(s)==A['archivos'][s.name]
  with s.open('rb')as f:
   for n,e in t.items():
    if n.endswith(('.nm','.paa')):continue
    archivos[Path(n).suffix]+=1
    f.seek(e.offset)
    if n=='baltic_trial.wrp':
     cab,sc,cut=cabecera(WRP)
     fin=cut+len(nombres(sc['materials']))
     assert cab[cut:fin]==nombres(sc['materials'])
     analizar(n,cab[:cut]);f.seek(e.offset+fin);resto=e.size-fin
     anchor=b''
     while resto:
      p=f.read(min(resto,4<<20));assert p
      analizar(n,anchor+p);anchor=p[-150:];resto-=len(p)
    else:analizar(n,f.read(e.size))
 print('usos fuera del catálogo',archivos,menciones[:5],flush=True)
 assert not menciones
 return archivos
def agrupacion():
 assert sha(WRP)==A['mundo'];ini,sc,cut=cabecera(WRP)
 nm,g,baja,v,m=equivalentes(sc)
 print('ahorro',sum(r['bytes']for r in baja.values()),len(sc['materials']),len(nm),flush=True)
 r=buscar_referencias(baja)
 res=dict(materiales=len(nm)-1,retirados=baja,canonicos=v,revisados=r,tabla=code(g),indices=m,original=code(sc['sections']['materials']))
 save(D/'equivalentes.json',res)
if __name__=='__main__':agrupacion()
