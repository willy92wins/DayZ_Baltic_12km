from pulido import *
import scipy.ndimage as ndi
import shutil
import entrega
cams=read(P/'ruta44.json')
focus={q['id']:np.array(q['target'])[::2] for q in cams}
target={16817946:['PLCURVA'],16821867:['ORE4'],16823924:['T101'],16818703:['LY2'],16824012:['T102','T104'],16822626:['TOS1'],16820890:['ORE2'],16821215:['CHIOR'],16819271:['SISTA'],16818731:['LY3'],16819847:['KUREYA'],16818683:['LY1'],16820633:['ORE1'],16820980:['ORE3'],16822583:['TOS2'],16819577:['VRUDA'],16822599:['TOS3']}
def sources():
 paths=[Path(os.environ[q])/'agua'for q in ('BALTIC_DEST','BALTIC_BASE','BALTIC_REPORT')]
 for i in target:
  f=Path(model(i)).name
  assert sum(fijos['model']==pool[i]['model'])==1 and np.array_equal(pose(i)[:3],np.eye(3))
  d,=[a for a in paths if (a/'odol'/f).exists() and sha(a/'odol'/f)==code(data(model(i)))]
  MLODS[i]=d/'mlod'/f
 # Revisar también el área de F05, ausente de las ventanas de la primera extracción.
 for a in fijos[np.max(abs(fijos['matrix'][:,[9,11]]-[5892,1214]),axis=1)<88]:
  i=int(a['ids']);key=model(i)
  if not ('/streams/'in key or 'p31_' in key or '/streambed/streambed_'in key):continue
  for k,t in materialize(obj(i),pose(i),key).items():
   if k in db and len(t) and not len(only(k,i)):
    db[k]=np.vstack([db[k],t]);db[k+'id']=np.r_[db[k+'id'],np.full(len(t),i)]
if __name__=='__main__' and len(sys.argv)==1:
 sources()
 print(len(MLODS),len(only('vista',16819847)))

