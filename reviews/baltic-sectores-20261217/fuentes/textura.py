from definitivo import *
import ctypes as ct,ast
def herramientas():
 p=M/'fuentes/paleta.py'
 assert sha(p)=='57e0ad2b50c4704ced1fb19aed10ad2506fc943b82f8dc025c93b23bfc2ef230'
 funcs=[a for a in ast.parse(p.read_text(encoding='utf8')).body if isinstance(a,ast.FunctionDef)and a.name in ('extraer','reunir','inv565','extremos','autover')]
 sc=dict(np=np,struct=struct,lzokay=lzokay,dds=dds)
 exec(compile(ast.Module(funcs,[]),str(p),'exec'),sc);sc['autover']()
 return sc['extraer'],sc['reunir']
extraer,reunir=herramientas()
@lru_cache(1)
def motor():
 dll=D/'tex.dll'
 f=ct.CDLL(str(dll.resolve())).alterar
 f.argtypes=[ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_void_p,ct.c_void_p];f.restype=ct.c_int
 return f
def empaquetar(raw,tipo,old,goal,mask):
 w=len(old);assert old.shape==(w,w,4) and goal.shape==(w,w,3)and mask.shape==(w,w)
 pre=np.ascontiguousarray(old,dtype='B');act=np.ascontiguousarray(mask,dtype='B')
 meta=np.ascontiguousarray(goal,dtype='B')
 assert np.max(act)<16
 out=np.frombuffer(raw,dtype='B').copy();assert len(out)==w*w//(1 if tipo==0xff05 else 2)
 mod=motor()(w,tipo,out.ctypes.data,pre.ctypes.data,meta.ctypes.data,act.ctypes.data)
 assert mod>=0
 buf=out.tobytes()
 post=np.array(dds(buf,w,w,tipo))
 diff=np.any(old[:,:,:3]!=post[:,:,:3],axis=2)
 assert not diff[act==0].any()
 assert np.array_equal(old[:,:,3],post[:,:,3])
 if tipo==0xff05:assert (post[diff,:3].sum(1)<=260).all()
 return buf,post,mod
def ensamblar(src,data,rgba):
 b=bytearray(reunir(src,data))
 if b!=src:
  i=src.index(b'GGATCGVA');assert src[i+8:i+12]==bytes([4,0,0,0])
  b[i+12:i+16]=np.uint8(np.rint(rgba.mean(axis=(0,1)))[[2,1,0,3]]).tobytes()
 return bytes(b)
def muestra():
 rng=np.random.default_rng(974)
 for k in ['m','s']:
  for i,j in [(14,16),(15,21),(11,4)]:
   b=recurso(capa(i,j,k));tipo,ofs,hdr,fragmentos=extraer(b)
   w,l,p,raw=fragmentos[0];old=np.array(dds(raw,w,w,tipo));goal=np.uint8(np.rint(.72*old[:,:,:3]+.28*np.array([45,90,90])))
   permiso=rng.random((w,w))>.4
   q,post,mod=empaquetar(raw,tipo,old,goal,permiso)
   v=ensamblar(b,{0:q},post)
   assert np.array_equal(principal(v),post[:,:,:3])
   assert np.array_equal(principal(b),old[:,:,:3])
   print(i,j,k,mod,len(v),'cambiados',np.sum(np.any(post!=old,2)),'meta',np.max(abs(goal.astype(int)-old[:,:,:3])),flush=True)
   if not j==4:
    a=extraer(recurso(capa(i+1,j,k)))[3]
    print('bordes',[np.count_nonzero(np.frombuffer(x[3],'B').reshape(x[0]//4,-1)[:,-len(x[3])//x[0]:]!=np.frombuffer(y[3],'B').reshape(y[0]//4,-1)[:,:len(y[3])//x[0]])for x,y in list(zip(fragmentos,a))[:5]])
if __name__=='__main__':muestra()
