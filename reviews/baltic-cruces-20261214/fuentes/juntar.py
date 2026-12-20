from fuentes import *
from shutil import copyfile
d=P/'finales'
def merge():
 if not d.exists():d.mkdir()
 rows=[]
 for folder,i in [('tramos03',19400239),('tramos02',16817686)]:
  part=P/folder
  item,=[r for r in read(part/'models.json') if r['oid']==i]
  name=Path(item['name']).name
  for sub,key in [('native/output','compiled'),('project/tramos','source')]:
   (d/sub).mkdir(exist_ok=True,parents=True)
   source=part/sub/name
   assert sha(source)==item[key]
   if not(d/sub/name).exists():copyfile(source,d/sub/name)
   assert sha(d/sub/name)==item[key]
  copyfile(part/(str(i)+'.npy'),d/(str(i)+'.npy'))
  item['origen_final']=folder
  rows.append(item)
 save(d/'models.json',rows)
 save(P/'seleccion.json',['finales'])
if __name__=='__main__':merge()