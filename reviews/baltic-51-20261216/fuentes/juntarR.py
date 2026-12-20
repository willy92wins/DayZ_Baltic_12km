from editaR2 import *
def construir():
 trama()
 plan=read(salida/'comparado.json')
 rows=read(salida/'fuentes.json')
 for i in editP:
  row=read(last/f'verificadosODOL/{i}.json')
  assert i==row['id']and not alerts(row)
  assert row['antes']==code(data(model(i)))
  assert row['despues']==sha(last/'native/output'/Path(model(i)).name)
  orig=read(last/f'reglas/{i}.json')
  assert row['mlod']==sha(last/'project/tramos'/Path(model(i)).name)==orig['mlod']
  rows[str(i)]=orig
  plan[str(i)]=row
 save(last/'fuentes.json',rows)
 for u,r in plan.items():
  i=int(u)
  if i in editP:continue
  name=Path(model(i)).name
  for n in ['native/output/'+name]+(['project/tramos/'+name]if i in idsN else [])+(['geo/'+str(i)+'.npz']if i in idsN and i in familias else []):
   enlace(salida/n,last/n)
 save(last/'comparado.json',plan)
 verificar()

if __name__=='__main__':construir()
