from sSur import *
from sBTaller import matsR,mes,uv,detalle_base,graba_plan
from sBLector import desde
from sMundo import nombre
from sBrazos import cambios
from sViejo import separa
from finoN import enlace
from fuenteS import Pub
from scipy.spatial import cKDTree
out=D/'Sc'
franjas=[('TI','TI',3),('TCD','T102',4),('TOD','TOS1',5),('SA','SABA',5),('VCA','VRUDA',5),('ZB','ZB',5),('MGC','MGC',2)]
# Los originales de los estanques se comprueban en coordenadas mundiales.
reusa={16820981:'ORE3',16821868:'ORE4',16823746:'MGC',16819580:'VRUDA'}
oldtiles={16827273:'SABA',16817686:'ZB',16823665:'MGAS'}
oldtiles.update({i:'TI'for i in range(16831518,16831527)})
oldtiles.update({i:'T102'for i in range(16831527,16831531)})
oldtiles.update({i:'TOS1'for i in range(16831538,16831542)})
donor={**reusa,**oldtiles}
def patches():
 gs=parts0()
 ans={k:[np.load(S/f'franja{j}/{n}.npy')]for n,k,j in franjas}
 for key,tag in [('ORE3','ORE3'),('ORE4','ORE4'),('MGAS','MGAS'),('VC','VRUDA')]:
  if tag not in ans:ans[tag]=[]
  ans[tag].extend(v for n,v in gs.items()if n.startswith(key+'_'))
 ans['TOS1'].append(gs['TO_2'])
 return {k:np.vstack(t).astype('<f4').astype(float)for k,t in ans.items()}
def partir(k,t):
 ls=[i for i,u in donor.items()if u==k]
 if len(ls)==1:return {ls[0]:t}
 # Dividir en los P3D de su propio cauce de forma que ningún modelo acumule
 # los polígonos de toda una orilla. Asignación por distancia en planta.
 pos=np.array([pose(i)[-1,::2]for i in ls])
 X=t[:,:,::2].mean(1)
 d2=((X[:,None,:]-pos[None,:,:])**2).sum(2)
 old=np.array([len(prev(i)[2])for i in ls])
 cost=d2.copy()
 for _ in range(100):
  who=cost.argmin(1)
  count=old+np.bincount(who,minlength=len(ls))
  if count.max()<1920:break
  j=count.argmax()
  extra=count[j]-1830
  gap=np.sort(cost[who==j],axis=1)
  df=np.sort(gap[:,1]-gap[:,0])
  cost[:,j]+=df[min(extra,len(df)-1)]+.00001
 assert count.max()<2300,count
 return {i:t[who==j]for j,i in enumerate(ls)if (who==j).any()}
def encargo():
 res={}
 for k,t in patches().items():
  u,v=uv(k,t[:,:,::2],True)
  d=partir(k,t)
  print(k,len(t), [(i,len(q),len(prev(i)[2])+len(q))for i,q in d.items()],flush=True)
  res.update(d)
 return res
def guardados():
 plan=encargo()
 inputs={}
 with zipfile.ZipFile(Pub/'Riberas51-R.zip')as f:
  for i,t in plan.items():
   assert np.array_equal(pose(i)[:3],np.eye(3))and np.count_nonzero(tab['model']==item(i)['model'])==1
   info=catR['modelos'].get(str(i))
   assert bool(info)==(i not in reusa)
   if info:
    assert info['modelo']==model(i)
    rec=f.getinfo('mlod/'+model(i))
    inputs[str(i)]=dict(mlod=info['fuente'],tamano=rec.file_size)
   b=out/'aportes'/f'{i}.npy';b.parent.mkdir(parents=True,exist_ok=True)
   if not b.exists():np.save(b,t)
   assert np.array_equal(np.load(b),t)
   inputs.setdefault(str(i),{}).update(sha=sha(b),n=len(t),sector=donor[i])
 print('MLOD entrada',sum(v.get('tamano',0)for v in inputs.values())//2**20,'MiB')
 save(out/'plan.json',inputs)
if __name__=='__main__':cambios();guardados()
