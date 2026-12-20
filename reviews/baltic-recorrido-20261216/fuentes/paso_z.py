from vruda_z import *
from brotes import brotes
def canto(i,t,water,h,p):
 rng=np.random.default_rng(i)
 # La grava descansa en prismas con el mismo contorno que se pisa. Interrumpirla con matojos solo en seco.
 q=np.einsum('ij,ijk->ik',rng.dirichlet(np.ones(3),len(t)),t)
 x,y,z=q.T;lecho=suelo1(q[:,::2]);altura=lamina(water,q[:,::2])
 f=np.sin(x*.71+z*.51)-.57*np.sin(z*.91-x*.46)+np.sin(z*.63+.52*x)
 sel=(y>lecho-.005)&(altura<y-.032)&(f>-.29)
 arr=q[sel].copy();rng.shuffle(arr)
 return brotes(h,p,arr[:355],i)
def fabricar(out):
 G[:]=np.load(D/'relieveY.npy')
 topes={}
 nuevos={16821309:(8234,6700,40,'Orédezh, salida bajo el puente'),ORE:(8234,6700,40,'Orédezh, entre estribos'),LAG:sitios[LAG],V1:(5337,6047,24,'Vruda, confluencia'),V2:(5222,5896,24,'Vruda, salida de la poza')}
 br=crear(ORE,G);west=br[:,:,0].mean(1)<8234.
 topes={ORE:dict(gravaV=br[west]),16821309:dict(gravaV=br[~west]),LAG:dict(gravaV=crear(LAG,G))}
 cat={j:objnew(j,r)for j,r in catalog('bancosY').items()}
 topes[V1]=dict(gravaV=vruda(V1,G,cat))
 for j in (ORE,16821309,LAG,V1):topes[j]['grava']=topes[j]['gravaV']
 cat.update(topes)
 draw('comprobarZ',cat,G,[(8040,7986,12,[LAG],'LAGE'),rowsVR[0]])
 for x,z,r,ids,key in [(8040,7987,24,[LAG],'LAGE'),rowsVR[0],(8234,6700,43,[ORE,16821309],'ORET')]:
  result=medir(x,z,r,ids,cat,G)
  assert all(q['seco']==q['divisiones']==0 and q['antes']==q['despues']==1 for q in result.values()),result
  print(key,'ok')
 if not (out/'project').exists():preparo(out)
 info={};reg=capa('fijos')
 spec=names+mdw['terreno']['catalogo']
 base=D/'vanoY'
 for i,(x,z,r,n) in nuevos.items():
  if i not in topes:
   import shutil
   entry=read(base/'fuentes.json')[str(i)]
   src=base/'project/tramos'/Path(entry['name']).name
   assert sha(src)==entry['sha']
   dest=out/'project/tramos'/src.name
   if not dest.exists():os.link(src,dest)
   assert sha(dest)==entry['sha']
   info[i]=entry
   continue
  top=topes[i]['gravaV']
  if not len(top):continue
  assert np.allclose(pose(i)[:3],np.eye(3)) and i not in registro,i
  assert np.sum(reg['model']==spec.index(model(i)))==1
  p=pose(i)[3];a=original(i);w=a['vista'];water=a['agua']
  assert len(w)>0 and len(water)>0 and not len(a['grava']) and not len(a['gravaV'])
  assert not odol(i).lods[1].faces and len(odol(i).lods)==4
  m=blank(True);h,geo,me,rd=m.lods
  h.properties.update(odol(i).lods[0].named_properties)
  tria(h,top,p,bed,scale=3.41);tria(h,w,p,pooltex,poolmat,16.)
  tria(rd,top,p,st31.BED_ROAD);tria(rd,water,p,st31.WATER_ROAD)
  soil=suelo1(top[:,:,::2].reshape(-1,2)).reshape(-1,3)
  dep=np.maximum(.42,np.max(top[:,:,1]-soil,axis=1)+.14)
  for j,face in enumerate(top):st31.add_prism(geo,face-p,j+1,depth=dep[j])
  brush=canto(i,top,zonaT('vista',x,z,r+9),h,p)
  vertices(h,[points(geo).min(0),points(geo).max(0)])
  setbounds(h,np.zeros(3));couple(m)
  print(i,len(top),brush,round(float(dep.max()),2),flush=True)
  info[i]=save_model(out,i,m,path=model(i),world_space=True,cauce=n,matas=brush,caras_grava=len(top))
 finish(out,info)
if __name__=='__main__':fabricar(D/sys.argv[1])
