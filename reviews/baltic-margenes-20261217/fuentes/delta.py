from tierra import *
from paleta import rgb565,extremos
from numpy.lib.stride_tricks import sliding_window_view
def bloques(y):
 h,w=y.shape[:2];assert h%4==0 and w%4==0
 return y.reshape(h//4,4,w//4,4,-1).transpose(0,2,1,3,4).reshape(-1,16,y.size//w//h)
def ocupa(rows,s):
 return rows.reshape(s//4,s//4,4,4,3).transpose(0,2,1,3,4).reshape(s,s,3)
def cuantiza(original,canvas,target,active):
 # Conservar sin reempaquetar los bloques exteriores y los píxeles de agua.
 old=bloques(canvas).astype('i')
 new=bloques(target);valid=bloques(active)[:,:,0]
 tab=np.frombuffer(original,dtype=np.dtype([('a','<u2'),('b','<u2'),('bits','<u4')])).copy()
 m=np.flatnonzero((((new-old)**2).sum(2)>30.).any(1))
 if not len(m):return original
 orig=old[m];v=valid[m]
 target=new[m];oldscore=(orig-target)
 cost0=np.sum(oldscore**2,axis=(1,2))+.72*np.sum(oldscore.sum(2)**2,axis=1)
 best=np.array(cost0)
 # Los colores de partida también son candidatos. Soportar el primer caso DXT1 de 3 colores.
 def ronda(a,b):
  a=a.astype('i');b=b.astype('i')
  pal=extremos(a,b)
  choice=pal[:,None,:,:]-target[:,:,None,:]
  dis=np.sum(choice**2,axis=3)+.72*choice.sum(3)**2+15.*np.maximum(0,pal.sum(2)[:,None,:]-258.)**2
  ix=dis.argmin(2)
  calc=pal[np.arange(len(m))[:,None],ix]
  score=np.min(dis,axis=2).sum(1)
  take=(a>b)&(score<best-.01)&(~((calc!=orig).any(2)&~v).any(1))
  addr=m[take]
  bits=np.sum(ix[take].astype('u4')<<(2*np.arange(16,dtype='u4')),axis=1,dtype='u4')
  tab['a'][addr]=a[take];tab['b'][addr]=b[take];tab['bits'][addr]=bits
  best[take]=score[take]
  return ix
 ronda(tab['a'][m],tab['b'][m])
 col=target.mean(1)[:,None,:];u=target-col
 ax=np.linalg.eigh(u.transpose(0,2,1)@u)[1][:,:,-1]
 p=(u*ax[:,None,:]).sum(2)
 dim=np.arange(len(m));lo=target[dim,np.argmin(p,axis=1)];hi=target[dim,np.argmax(p,axis=1)]
 for j in range(5):
  a=rgb565(lo);b=rgb565(hi)
  ix=ronda(np.maximum(a,b),np.minimum(a,b))
  # Reoptimizar los extremos teniendo en cuenta la interpolación RGB565 del motor.
  alpha=np.array([1.,0.,2./3.,1./3.])[ix]
  beta=1.-alpha
  aa=(alpha**2).sum(1);bb=(beta**2).sum(1);ab=(alpha*beta).sum(1)
  ac=(target*alpha[:,:,None]).sum(1);bc=(target*beta[:,:,None]).sum(1)
  den=aa*bb-ab*ab
  sel=den>.01
  lo[sel]=(ac[sel]*bb[sel,None]-bc[sel]*ab[sel,None])/den[sel,None]
  hi[sel]=(bc[sel]*aa[sel,None]-ac[sel]*ab[sel,None])/den[sel,None]
  lo[~sel]=col[~sel,0]+[1.4,1.3,1.5];hi[~sel]=col[~sel,0]-[2.,1.4,2.]
 return tab.tobytes()
def encaje(path):
 return (work/'v2'/'proyecto'/path).read_bytes() if (work/'v2'/'proyecto'/path).is_file()else data(path)
@lru_cache(6)
def arbol(i,j):
 return textura(encaje(capa(i,j)))[:,:,:3].astype(float)/255.
def fondo(xx,zz):
 i,j=int(xx.mean()//384),int((12288-zz.mean())//384)
 n=arbol(i,j)
 pos=np.stack([12288-zz-384*j+63.5,xx-384*i+63.5])
 assert pos.min()>=0 and pos.max()<=511
 return np.stack([ndi.map_coordinates(n[:,:,l],pos,order=1)for l in range(3)],axis=-1)
regiones={'ZT':['ZS','ZT'],'ZB':['ZP'],'ZHEL':['ZP'],'SABA':['SA','SB'],'TI':['TI','TF'],'KUREYA':['KR','KO']}
@lru_cache(3)
def cortes(k):
 x,z,a,b=centros[k];L=2.7*max(a,b)+6.5
 d=mesa(x,z,L,2*int(np.ceil(L/.087))+1)
 suelo=d['g']>d['terra']-.001
 y=ndi.distance_transform_edt(suelo)*d['st']
 d.update(banda=y,rel=d['h']-d['terra'])
 return {s:d[s]for s in ('n','x','z','st','banda','rel','dist','wet','m','tipo')}
def cambio(r,l,old):
 # Tono más cercano al de la vegetación adyacente justo en la costura, con
 # grano grueso limitado al cauce. Las dos vertientes usan el mismo campo mundial.
 reg0=reg[r];paso=reg0['paso']*(1<<l);n=old.shape[0]
 u=(np.arange(n)+.5-.5*n)*paso
 X,Z=np.meshgrid(reg0['centro'][0]+u,reg0['centro'][1]-u)
 out=old.astype(float);mix=np.zeros_like(X);seco=np.zeros_like(X,bool)
 for k in regiones[r]:
  a,b,sx,sz=centros[k]
  keep=(np.hypot((X-a)/sx,(Z-b)/sz)<1.22)
  if not np.any(keep):continue
  x=X[keep];z=Z[keep]
  d=cortes(k)
  rd=lambda nm,ord=1:tomar(d,nm,x,z,ord)
  agua=rd('dist');borde=rd('banda');altura=rd('rel')
  foco=mascara(k,x,z)
  wet=rd('wet',0)
  piedra=np.isin(rd('m',0),reg0['id'])&(rd('tipo',0)==(3 if r=='ZHEL'else 2))
  s,t=oleos(x,z)
  w=.41*np.sin(3.21*x+.91*z)+.29*np.cos(1.47*z-4.9*x)+.3*np.sin(2.23*x-4.2*z)
  seco[keep]|=(~wet)&(agua>.73*paso+.018)
  orilla=fade((agua-.063-.103*s-.065*w)/(.76+.158*t))
  contacto=np.maximum(1.-fade((borde-.19-.13*s-.103*w)/1.13),1.-fade((altura-.041)/.19))
  efecto=(.58+.42*contacto)*orilla
  # Suavizar las juntas entre los diferentes materiales de la unión.
  if r in ('ZB','ZHEL','KUREYA'):efecto=(.78+.22*contacto)*orilla
  fuerza=efecto*foco*(~wet)*piedra*(agua>.73*paso+.018)
  weights=fondo(x,z)
  conif=weights[:,0];hoja=weights[:,1]+weights[:,2]
  cov=np.clip(.24+.44*(conif+hoja)+.082*contacto+.093*t+.086*w,.12,.87)
  if r=='ZHEL':cov=np.minimum(.89,cov+.14)
  if r in ('ZB','KUREYA'):cov=np.minimum(.9,cov+.064)
  frac=np.clip((.258+.48*conif+.091*s+.062*w),.16,.71)
  grava=np.clip(.031+.061*(1-contacto)-.02*t+.02*w,.012,.165)
  rgb=np.stack([grava,cov*frac,cov*(1.-frac)],axis=1)*255.
  take=fuerza>mix[keep]
  out[keep]=np.where(take[:,None],old[keep]+fuerza[:,None]*(rgb-old[keep]),out[keep])
  mix[keep]=np.maximum(mix[keep],fuerza)
 return out,(mix>1.e-6)&seco
def genera(folder=work/'v2'):
 src=data(mask);kind,offset,head,mips=extraer(src);stats=defaultdict(list)
 edited={}
 for l,(w,packed,q,b) in enumerate(mips[:4]):
  grid=np.frombuffer(b,dtype='u1').reshape(w//4,w//4,8).copy()
  for r in regiones:
   n=672>>l;left,top=np.array(reg[r]['esquina'])>>(l+2)
   sl=np.s_[top:top+n//4,left:left+n//4]
   crop=grid[sl].tobytes()
   a=np.asarray(dds(crop,n,n,kind));assert np.all(a[:,:,3]==255)
   old=a[:,:,:3];t,active=cambio(r,l,old)
   t=np.where(active[:,:,None],t,old)
   new=cuantiza(crop,old,t,active)
   real=np.asarray(dds(new,n,n,kind))
   changed=np.any(a!=real,axis=-1)
   assert np.all(real[:,:,3]==255)and not np.any(changed&~active)
   if not changed.any():continue
   cov=(reg[r]['paso']*(1<<l))**2*changed.sum()
   stats[r].append(dict(nivel=l,ancho=n,texeles=int(changed.sum()),m2=round(float(cov),2),sin_cambios_fuera=True,previo=code(crop),ahora=code(new)))
   grid[sl]=np.frombuffer(new,dtype='u1').reshape(n//4,n//4,8)
  edited[l]=grid.tobytes()
  print(l,[(s,z[-1]['texeles'])for s,z in stats.items()if z[-1]['nivel']==l],flush=True)
 a=reunir(src,edited);assert set(stats)==set(regiones)
 p=put(folder/'proyecto'/mask,a)
 assert code(a)==sha(p)and code(a)!=mix['mascara']
 check=textura(a)
 assert check[:,:,3].min()==255 and np.array_equal(check,np.asarray(dds(edited[0],4096,4096,0xff01)))
 save(folder/'borde.json',dict(ruta=mask,base=code(src),resultado=code(a),zonas=dict(stats),niveles_lejanos_identicos=True))
if __name__=='__main__':genera()
