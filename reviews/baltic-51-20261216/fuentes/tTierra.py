from tCauce import *
import struct
from base import dds
from sMundo import lzokay
import arcenesN,editaN
from scipy import ndimage as ndi
# Matriz de pesos de terreno, con el alfa y los índices de los bloques sin tocar conservados.
# Las muestras de cobertura se obtienen del último ensamblaje completo, incluidos sus vecinos.
@lru_cache(12)
def terreno(k):
 x,z,a,b=sitios[k]
 L=2*max(a,b)+16.
 if k=='COMUNA':
  d=arcenesN.obra(k,753)
  tg=np.vstack([q for i in editaN.nuevas[k]for q in (editaN.terrenoN(i),editaN.taludes(i))if len(q)])
  ga=raster(tg,*arcenesN.parcelas[k][:2],d['step'],len(d['x']))
  return dict(**d,techo=np.maximum(d['top'],ga),piezas=ga,humedo=edt(~d['water'])*d['step'])
 d=scene(x,z,L,2*int(np.ceil(L/.15))+1,proyecto,cerca(x,z,.51*L+.5))
 v=(d['w']>d['h']+.002)|(d['u']>d['j']+.001)
 return dict(**d,techo=d['h'],piezas=d['g'],humedo=edt(~v)*d['step'])
def condiciones(k,X,Z):
 d=terreno(k);x,z,a,b=sitios[k]
 pos=np.hypot((X-x)/a,(Z-z)/b)
 ix=pos<1.10
 A=X[ix];B=Z[ix]
 def toma(what):return eval2(d,d[what],A,B)
 agua=toma('humedo')
 pista=toma('d')if k=='COMUNA'else np.full_like(A,99.)
 extra=toma('piezas')-toma('t')
 return ix,pos[ix],agua,pista,extra
def aplicar_suelo(X,Z,keys,paso):
 strength=np.zeros_like(X);wood=strength.copy();green=strength.copy()
 alej=np.full_like(X,100.);via=alej.copy()
 for key in keys:
  ix,rad,water,dist,bump=condiciones(key,X,Z)
  x,z=X[ix],Z[ix]
  n=.481*np.sin(.71*x+.39*z)+.334*np.cos(.46*x-1.09*z)+.185*np.sin(1.38*x-1.57*z)
  f=.513*np.cos(1.16*x+.99*z)+.293*np.sin(.36*z-.97*x)+.194*np.cos(.88*x-1.63*z)
  banda=(1.-fade((rad+.092*n-.45)/.55))
  tol=paso*1.35+.134 if key=='COMUNA'else paso*1.13+.11
  banda*=fade((water-tol)/(.823+.245*n))*fade((dist-paso*1.48-.12)/.74)
  visible=1.-fade((bump-.036)/.222)
  banda*=.483+.517*visible
  if key in ['ZS','ZT']:
   suelo=.394+.073*n+.036*f
   pasto=.307-.056*n+.042*f
  elif key in ('TI','TN','COMUNA'):
   suelo=.407+.096*n+.071*f
   pasto=.192-.057*n+.014*f
  elif key in ('ZP','SB','TO'):
   suelo=.317+.068*n+.048*f
   pasto=.134+.064*f
  else:
   suelo=.319+.094*n+.069*f
   pasto=.235-.047*n+.082*f
  bigger=banda>strength[ix]
  wood[ix]=np.where(bigger,suelo,wood[ix]);green[ix]=np.where(bigger,pasto,green[ix])
  strength[ix]=np.maximum(banda,strength[ix])
  alej[ix]=np.minimum(alej[ix],water);via[ix]=np.minimum(via[ix],dist)
 return np.stack((wood,green,wood*0.),axis=-1)*strength[:,:,None],alej,via
def compact(t):
 r,g,b=map(int,np.rint(np.clip(t,0.,255.)*np.array([31.,63.,31.])/255.))
 return (r<<11)+(g<<5)+b
@lru_cache(None)
def descifra(x,y):
 # El mismo consumidor DDS del paquete lee los extremos reales de RGB565.
 samples=struct.pack('<2H I',x,y,0xe4e4e4e4)
 return np.array(dds(b'\xff'*8+samples,4,4,0xff05),dtype=int)[0,:,:3]
def bloque(o,pre,target,valid):
 p,q=struct.unpack_from('<HH',o,8)
 ts=target.reshape(16,3);v=valid.reshape(-1)
 g=pre.reshape(16,3).astype(int)
 cost=float(np.sum((g-ts)**2))
 if cost<190.:return o
 ids={p,q,0,compact(ts[v].mean(0)),compact(ts[v].max(0))}
 ids.update(compact(a)for a in ts[v][::3])
 ids.update(compact(a)for a in g[~v])
 best=o
 for i in sorted(ids):
  for j in sorted(ids):
   if i<=j and (i,j)!=(p,q):continue
   pal=descifra(i,j)
   dis=((pal[None,:,:]-ts[:,None,:])**2).sum(2)
   pick=np.argmin(dis,1);out=pal[pick]
   if np.any(out[~v]!=g[~v]):continue
   err=float(((out-ts)**2).sum())
   if err>=cost-.05:continue
   cost=err
   bits=sum(int(a)<<(2*m)for m,a in enumerate(pick))
   best=o[:8]+struct.pack('<HHI',i,j,bits)
 return best
