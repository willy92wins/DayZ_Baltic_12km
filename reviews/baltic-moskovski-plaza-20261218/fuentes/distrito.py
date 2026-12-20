"""Lectura acotada de las capas de terreno que coinciden con la plaza, con el códec anterior."""
from parque import *
from territorio import TALLER
from lectura_paa import lzokay,dds
import ast,ctypes as ct
def codec():
 # Herramientas DXT verificadas del poblamiento. No volver a la muestra previa a la estación.
 p=PREV/'fuentes/revestir.py'
 funciones=[u for u in ast.parse(p.read_text('utf8')).body if isinstance(u,ast.FunctionDef)and u.name in ('herramientas','ancho','decode','contrastar')]
 ctx=dict(SE=SS,TMP=TALLER,ROOT=W,Path=Path,ast=ast,sha=sha,ct=ct,dds=dds,struct=struct,lzokay=lzokay,np=np,lru_cache=lru_cache)
 exec(compile(ast.Module(funciones,[]),str(p),'exec'),ctx)
 ctx['extraer'],ctx['empaquetar'],ctx['ensamblar']=ctx['herramientas']()
 ctx['paa']=inputs
 return ctx
@lru_cache(1)
def inputs():
 archivos={}
 _,ta,_=table(PRIV/PBO)
 with (PRIV/PBO).open('rb') as f:
  for i,j in [(22,5),(23,5)]:
   for t,e in [('m','lca'),('s','lco')]:
    p='data/layers/%s_%03d_%03d_%s.paa'%(t,i,j,e)
    archivos[i,j,t]=p,get(f,ta[p])
 return archivos
ctx=codec()
extraer=ctx['extraer'];empaquetar=ctx['empaquetar'];ensamblar=ctx['ensamblar'];ancho=ctx['ancho'];decode=ctx['decode']
def muestra(d=None):
 for (i,j,k),(n,b)in inputs().items():
  pre=d[n][0]if d and n in d else b
  t,_,_,m=extraer(pre)
  a=decode(m[0],t)
  X,_,_,Y=ancho(i,j)
  r={'parterre':[11,-12],'árbol':[-11,-11],'anden':[-4,-20],'rampa':[-4,-24],'trasera':[1,8],'entrada':[-22,4],'curva':[-16,-12],'hierba':[14,-18],'tierra':[1,-11],'ala':[15,-7]}
  pts=np.floor((xz(list(r.values()))-[X,Y])*[1,-1]).astype(int)
  print(i,j,k,str({name:a[y,x,:3].tolist() for (x,y),name in zip(pts,r)if 0<=x<512 and 0<=y<512}),flush=True)
if __name__=='__main__':muestra()
