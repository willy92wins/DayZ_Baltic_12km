from editaR2 import *
def resto():
 trama()
 rows=read(last/'fuentes.json')
 plan=read(salida/'comparado.json')
 for i in editP:
  if i==desdobla or (last/f'verificadosODOL/{i}.json').exists():continue
  contrastar51.capa=capaN if orden[i]in claras else capa
  row=contrastar51.verify_one(last,i,rows[str(i)])
  if alerts(row):print('alarma',i,str(row)[-450:],flush=True);continue
  row['prefinal']=plan[str(i)]['despues']if str(i)in plan else row['antes']
  if i in parches or i in ki:assert row['prefinal']!=row['despues']
  print('leido',i,max(row['distancias_m']),max(row['error_uv_m']),flush=True)
  save(last/f'verificadosODOL/{i}.json',row)
if __name__=='__main__':resto()
