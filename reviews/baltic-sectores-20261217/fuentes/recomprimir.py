from textura import *
import threading,ctypes as ct,concurrent.futures as fx
# Biblioteca del compilador instalado. Solo durante la preparación, sin distribuir binarios.
# https://www.oberhumer.com/opensource/lzo/download/lzo-2.10.tar.gz
# SHA256 c0f892943208266f9b6543b3ae308fab6284c5c90e627931446fb49b4221a072
# include/lzo/lzoconf.h:32,91-96,284-299,326-343. include/lzo/lzo1x.h:62-64,114-119. examples/simple.c:59.
dll=Path(shutil.which('g++.exe')).with_name('liblzo2-2.dll')
pin='ad9945e0186a860489725a8da69197e088e0132f8899b83e6e3b4c26fba7d993'
assert sha(dll)==pin and ct.sizeof(ct.c_size_t)==8 and ct.sizeof(ct.c_long)==4
lib=ct.CDLL(str(dll))
lib.lzo_version.argtypes=[];lib.lzo_version.restype=ct.c_uint
assert lib.lzo_version()==0x20a0
init=lib.__lzo_init_v2;init.argtypes=[ct.c_uint]+[ct.c_int]*9;init.restype=ct.c_int
assert init(0x20a0,2,4,4,4,8,8,8,8,48)==0
comprimir=lib.lzo1x_999_compress;abrir=lib.lzo1x_decompress_safe
for f in [comprimir,abrir]:
 f.restype=ct.c_int;f.argtypes=[ct.c_void_p,ct.c_size_t,ct.c_void_p,ct.POINTER(ct.c_size_t),ct.c_void_p]
local=threading.local()
def nuevo(data,old):
 n=len(data);b=n+n//16+67;assert n<=512*512
 if not hasattr(local,'workspace'):local.workspace=ct.create_string_buffer(14*16384*2)
 z=ct.create_string_buffer(b);k=ct.c_size_t(b)
 assert comprimir(data,n,z,ct.byref(k),local.workspace)==0 and k.value<=b
 raw=z.raw[:k.value]
 if len(raw)>=len(old):return old
 z0=ct.create_string_buffer(n);m=ct.c_size_t(n)
 assert abrir(raw,len(raw),z0,ct.byref(m),None)==0 and m.value==n and z0.raw==data
 assert lzokay.decompress(raw,n)==data
 return raw
def recodificar(inp):
 nam,src=inp
 k,offset,head,mips=extraer(src);out=bytearray(head)
 antes=[];ahora=[]
 for j,(w,packed,m,raw)in enumerate(mips):
  struct.pack_into('<I',out,offset+j*4,len(out))
  old=m[7:]
  if packed and j<5:
   tmp=nuevo(raw,old)
   if len(tmp)<len(old):antes.append((old,len(raw)));ahora.append((tmp,len(raw)))
  else:tmp=old
  out.extend(m[:4]);out.extend(len(tmp).to_bytes(3,'little'));out.extend(tmp)
 out.extend(b'\0'*6);out=bytes(out)
 # Independiente del compresor y de su descodificador seguro. Volver a leer cada mip con el lector original de Baltic.
 v,of,hd,post=extraer(out)
 assert len(post)==len(mips)and k==v and of==offset and head[:of]==hd[:of]and head[of+64:]==hd[of+64:]
 assert all((u[0],u[1],u[3])==(v[0],v[1],v[3])for u,v in zip(mips,post))
 assert len(src)>=len(out)
 return nam,out,antes,ahora
def prueba(origen):
 with zipfile.ZipFile(origen/'piel.zip')as f:
  ix=np.linspace(0,len(f.namelist())-1,64).round().astype(int)
  pares=[(f.namelist()[i],f.read(f.namelist()[i]))for i in ix]
 t0=time.monotonic()
 with fx.ThreadPoolExecutor(2)as pool:res=list(pool.map(recodificar,pares))
 print('segundos',time.monotonic()-t0,'bytes',sum(len(q[1])for q in pares),sum(len(q[1])for q in res),flush=True)
 a=[x for q in res for x in q[2]];b=[x for q in res for x in q[3]]
 print('pares',len(a),sum(x[1]for x in a))
 if not a:return
 def medir(p):
  tm=time.perf_counter();chk=0
  for _ in range(3):
   for raw,n in p:chk+=len(lzokay.decompress(raw,n))
  assert chk==sum(x[1]for x in a)*3
  return (time.perf_counter()-tm)*1000/3
 medir(a);medir(b)
 v=[(medir(a),medir(b))if j%2==0 else (medir(b),medir(a))[::-1]for j in range(12)]
 print('ms por lote',np.percentile(v,[25,50,75],axis=0).round(2),flush=True)
if __name__=='__main__':prueba(D/sys.argv[1])
