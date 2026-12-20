from pathlib import Path
import revisita_x as rv
import os
D=Path(os.environ['UNION_T'])
rv.P=D
if __name__=='__main__':
 if not (D/'visitaG').exists():rv.build('acabado','visitaG','rutaF.json')
 for label in ('F','G'):
  box=D/('visita'+label)
  p=rv.read(box/'geo-views.json')
  task=rv.read(p['mini'])
  assert task['graph']['package']==rv.sha(D/'acabado/Baltic-Recorrido.zip')
  if label=='F':first=task
  else:
   assert task['graph']==first['graph'] and task['mission']['files']['sites.csv']==first['mission']['files']['sites.csv']
   assert task['mission']['mission']!=first['mission']['mission']
   print(task['graph']['package'][:8],p['pin'][:12],p['code'][:12])
