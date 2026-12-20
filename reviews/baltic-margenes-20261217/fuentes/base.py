from fuente import *
from itertools import pairwise
B=D/'base'
@lru_cache(None)
def tables():
 dt={}
 for x,v in A['archivos'].items():
  f=B/x
  with f.open('rb') as s:h,e,p=pbo_table(s,f.stat().st_size)
  dt[p['prefix'].replace('\\','/').lower()]=(f,h,e,p)
 return dt
def data(path):
 if path.startswith('dz/'):return (V/path).read_bytes()
 for k,(f,h,t,p)in tables().items():
  if path.startswith(k+'/'):
   e=t[path[len(k)+1:]]
   with f.open('rb')as a:a.seek(e.offset);return a.read(e.size)
 raise KeyError(path)
def mundo():
 f=B/'baltic_trial.wrp';assert sha(f)==A['mundo'];raw=f.open('rb').read(32<<20)
 parts=vv.native_prefix(raw)[0]
 r=vv.Reader(raw,time.monotonic()+90.)
 r.pos=sum(map(len,parts.values()))
 for _ in range(r.u32()):r.string();r.take('<B')
 names=[r.string().decode('ascii').replace('\\','/').lower()for _ in range(r.u32())]
 pin=code(b''.join(n.encode('ascii')+b'\0'for n in sorted(names)))
 assert vv.LARGE_MODEL_INVENTORIES.setdefault(len(names),pin)==pin
 d,idx,roads=vv.world_sections(raw,f.stat().st_size)
 assert names==d['names']
 tab=np.memmap(f,mode='r',dtype=vv.DTYPE,offset=d['offset'],shape=(d['count'],))
 assert len(tab)==len(np.unique(tab['ids']))
 print('WRP',d['count'],len(names),pin,d['offset'])
 np.save(B/'relieve.npy',d['heights'])
 save(B/'objetos.json',dict(names=names,n=d['count'],offset=d['offset'],pin=pin))
 fixed=tab[np.isin(tab['ids'],list(hcat))]
 assert len(fixed)==len(hcat)
 for b in fixed:assert names[b['model']]==hcat[int(b['ids'])]['modelo']
def get():
 q=read(B/'objetos.json')
 tab=np.memmap(B/'baltic_trial.wrp',mode='r',dtype=vv.DTYPE,offset=q['offset'],shape=(q['n'],))
 return q['names'],tab,np.load(B/'relieve.npy')
if __name__=='__main__':mundo()
if (B/'objetos.json').is_file():
 names,tab,ground=get()
 ids=tab['ids'].copy()
@lru_cache(None)
def item(i):
 j,=np.nonzero(ids==i)[0]
 return tab[j]
def pose(i):return item(i)['matrix'].reshape(4,3).astype(float)
def model(i):return names[item(i)['model']]
def xyz(v):return np.array([v.x,v.y,v.z],float)
def textura(a):
 tag=a.index(b'GGATSFFO');p=int.from_bytes(a[tag+12:tag+16],'little')
 w,h=struct.unpack_from('<HH',a,p)
 n=int.from_bytes(a[p+4:p+7],'little');kind=int.from_bytes(a[:2],'little')
 c=bool(w&32768);w&=32767;assert kind in [0xff01,0xff05]
 b=a[p+7:p+7+n]
 if c:b,_=lzo.lzo1x_decompress(b,w*h*(8 if kind==0xff01 else 16)//16)
 return np.asarray(dds(b,w,h,kind))
def alturas(x,z):
 u=np.clip(x/6.,0,2046.9999999);v=np.clip(2047.-z/6.,0,2046.9999999)
 i,j=v.astype(int),u.astype(int);v=v-i;u=u-j
 return ground[i,j]*(1-np.maximum(u,v))+ground[i+1,j+1]*np.minimum(u,v)+ground[i+1,j]*np.maximum(v-u,0)+ground[i,j+1]*np.maximum(u-v,0)
def odol(i):return od.ODOL.from_bytes(data(model(i)),strict=True)

if __name__=='__main__':
 assert code(data(mask))==mix['mascara']
 assert code(data(mat))==mix['rvmat']
 for n,rec in cat['materiales'].items():
  assert code(data(rec['ruta']))==rec['sha256'],n
 print('Materiales de partida',len(cat['materiales']))
 photo=read(O/'Baltic-Riberas51-Fotos/indice.json')
 vis={}
 for t in photo['items']:
  vis[t['id']]=t['frames'][0]
  for a in t['frames']:
   if a.get('visita')and (a['site']not in vis or a['at']>vis[a['site']]['at']):vis[a['site']]=a
 assert len(vis)==84
 save(D/'camaras.json',vis)
 print('cam',len(vis))
