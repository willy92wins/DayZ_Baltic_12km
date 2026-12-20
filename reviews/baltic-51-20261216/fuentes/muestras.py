from contrastar51 import *
@lru_cache(140)
def compiled(i):
 if i not in familias:return nueva(i)
 with np.load(D/'K2/geo'/(str(i)+'.npz'))as f:return [f[k]for k in f.files]
def sense(t):
 if not len(t):return 0,0
 a=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1]
 return int((a<0).sum()),int((a>0).sum())
if __name__=='__main__':
 for i in [16828856,16820890,16830688,19400239,16821867,16824012,16817669]:
  print(i,len(overlay(i)),meseta(familias[i]))
  for a,b,c,d in zip(prim(i),nueva(i),oriented(i),compiled(i)):
   if len(d):print(sense(a),sense(b),sense(c),sense(d),round(simil(d,c[:,::-1]),7))
