from tMezcla import *
from tLeer import nuevaT
import tPicos
tPicos.comp=nuevaT
def ubicar(k,coords):
 d=shot(k,55.,940)
 eye,project,up=ray(k)
 key={'ZPUNTA':'ZP','ZALTO':'ZP'}.get(k,k)
 src=terreno(key)
 x0,z0,*_=sitios[key]
 guard=defend(x0,z0,23.)
 print(k)
 for q in coords:
  delta=up(np.array(q).reshape(1,2))[0];delta/=np.linalg.norm(delta)
  a=np.linspace(0.,39.,2800)
  pos=eye+delta*a[:,None]
  arr=lambda mat:eval2(d,mat,pos[:,0],pos[:,2])
  X=arr(d['h']);W=arr(d['w']);F=arr(d['t'])
  it=np.nonzero(pos[:,1]<np.maximum(X,W))[0]
  if not len(it):continue
  j=it[0];x,y,z=pos[j]
  m=int(arr(d['owner'][0])[j]);loc=sh.Point(x,z)
  name,h,wet=landT(np.array([x]),np.array([z]))
  prox=lambda grid:eval2(src,grid,np.array([x]),np.array([z]))[0]
  print(q, np.round([x,z,y,F[j],X[j],W[j]],2),'T' if X[j]-F[j]<.008 else m,round(guard.distance(loc),2),wet[:,0].round(2),'agua',round(prox(src['humedo']),2))
cuadros={'ZS':[(1046,331),(1159,359),(1157,392),(1235,379),(1175,415),(1245,419),(1270,400),(1313,406),(1325,407),(1277,385),(1312,429),(1161,447),(1100,441)],'ZT':[(221,322),(311,323),(460,280),(550,287),(593,320),(573,385)],'ZPUNTA':[(387,375),(407,427),(527,433),(537,421),(579,400),(607,405)]}
if __name__=='__main__':
 cambios()
 np.set_printoptions(suppress=True)
 for k,q in cuadros.items():ubicar(k,q)
