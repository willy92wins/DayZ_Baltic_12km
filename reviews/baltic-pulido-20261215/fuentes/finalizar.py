from arenas import *
import pasos
first=P/'caja01'
selected=[16817946,16823924,16824012,16822626,16818731,16818683,16820633,16820980,16822583,16819577]
def preparar(root,mouth):
 if not mouth.exists():
  build(mouth,[zt,*sorted(set(MLODS)-{zt})])
 sources()
 if not root.exists():nuevo(root,selected)
 old=read(root/'datos.json')
 update=read(mouth/'datos.json')
 for j in update:
  if int(j)!=zt:assert update[j]['mlod']==old[j]['mlod']
 for sub in ('project/tramos','native/output'):
  name=MLODS[zt].name
  dest=root/sub/name
  assert sha(dest)in [sha(p/sub/name)for p in (first,mouth)]
  shutil.copyfile(mouth/sub/name,dest);assert sha(dest)==sha(mouth/sub/name)
 old[str(zt)]=update[str(zt)]
 save(root/'datos.json',old)
 for key,r in old.items():
  i=int(key);assert sha(root/'project/tramos'/r['modelo'])==r['mlod']
  try:entrega.check(i,(root/'native/output'/r['modelo']).read_bytes())
  except Exception:
   print('revisar',i,flush=True)
   import traceback;traceback.print_exc()
 for i in list(MLODS):
  if str(i)not in old:del MLODS[i]
 pasos.check(root)
if __name__=='__main__':preparar(P/sys.argv[1],P/sys.argv[2])
