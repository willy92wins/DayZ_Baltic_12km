from relectura_y import *
def preparar(box,series):
 p=box/'forma';p.mkdir(exist_ok=True)
 aux={i:objnew(i,r) for i,r in catalog(*series).items()}
 T=np.load(D/'relieveY.npy')
 areas=[(n,x,z,2*r,[i,16821309]if i==ORE else [i])for i,(x,z,r,n)in sitios.items()if i in aux]+[(n,x+2,z,44 if V1 in ids or V2 in ids else 32,ids)for n,x,z,ids in sets]
 data={}
 for j,(n,x,z,width,ids) in enumerate(areas):
  h=width*5/7
  xx,zz=np.meshgrid(x+np.linspace(-width/2,width/2,602),z-np.linspace(-h/2,h/2,430))
  q=np.stack([xx.ravel(),zz.ravel()],axis=1)
  layers=sector(x,z,width*.62)
  a=sumar(layers,aux,ids)
  water=lamina(layers['vista'][0],q);good=water>-65
  assert good.any()
  ref=float(np.median(water[good]))
  for k,(g,v) in enumerate([(G0,layers),(T,a)]):
   soil=np.maximum(suelo(g,*q.T),lamina(v['gravaV'][0],q))
   alt=np.maximum(soil,water)-ref;dep=np.maximum(0,water-soil)
   assert abs(alt).max()<32.5 and dep.max()<32.5
   name=str(j)+str(k)
   data[name]=dict(title=n,center=[x,z],width=width,step=width/601,level=ref)
   np.savez(p/(name+'.npz'),alt=alt.reshape(xx.shape),p=dep.reshape(xx.shape))
 save(p/'perfiles.json',data)
 print('planos',len(data))
if __name__=='__main__':preparar(D/sys.argv[1],sys.argv[2:])
