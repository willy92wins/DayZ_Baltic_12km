from ribete import *
from patina import mezclaX,cuantiza
def extender():
 root=YROOT/'v3';src=(XROOT/'v3/proyecto'/mask).read_bytes()
 kind,g,h,mips=extraer(src);areas=defaultdict(list)
 blocks={l:np.frombuffer(b,dtype='u1').reshape(w//4,w//4,8).copy()for l,(w,packed,q,b) in enumerate(mips[:4])}
 for nm,(mid,rg,*_)in ajustes.items():
  if nm=='Fondo':continue
  # El fondo sigue leyendo los pesos sumergidos del propio Tigoda.
  for l,grid in blocks.items():
   left,top=np.array(reg[rg]['esquina'])>>(l+2);n=672>>l
   sl=np.s_[top:top+n//4,left:left+n//4];orig=grid[sl].tobytes()
   a=np.asarray(dds(orig,n,n,kind));assert a[:,:,3].min()==255
   target,active=mezclaX(nm,l,a[:,:,:3])
   built=cuantiza(orig,a[:,:,:3],target,active)
   bb=np.asarray(dds(built,n,n,kind));changed=np.any(a!=bb,axis=2)
   assert bb[:,:,3].min()==255 and not changed[~active].any()
   areas[nm].append(int(changed.sum()))
   grid[sl]=np.frombuffer(built,dtype='u1').reshape(n//4,n//4,8)
  print(nm,areas[nm],flush=True);conjunto.cache_clear();gc.collect()
 out=reunir(src,{l:v.tobytes()for l,v in blocks.items()})
 assert all(row[0]>25 for row in areas.values())
 put(root/'proyecto'/mask,out)
 q=read(XROOT/'v3/borde.json');q['mascara_x']=q.pop('resultado');q['resultado']=code(out);q['extension_y']=dict(areas)
 assert q['mascara_x']==code(src)
 save(root/'borde.json',q);print(q['resultado'])
if __name__=='__main__':extender()
