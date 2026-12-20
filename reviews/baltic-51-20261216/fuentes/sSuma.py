from sFondo import *
rv=read(root/'comparado.json')
@lru_cache(None)
def anteriores():
 a={}
 for i,r in rv.items():
  if 'caras_publicadas'not in r:continue
  t=prev(int(i));assert list(map(len,t))==r['caras_publicadas']
  g=np.vstack(t)
  a[int(i)]=(g.min((0,1)),g.max((0,1)))
 return a
def con_base(x,z,r):
 return sorted(set(vec(x,z,r))|{i for i,(l,h)in anteriores().items()if h[0]>x-r and h[2]>z-r and l[0]<x+r and l[2]<z+r})
def tablero(k,R=42.,res=935,fn=prev):
 eye,_,_=ray(k)
 target=np.array(anchorR[k]['target']);t=target-eye
 x,z=(eye+((R*.27)/np.linalg.norm(t[::2]))*t)[::2]
 return scene(x,z,R,res,fn,con_base(x,z,R*.5+.5))
if __name__=='__main__':
 cambiar(bajo)
 import sLista
 diff={}
 for k,(x,z) in sLista.lista.items():
  r=7.1
  more=set(con_base(x,z,r))-set(reach(x,z,r))-set(vec(x,z,r+.8))
  if more:
   a=scene(x,z,r*2,255,prev,vec(x,z,r+.8))
   b=scene(x,z,r*2,255,prev,con_base(x,z,r+.8))
   m0=a['w']>a['h']+.008;m1=b['w']>b['h']+.008
   if np.any(a['h']!=b['h']):
    diff[k]=[sorted(more),int(np.sum(m0!=m1))]
 print(diff);save(S/'cobertura.json',diff)
 for k in sys.argv[1:]:picos(k,83.,tablero,7)
