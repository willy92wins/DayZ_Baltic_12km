from puntos_foto import *
from cantos_secos import *
def panel_oredezh():
 f=next(q['frames'][0]for q in read(O/'Baltic-Recorrido-Fotos/indice.json')['items'] if q['id']=='ORET')
 i=19400221;l=odol(i).lods[0]
 t=triangles(i,l,lambda q:'concrete' in q)
 ids=np.arange(len(t));out={}
 # Bajo la viga y a su derecha en la vista del Orédezh
 for lens in [843,866,895,951]:
  vis=[]
  for x,y in [(1485,609),(1473,667),(1462,703),(1450,745),(1440,783),(1430,855)]:
   rays=[cast(f,x+dx,y,lens,t,ids)for dx in range(-50,51,2)]
   assert all(r[0]!=None for r in rays)
   faces=sorted(set(r[0]for r in rays))
   near=np.array([r[1:]for r in rays]);d=float(np.linalg.norm(np.diff(near,axis=0),axis=1).max())
   vis.append(dict(x=x,y=y,caras=faces,paso_m=round(d,4),en_centro=rays[25]))
  out[str(lens)]=vis
 print('paneles',len(t))
 used=sorted(set(k for rows in out.values()for r in rows for k in r['caras']))
 for j in used:
  a=t[j];n=np.cross(a[1]-a[0],a[2]-a[0]);n/=np.linalg.norm(n)
  print(j,(a-[8220,0,6684]).round(3).tolist(),n.round(2))
 print(out['843'])
 return dict(estructura=i,textura='concrete_panel_co.paa',tomas=out,vertices={str(j):t[j].tolist()for j in used})
def chorro_vruda():
 cx,cz=5348.88,6047.5
 n=321;st=.004
 v=st*(np.arange(n)-(n-1)/2)
 ar=[19399459,19395291,16829719,19395290]
 run=lambda t:raster(t,cx,cz,st,n)
 terrain=alturas(*np.meshgrid(cx+v,cz-v))
 out={}
 for s in [0,-1]:
  w=[];g=[terrain]
  for i in ar:
   l=odol(i).lods[s]
   w.append(run(triangles(i,l,agua if s==0 else lambda st:'water_ext'in st)))
   g.append(run(triangles(i,l,lambda st:'gravel'in st)))
  levels=np.stack(w);water=levels.max(0);wet=water-np.max(g,axis=0)
  dry=wet<=0.
  ix=np.where(dry)
  # La lámina dibujada es inclinada. La lámina de apoyo es horizontal.
  # Conservar también los puntos en los que esta última alcanza la orilla.
  assert water.min()>3.49 and np.max(np.sum(levels>-80,axis=0))==1
  if s==0:assert wet.min()>.12
  else:assert dry.sum()==7 and wet.min()>-.002 and ix[1].min()>=n-5 and ix[0].max()<=1
  out[str(s)]=dict(profundidad_min_m=float(wet.min()),profundidad_mediana_m=float(np.median(wet)),seco=int((wet<=0).sum()),laminas_multiples=int((np.sum(levels>-80,axis=0)>1).sum()),cota=[float(water.min()),float(water.max())])
 print('vruda',out)
 return dict(zona=[cx,cz],paso=st,n=n,modelos=ar,capas=out)
if __name__=='__main__':
 save(D/'estribo_oredezh.json',panel_oredezh())
 save(D/'vruda_caida.json',chorro_vruda())
