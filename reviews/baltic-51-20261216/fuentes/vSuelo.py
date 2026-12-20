from tTierra import *
vx=D/'V'
# Reducir el brillo de la grava seca del terreno. Solo se redistribuyen
# pesos en muestras ya cambiadas en T, sin extender el área ni cambiar el agua.
def ajustar(ij,keys,lvl,w,b,org):
 i,j=ij;paso=2**lvl
 a,z=np.meshgrid(np.arange(w)*paso+.5*paso,np.arange(w)*paso+.5*paso)
 X=a-64+384*i;Z=12288-384*j+64-z
 old=np.asarray(dds(org,w,w,0xff05))
 pre=np.asarray(dds(b,w,w,0xff05))
 raw=bytearray(b);ed=0
 same=np.all(old==pre,axis=2)
 target=pre[:,:,:3].astype(float)
 if np.any(~same):
  x=X[~same];z=Z[~same]
  wgt=np.zeros_like(x)
  for key in keys:
   if key not in ['ZS','ZT','ZP','SB','COMUNA','TI']:continue
   xc,zc,rx,rz=sitios[key]
   if key=='SB':xc,zc,rx,rz=5966.3,4484.,7.1,5.2
   elif key=='ZS':xc,zc,rx,rz=1407.94,1115.51,6.1,6.7
   elif key=='ZT':xc,zc,rx,rz=1421.54,1134.76,6.25,7.3
   elif key=='TI':xc,zc,rx,rz=11265.74,6548.17,4.6,4.
   r=np.hypot((x-xc)/rx,(z-zc)/rz)
   corr=.893 if key in ['ZS','ZT','ZP','SB']else .736
   wgt=np.maximum(wgt,corr*(1.-fade((r+.067*np.sin(1.11*x+.82*z)-.491)/.541)))
  q=pre[~same,:3].astype(float)
  # Potenciar la hojarasca en suelo desnudo. Conservar los huecos sin
  # saturar el total de los canales de bosque, hierba y pasto alto.
  ratio=q[:,:2].sum(1)/255.
  gain=wgt*np.clip((ratio-.082)/.24,0.,1.)
  soil=.594+.049*np.cos(.87*x-1.6*z)+.039*np.sin(1.17*x+.6*z)
  green=.331-.045*np.sin(.66*x+1.55*z)+.02*np.cos(1.32*x+.92*z)
  ideal=np.c_[soil,np.minimum(green,.941-soil),np.zeros_like(soil)]*255.
  target[~same]=q+(ideal-q)*gain[:,None]
 valid=(np.max(abs(target-pre[:,:,:3]),axis=-1)>6.)&~same
 posts=np.unique(np.array(np.nonzero(valid)).T//4,axis=0)
 for a,c in posts:
  sl=np.s_[a*4:a*4+4,c*4:c*4+4]
  off=(a*w//4+c)*16
  o=b[off:off+16];q=bloque(o,pre[sl][:,:,:3],target[sl],valid[sl])
  ed+=int(o!=q);raw[off:off+16]=q
 rb=bytes(raw)
 real=np.asarray(dds(rb,w,w,0xff05))
 assert np.all(real[~valid]==pre[~valid]) and np.all(real[:,:,3]==pre[:,:,3])
 painted=np.any(real!=pre,axis=2)
 assert not np.any(painted&same)
 ops={tuple(pt):tuple(map(int,val))for pt,val in zip(np.c_[X[painted],Z[painted]],real[painted])}
 q=dict(nivel=lvl,bloques=ed,texeles=int(painted.sum()),n=int(valid.sum()),grava_antes_pct=None,grava_ahora_pct=None)
 if painted.any():
  vals=[float(np.mean(100-100.*h[painted,:3].sum(1)/255.))for h in (pre,real)]
  q.update(grava_antes_pct=vals[0],grava_ahora_pct=vals[1])
  assert vals[1]<vals[0] and np.max(real[painted,:3].sum(1))<=255.
 return rb,q,ops
def terrenoV():
 cambios()
 cat=read(T/'capas_T.json')
 ops={}
 for name,v in cat['archivos'].items():
  i,j=map(int,Path(name).name.split('_')[1:3])
  org=(entradaT/Path(name).name).read_bytes()
  src=(T/'project'/name).read_bytes()
  assert code(org)==v['origen'] and code(src)==v['resultado']
  pre=parse(org)[2];off,head,lista=parse(src)
  new=bytearray(head);stats=[]
  for lvl,(w,cmp,o,b) in enumerate(lista):
   struct.pack_into('<I',new,off+4*lvl,len(new))
   if lvl>1:new.extend(o);continue
   g,q,op=ajustar((i,j),v['sitios'],lvl,w,b,pre[lvl][3])
   for xy,valor in op.items():
    assert ops.setdefault((lvl,*xy),valor)==valor,(i,j,xy,valor)
   stats.append(q)
   if g==b:new.extend(o);continue
   packed=lzokay.compress(g)if cmp else g
   new.extend(o[:4]);new.extend(len(packed).to_bytes(3,'little'));new.extend(packed)
  new.extend(b'\0'*6);a=bytes(new)
  if a==src:enlaceV(T/'project'/name,vx/'project'/name)
  assert parse(a)[2][2:]==lista[2:]
  dest=vx/'project'/name
  if not dest.exists():put(dest,a)
  assert sha(dest)==code(a)
  v.update(previo_T=v['resultado'],resultado=code(a),ajuste_V=stats)
  print(i,j,v['sitios'],[(u['texeles'],round(u['grava_antes_pct'] or 0,1),round(u['grava_ahora_pct'] or 0,1))for u in stats])
 for name,v in cat['archivos'].items():
  i,j=map(int,Path(name).name.split('_')[1:3])
  lst=parse((vx/'project'/name).read_bytes())[2]
  for lev in (0,1):
   w=lst[lev][0];dst=np.asarray(dds(lst[lev][3],w,w,0xff05))
   for (l,x,z),color in ops.items():
    if l!=lev:continue
    ix=int((x-384*i+64)/(2**l));iz=int((12288-z-384*j+64)/(2**l))
    if 0<=ix<w and 0<=iz<w and (x-384*i+64)>=0 and (12288-z-384*j+64)>=0:assert tuple(dst[iz,ix])==color,(i,j,lev,x,z)
 cat['ajuste_V']=[sum(k[0]==j for k in ops)for j in (0,1)]
 print('ajustadas',cat['ajuste_V'])
 save(vx/'capas_T.json',cat)
if __name__=='__main__':
 from sBTaller import enlace as enlaceV
 terrenoV()
