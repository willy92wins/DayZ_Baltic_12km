from reconocer import *
from planta_s import palette
import base64
@lru_cache(1)
def limites():return dict(np.load(a0/'lim.npz'))
@lru_cache(6)
def georef(k):
 t=capa(k);lo=t[:,:,::2].min(axis=1);hi=t[:,:,::2].max(axis=1)
 return t,sh.STRtree(sh.box(*lo.T,*hi.T))
def zonaT(k,x,z,r,ids=False):
 t,tr=georef(k);ii=tr.query(sh.box(x-r,z-r,x+r,z+r))
 return (t[ii],capa(k+'id')[ii])if ids else t[ii]
def relieve(x,z,r,n,T=G0):
 st=r*2/(n-1)
 xx,zz=np.meshgrid(x+np.linspace(-r,r,n),z-np.linspace(-r,r,n))
 base=suelo(T,xx,zz)
 cap=lambda k:raster(zonaT(k,x,z,r),x,z,st,n)
 return base,cap('vista'),cap('gravaV')
def analisis():
 l=limites()
 for k in ('vista','gravaV','agua','grava'):georef(k)
 # Recorrer por sectores de 192 m. Franja de 3 m a ambos lados para evitar fronteras entre sectores.
 rec={k:np.zeros((2048,2048),dtype='f4')for k in ('orilla','agua','salto','zanja','borde','roca','seco','diente','desfase','ancho')}
 def acum(k,y):
  idx=np.nonzero(y>.0002);np.maximum.at(rec[k],(rids[idx[0]],cols[idx[1]]),y[idx])
 for i in range(64):
  for j in range(64):
   if not l['agua'][32*i:32*i+32,32*j:32*j+32].any():continue
   x,z=j*192+96,12282-(i*192+96)
   n=265;rr=99.
   cols=np.clip(np.rint((np.arange(n)*.75+x-rr)/6).astype(int),0,2047)
   rids=np.clip(2047-np.rint((z+rr-np.arange(n)*.75)/6).astype(int),0,2047)
   a,w,b=relieve(x,z,rr,n)
   f=np.maximum(a,b);v=np.maximum(w,f);d=w-f;wet=d>.008
   if not wet.any():continue
   ok=np.zeros_like(wet);ok[4:-4,4:-4]=1
   ma=lambda y,k=3:ndi.maximum_filter(y,k)
   mi=lambda y,k=3:ndi.minimum_filter(y,k)
   rim=(ma(wet)!=mi(wet))&ok
   acum('agua',ok&wet);acum('orilla',rim)
   acum('ancho',mi(wet,7)&ok)
   acum('salto',np.maximum(0,(w-mi(v)))*wet*rim)
   acum('zanja',np.maximum(0,f-mi(v))*ok*(~wet)*ma(wet,9))
   acum('borde',np.maximum(0,b-a)*ok*(~wet)*(mi(b)<-75)*ma(wet,9))
   acum('roca',np.maximum(0,f-a)*ok*(~wet))
   acum('seco',np.maximum(0,f-w)*ok*(~wet)*(w>-75)*mi(w>-75,3)*ma(wet,9))
   # Curvatura de la línea de agua a escalas de 2 y 5 m.
   m=ndi.gaussian_filter(wet.astype('f4'),2.1)
   cam=ndi.gaussian_filter(wet.astype('f4'),5.1)
   acum('diente',np.abs(cam-m)*rim)
   if (w>-75).any():
    u=raster(zonaT('agua',x,z,rr),x,z,.75,n)
    g=raster(zonaT('grava',x,z,rr),x,z,.75,n)
    acum('desfase',np.maximum(0,np.minimum(1.5,d))*mi(wet,3)*ok*(u<=np.maximum(g,a)))
  if i%16==15:print('Z',z,flush=True)
 np.savez_compressed(a0/'rec.npz',**rec)
def lista():
 l=limites();g=dict(np.load(a0/'rec.npz'));m=l['lejos']
 print('orilla,agua',[(k,int((v>0).sum()),int(((v>0)&m).sum())) for k,v in g.items()])
 for k in ['salto','borde','zanja','diente','desfase']:
  a=g[k]*m
  r,c=np.where((a>0)&(a==ndi.maximum_filter(a,size=17)))
  q=np.argsort(-a[r,c])[:10]
  print(k,len(r),np.percentile(a[a>0],[50,99,100]).round(2) if len(r)else 0)
  print(' '.join('%d/%d=%.2f'%(x*6,12282-y*6,a[y,x])for y,x in zip(r[q],c[q])))
def fotoTerr(x,z,r,archivo,n=440,T=G0):
 a,b,c=relieve(x,z,r,n,T);f=np.maximum(a,c);wet=b>f
 y=np.median(b[wet]) if wet.any()else np.median(a)
 p=palette(np.maximum(b,f)-y,np.maximum(0,b-f),r*2/(n-1),'')
 Path(archivo).write_bytes(base64.b64decode(p.split(',')[1]))
if __name__=='__main__':
 if not (a0/'rec.npz').exists():analisis()
 lista()
