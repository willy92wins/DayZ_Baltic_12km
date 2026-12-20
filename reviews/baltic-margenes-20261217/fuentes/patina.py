from aporte import *
from delta import cuantiza
from paleta import extraer,reunir
# Los centros de los UV están ligados al relieve. Reusar únicamente las ventanas de las cuatro orillas.
@lru_cache(8)
def localmask(i,j):
 path=capa(i,j);p=XROOT/'v3/proyecto'/path
 return textura(p.read_bytes() if p.exists() else data(path))[:,:,:3].astype(float)/255.
def composicion(x,z):
 i,j=int(x.mean()//384),int((12288-z.mean())//384)
 n=localmask(i,j)
 pos=np.stack([12288-z-384*j+63.5,x-384*i+63.5])
 assert pos.min()>=0 and pos.max()<=511
 return np.stack([ndi.map_coordinates(n[:,:,l],pos,order=1)for l in range(3)],axis=-1)
def mezclaX(n,l,old):
 tag=parches[n][1];info=reg[tag];step=info['paso']*(1<<l);r=old.shape[0]
 u=(np.arange(r)+.5-.5*r)*step
 X,Z=np.meshgrid(info['centro'][0]+u,info['centro'][1]-u)
 d=conjunto(n)
 ix=(abs(X-d['x'])<.49*d['n']*d['st'])&(abs(Z-d['z'])<.49*d['n']*d['st'])
 x=X[ix];z=Z[ix]
 signed=region(n,x,z)
 sample=lambda name,ord=1:tomar(d,name,x,z,ord)
 water=sample('dist')
 # Extender la máscara más allá del recorte de la capa. No teñir la cara mojada del cauce.
 dry=(water>.73*step+.019)&(~sample('wet',0))
 t=fade((water-.033)/.79)
 envelope=fade((signed+.194)/.238)*fade((sample('terra')-sample('h')+.16)/.158)
 peso=np.minimum(.944,.86*envelope)*(.42+.58*t)
 s,w=oleos(x,z)
 g=.41*np.sin(4.09*x+2.03*z)+.27*np.cos(1.54*z-3.1*x)+.32*np.sin(1.39*x-4.4*z)
 land0=composicion(x,z);suma=land0.sum(1)
 alluv=.17+.066*s-.053*w+.036*g
 leaf=np.clip(.22+.39*suma+.072*g+.132*w+.071*s,.114,.85)
 if n=='Entrante':leaf=np.clip(leaf+.11,.29,.88)
 if n=='Lado':leaf=np.clip(leaf+.18,.19,.88)
 ratio=np.clip(.32+.31*land0[:,0]-.135*w,.22,.71)
 humus=leaf*(.18+.82*t)
 gravel=(1.-t)*np.clip(alluv,.057,.27)+t*np.clip(.047+.021*w+.025*s-.024*g,.011,.094)
 target=np.stack([gravel,humus*ratio,humus*(1-ratio)],axis=1)
 assert target.sum(1).max()<1.016
 mask0=dry&(peso>.01)
 out=old.astype(float)
 out[ix]=np.where(mask0[:,None],old[ix]+(255*target-old[ix])*peso[:,None],old[ix])
 flags=np.zeros_like(X,dtype=bool);flags[ix]=mask0
 return out,flags
def fabrica():
 root=XROOT/'v3';src=(work/'v2/proyecto'/mask).read_bytes()
 kind,g,h,mips=extraer(src);new={};areas=defaultdict(list)
 for l,(w,packed,q,b) in enumerate(mips[:4]):
  grid=np.frombuffer(b,dtype='u1').reshape(w//4,w//4,8).copy()
  for nm,(mid,rg,*_)in parches.items():
   left,top=np.array(reg[rg]['esquina'])>>(l+2);n=672>>l
   sl=np.s_[top:top+n//4,left:left+n//4];orig=grid[sl].tobytes()
   a=np.asarray(dds(orig,n,n,kind));assert a[:,:,3].min()==255
   target,active=mezclaX(nm,l,a[:,:,:3])
   built=cuantiza(orig,a[:,:,:3],target,active)
   bb=np.asarray(dds(built,n,n,kind))
   changed=np.any(a!=bb,axis=2)
   assert bb[:,:,3].min()==255 and not changed[~active].any()
   areas[nm].append(int(changed.sum()))
   grid[sl]=np.frombuffer(built,dtype='u1').reshape(n//4,n//4,8)
  new[l]=grid.tobytes()
 out=reunir(src,new)
 assert all(row[0]>25 for row in areas.values())
 put(root/'proyecto'/mask,out)
 q=read(work/'v2/borde.json');q['anterior_mascara']=q.pop('resultado');q['resultado']=code(out);q['extension']=dict(areas)
 save(root/'borde.json',q);print(q['resultado'],dict(areas))
if __name__=='__main__':fabrica()
