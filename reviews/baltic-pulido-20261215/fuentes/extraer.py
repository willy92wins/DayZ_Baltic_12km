from geometria import *
from scipy.spatial import cKDTree
def pull():
 allobj=np.load(orig/'todas.npy')
 sites=np.array([[7506,6646],[7758,6678],[7846,6696],[9152,6400],[10053,8550],[4611,8529],[3095,4095],[11354,6675],[11442,6800],[1428,1158],[1495,1335],[8432,7565],[5987,4484],[5654,5391],[5111,5822],[2040,5338],[8151,11291],[3473,3039],[12205,8165],[11072,1308],[3358,3209],[4762,5628]])
 close=cKDTree(sites).query(fijos['matrix'][:,[9,11]],p=np.inf)[0]<210
 print('local',close.sum(),flush=True)
 for item in fijos[close]:
  i=int(item['ids'])
  if i not in pool:pool[i]=item
 if not (P/'scenes.npz').exists():extract()
 if not (P/'limites.npz').exists():masks()
 print('grid',grid.shape)
if __name__=='__main__':pull()

