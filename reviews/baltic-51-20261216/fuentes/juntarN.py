from finoN import enlace
from calidadN import *
def construir():
 fijar()
 old=D/'N0';root=salida
 for n in ('baltic_trial.wrp','mundo.json','mezcla.json','orlas.json','pesos/riberas51_mask.png'):
  enlace(old/n,root/n)
 assert read(root/'mundo.json')['despues']==sha(root/'baltic_trial.wrp')
 assert sha(root/'project'/capaN)==read(root/'orlas.json')['ligera']
 # Sólo las piezas válidas de la primera compilación. El registro completo queda como histórico.
 changed={19400239,*ext}
 for i in idsN:
  if i in changed:continue
  name=Path(model(i)).name
  for s in ('reglas/'+str(i)+'.json','geo/'+str(i)+'.npz','verificadosODOL/'+str(i)+'.json','project/tramos/'+name,'native/output/'+name):
   enlace(old/s,root/s)
 assert len(idsN)==len(list((root/'project/tramos').glob('*.p3d')))==81
 examinados(idsN)
 rail=reimport(19400239,root)[0];r0=odol(19400239)
 def allgeo(o):return triangles(19400239,o.lods[-3],lambda t:True)
 ag,bg=allgeo(r0),allgeo(rail)
 d=incluido(ag,bg)
 assert d<.00004
 assert len(bg)==len(ag)+8*len(terrenoN(19400239))
 upper=[t[t[:,:,1].max(1)>4.5]for t in (ag,bg)]
 assert 0<=simil(*upper)<.00004 and len(upper[0])
 records=read(root/'fuentes.json');records.update(read(root/'taludes.json'))
 prev=read(D/'M/comparado.json')
 plan={}
 for i in idsN:
  name=Path(model(i)).name
  q=read(root/'verificadosODOL'/f'{i}.json')
  assert q['antes']==code(data(model(i)))
  assert q['despues']==sha(root/'native/output'/name)
  assert q['mlod']==sha(root/'project/tramos'/name)==records[str(i)]['mlod']
  if str(i)in prev:q['prefinal']=prev[str(i)]['despues']
  plan[str(i)]=q
 merged={**prev,**plan}
 for j,q in prev.items():
  if j in plan:continue
  name=Path(q['modelo']).name
  p0=D/'M/native/output'/name
  assert q['despues']==sha(p0)
  enlace(p0,root/'native/output'/name)
 assert len(merged)==170
 save(root/'comparado.json',merged)
 print('Modelos',len(merged),'sin tocar desde M',len(prev)-len([j for j in plan if j in prev and plan[j]['despues']!=prev[j]['despues']]))
 oldmap=read(D/'M/Baltic-Riberas51.json')
 wrp=read(root/'mundo.json')
 assert wrp['base_M']==oldmap['mundo']and wrp['sin_mas_cambios']
 collision=read(D/'M/colision-L.json')
 visited=set(m for row in collision['rows']for m in row['models'])
 assert len(collision['rows'])==17
 assert not visited.intersection([q['id']for q in wrp['traslados']])
 assert not visited.intersection([int(i)for i in plan])
 unaltered={}
 for i in sorted(visited):
  name=Path(model(i)).name
  if str(i)in prev:
   assert prev[str(i)]==merged[str(i)]
   digest=sha(root/'native/output'/name)
   assert digest==prev[str(i)]['despues']==sha(D/'M/native/output'/name)==oldmap['modelos_leidos'][str(i)]['despues']
  else:
   digest=code(data(model(i)))
   assert str(i)not in merged
  unaltered[str(i)]=digest
 allnear=[(r['key'],r['s'],r['models'])for r in collision['rows']]
 print('Piezas de cruces idénticas',len(visited),'nuevo calce de Suyda',len(ag),len(bg),d)
 for n in ('rodadura-L.json','colision-L.json'):enlace(D/'M'/n,root/n)
 save(root/'compatibilidad.json',dict(anterior=oldmap['mapa'],mundo_M=oldmap['mundo'],mundo_N=wrp['despues'],alturas_identicas=True,cruces=len(allnear),piezas_identicas=unaltered,zonas=allnear,caras_originales_suyda=len(ag),caras_altas_suyda=len(upper[0]),error_original_suyda_m=d,archivo_colision_reutilizado=sha(root/'colision-L.json'),archivo_rodadura_reutilizado=sha(root/'rodadura-L.json')))
if __name__=='__main__':construir()
