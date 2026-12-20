from sContorno import *
ims=['TI','TC','T102','ORE3','OC','ORE4','TO','SABA','ZT','ZPUNTA','ZLADO','VC','BA25','CHC','MGAS','ORER','OT','MGC','LYC']
sit=S/'origen'
reg=sit/'listado.json'
def descubrir():
 sit.mkdir(exist_ok=True,parents=True)
 listado={}
 for n in ims:
  x,z=np.array(anchorR[n]['target'])[::2];new=ampliar(x,z,38.)
  assert not any(i in catalog for i in new)
  for i in new:
   if i in listado:continue
   f=sit/f'{i}.npz';v=tablaS(i)
   if not f.exists():np.savez(f,*v)
   assert all(np.array_equal(a,b)for a,b in zip(np.load(f).values(),v))
   a=np.vstack(v)
   listado[i]=dict(id=i,modelo=model(i),sha=code(data(model(i))),fichero=sha(f),lo=a.min((0,1)).tolist(),hi=a.max((0,1)).tolist())
  print(n,len(new),len(listado),flush=True)
 save(reg,{str(i):u for i,u in listado.items()})
@lru_cache(None)
def cubre():return read(reg)
def vec(x,z,r):
 return [int(i)for i,u in cubre().items()if u['lo'][0]<x+r and u['hi'][0]>x-r and u['lo'][2]<z+r and u['hi'][2]>z-r]
@lru_cache(140)
def prev(i):
 if i in catalog:return final(i)
 u=cubre()[str(i)]
 f=sit/f'{i}.npz'
 assert sha(f)==u['fichero']
 with np.load(f)as p:return list(p.values())
def cerca(k,R=42.,res=935,fn=prev):
 eye,_,_=ray(k)
 target=np.array(anchorR[k]['target']);t=target-eye
 x,z=(eye+((R*.27)/np.linalg.norm(t[::2]))*t)[::2]
 return scene(x,z,R,res,fn,vec(x,z,R*.5+.5))
if __name__=='__main__':
 cambiar(bajo)
 if not reg.exists():descubrir()
 for n in sys.argv[1:]:picos(n,83.,cerca,5)