def parse(src):
 start=src.index(b'GGATSFFO')+12
 off=list(struct.unpack_from('<16I',src,start));lst=[]
 for p in off:
  if p==0:break
  w,h=struct.unpack_from('<HH',src,p);cmp=(w>32767);w&=32767
  assert w==h and w==512>>len(lst)
  n=int.from_bytes(src[p+4:p+7],'little');end=p+7+n
  b=src[p+7:end]
  if cmp:b=lzokay.decompress(b,w*h)
  assert len(b)==w*h
  lst.append((w,cmp,src[p:end],b))
 assert len(lst)==8 and src[end:]==b'\0'*6
 return start,src[:off[0]],lst
def edita(ij,keys,lvl,w,b):
 i,j=ij;paso=2**lvl
 a,z=np.meshgrid(np.arange(w)*paso+.5*paso,np.arange(w)*paso+.5*paso)
 X=a-64+384*i;Z=12288-384*j+64-z
 mezcla,water,dist=aplicar_suelo(X,Z,keys,paso)
 pre=np.asarray(dds(b,w,w,0xff05))
 assert np.min(pre[:,:,3])==255
 old=pre[:,:,:3]
 cnt=np.sum(old,axis=-1)
 m=mezcla*255.*(1.-fade(cnt.astype(float)/123.))[:,:,None]
 valid=(m.sum(2)>24.)&(cnt<80)&(water>1.13*paso+.1)&(dist>1.48*paso+.1)
 target=np.where(valid[:,:,None],old+m,old).astype(float)
 posts=np.unique(np.array(np.nonzero(valid)).T//4,axis=0)
 raw=bytearray(b);ed=0
 for a,c in posts:
  sl=np.s_[a*4:a*4+4,c*4:c*4+4]
  off=(a*w//4+c)*16
  o=b[off:off+16];q=bloque(o,old[sl],target[sl],valid[sl])
  ed+=int(o!=q);raw[off:off+16]=q
 rb=bytes(raw)
 real=np.asarray(dds(rb,w,w,0xff05))
 assert np.all(real[~valid]==pre[~valid])and np.all(real[:,:,3]==pre[:,:,3])
 painted=np.any(real!=pre,axis=2)
 assert not painted.any() or np.all((real.astype(int).sum(2)-pre.astype(int).sum(2))[painted]>0)
 # En un límite duplicado en un margen se comprueba la igualdad de todos los texeles alterados.
 op={tuple(pt):tuple(map(int,val))for pt,val in zip(np.c_[X[painted],Z[painted]],real[painted])}
 q=dict(nivel=lvl,bloques=ed,texeles=int(painted.sum()),n=int(valid.sum()),agua_min_m=float(water[painted].min(initial=99.)),calzada_min_m=float(dist[painted].min(initial=99.)))
 return rb,q,op
def ruta():
 cambios();ops={};rec={}
 for ij,keys in zonas().items():
  name=capaL(*ij);p=entradaT/Path(name).name
  src=p.read_bytes()
  off,head,lista=parse(src)
  new=bytearray(head);stats=[]
  for lvl,(w,cmp,o,b) in enumerate(lista):
   struct.pack_into('<I',new,off+4*lvl,len(new))
   if lvl>1:new.extend(o);continue
   g,q,op=edita(ij,keys,lvl,w,b)
   for xy,valor in op.items():
    assert ops.setdefault((lvl,*xy),valor)==valor,(ij,xy,valor)
   stats.append(q)
   if g==b:new.extend(o);continue
   packed=lzokay.compress(g)if cmp else g
   new.extend(o[:4]);new.extend(len(packed).to_bytes(3,'little'));new.extend(packed)
  new.extend(b'\0'*6);a=bytes(new)
  if src==a:continue
  l2=parse(a)[2]
  assert l2[2:]==lista[2:]and np.all(textura(a)==np.array(dds(l2[0][3],512,512,0xff05)))
  dest=T/'project'/name
  if not dest.exists():put(dest,a)
  assert sha(dest)==code(a)
  rec[name]=dict(sitios=keys,origen=code(src),resultado=code(a),niveles=stats)
  print(ij,keys,[q['texeles']for q in stats],flush=True)
 for name,v in rec.items():
  parts=Path(name).name.split('_');i,j=map(int,parts[1:3])
  lst=parse((T/'project'/name).read_bytes())[2]
  for lev in (0,1):
   w=lst[lev][0];dst=np.asarray(dds(lst[lev][3],w,w,0xff05))
   for (l,x,z),color in ops.items():
    if l!=lev:continue
    ix=int((x-384*i+64)/(2**l));iz=int((12288-z-384*j+64)/(2**l))
    if 0<=ix<w and 0<=iz<w and (x-384*i+64)>=0 and (12288-z-384*j+64)>=0:assert tuple(dst[iz,ix])==color,(i,j,lev,x,z)
 print('capas',len(rec),'terreno 1 m',sum(k[0]==0 for k in ops),'2 m',sum(k[0]==1 for k in ops))
 save(T/'capas_T.json',dict(archivos=rec,texeles_unicos=[sum(k[0]==j for k in ops)for j in (0,1)]))
if __name__=='__main__':ruta()
