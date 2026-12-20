from comun import *
import verify_luga_native as vv
import odol_reader as od
from saba_final import indice
C=D/'base'
WRP=C/'baltic_trial.wrp'
world='dayz_baltic_12km_dev/tb/narva_trial'
N=12282
def extra():
 p=C/'narva_trial.pbo'
 if not p.exists():
  with zipfile.ZipFile(H)as z,z.open('@BalticPondShore/Addons/narva_trial.pbo')as f,p.open('xb')as g:shutil.copyfileobj(f,g,4<<20)
 assert sha(p)==A['archivos'][p.name]
 with p.open('rb') as f:
  h,t,a=pbo_table(f,p.stat().st_size)
  u=t['baltic_trial.wrp'];f.seek(u.offset)
  b=f.read(u.size);assert code(b)==A['mundo'];put(WRP,b);del b
 with WRP.open('rb')as f:header=f.read(32<<20)
 ns,pos,count=indice(header,WRP.stat().st_size)
 d=vv.world_sections(header,WRP.stat().st_size)[0]
 assert d['count']==count and d['names']==ns and d['offset']==pos
 obj=np.memmap(WRP,dtype=vv.DTYPE,mode='r',offset=pos,shape=(count,))
 sizes=np.bincount(obj['model'],minlength=len(ns));assert len(sizes)==len(ns) and len(np.unique(obj['ids']))==count
 mats=[q[0].decode('ascii').replace('\\','/').lower()for q in d['materials']]
 np.save(C/'h.npy',d['heights'])
 reader=vv.Reader(d['sections']['materials'],time.monotonic()+80.)
 m=reader.tree(2,256,256);assert reader.pos==len(d['sections']['materials'])
 assert m.min()>0 and m.max()<len(mats)
 np.save(C/'m.npy',m)
 save(C/'origen.json',dict(world=A['mundo'],offset=pos,n=count,names=ns,mat=mats,sizes=sizes.tolist()))
 print('base',len(ns),pos,count,len(mats),m.shape,limite())
def abrir(p=WRP):
 v=read(C/'origen.json');return v,np.memmap(p,dtype=vv.DTYPE,mode='r',offset=v['offset'],shape=(v['n'],))
@lru_cache(5)
def tabla(p='narva_trial.pbo'):
 f=C/p if (C/p).exists()else B/p
 with f.open('rb')as res:
  h,t,a=pbo_table(res,f.stat().st_size)
 return f,h,t,a
def recurso(path):
 if path.startswith('dz/'):return (V/'proyecto04'/path).read_bytes()
 for file in ('narva_trial.pbo','baltic_water_v30.pbo','baltic_stream_pilot.pbo'):
  f,h,t,a=tabla(file);ns=a['prefix'].replace('\\','/').lower()+'/'
  if path.startswith(ns):
   u=t[path[len(ns):]]
   with f.open('rb')as s:s.seek(u.offset);return s.read(u.size)
 raise KeyError(path)
def altura(x,z):
 u=np.clip(x/6.,0,2046.9999999);v=np.clip(2047.-z/6.,0,2046.9999999)
 i,j=v.astype(int),u.astype(int);v=v-i;u=u-j
 return h[i,j]*(1-np.maximum(u,v))+h[i+1,j+1]*np.minimum(u,v)+h[i+1,j]*np.maximum(v-u,0)+h[i,j+1]*np.maximum(u-v,0)
def xy(obj):return obj['matrix'][:,[9,11]].astype(float)
def xyz(v):return np.array([v.x,v.y,v.z],float)
def material(x,z):return rnames[mat[int(z//48),int(x//48)]]
def celda(x,z):return np.rint(2047-z/6).astype(int).clip(0,2047),np.rint(x/6).astype(int).clip(0,2047)
if __name__=='__main__':extra()
if (C/'origen.json').exists():
 info,ob=abrir()
 ns=info['names'];reg=info['sizes'];rnames=info['mat']
 mat=np.load(C/'m.npy')
 h=np.load(C/'h.npy')
 if __name__=='__main__':
  print('rangos',np.percentile(h,[0,20,50,80,95,100]),mat.min(),mat.max())
  print(Counter({n:s for n,s in zip(ns,reg)}).most_common(10))
  print(material(6000,5500))
