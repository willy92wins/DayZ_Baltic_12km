import krR5 as k
from krR5 import *
def nuevo(deltas):
 a,b=portsK()
 way=np.array([[5869.9,1241.93],[5872.23,1241.71],[5874.36,1241.21],[5876.15,1239.93],[5877.54,1238.12],[5879.84,1235.83],[5881.62,1234.08],[5883.64,1232.33]])
 way[3:7]+=np.asarray(deltas)[:,None]
 c,L=curva(a[:,::2],b[:,::2],way)
 def y(s):
  return a[0,1]+(2.46108-a[0,1])*fade(s/(L-6.1))+(b[0,1]-2.46108)*fade((s-L+6.78)/6.78)
 return c,L,a[:,::2],b[:,::2],y

def fabrica(deltas=(-.058,-.213,.175,.267)):
 k.shapeK=lambda:nuevo(deltas)
 k.trazado.cache_clear()
 pts=k.molde()
 return pts
if __name__=='__main__':
 for ds in ([0.,0.,0.,0.],[-.08,-.26,.27,.3],[-.058,-.213,.175,.267],[.09,.21,-.19,-.27],[-.028,-.106,.198,.176]):
  print(ds,flush=True)
  try:
   parts=fabrica(ds);k.evalK(parts)
  except Exception as e:print(type(e),e)
