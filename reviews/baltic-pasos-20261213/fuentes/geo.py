from rutas import *
from capas import Visual
import scipy.sparse as sparse
from scipy.optimize import minimize
grid=baseg
win={'Z1':(1410,1137,68),'LE':(5664,5394,63),'VR':(5106,5826,63),'SU':(8430,7566,64),'SA':(6012,4482,146),'P':(2041,5273,74)}
zones={'Z1':[(1428,1164),(1392,1110)],'LE':[(5640,5412),(5682,5370)],'VR':[(5128,5835),(5082,5814)],'SA':[(6114,4422),(5928,4524)],'SU':[(8412,7578),(8454,7554)],'P':[(2034,5292),(2046,5262)]}
trees=np.load(P/'origen/plantas.npy')
wood=trees['matrix'][:,9:].astype(float)
dbs=[Visual('contacto'),Visual('vista')]
def data(k):
 x,z,r=win[k]
 return tuple(db.local('laminas',x,z,r)for db in dbs)+(dbs[0].local('lechos',x,z,r),)
def boundary(t):
 return join(sh.polygons(flat(t)[:,:,::2]))
def exam(k):
 c,v,b=data(k)
 print(k,'bocas')
 for a in zones[k]:
  x,z=a
  for db in dbs[:1]:
   tri,ids=db.local('laminas',x,z,6,True)
   for i in np.unique(ids):
    t=tri[ids==i]
    print(' ',i,names[fijos[fijos['ids']==i][0]['model']].split('/')[-1][:21],t[:,:,1].min().round(3),t[:,:,1].max().round(3),np.round(boundary(t).bounds,1))
  sl=sh.box(x-8,z-8,x+8,z+8)
  for t in (c,b):
   if len(t):print(' ',boundary(t).intersection(sl).simplify(.22).wkt[:176])
 if k=='P':
  for z in range(5328,5219,-6):
   q=np.array([[x,z]for x in range(2022,2065,6)])
   print(z,' '.join('%03d'%round(h*100)+('*' if u>0 else '.')+('L' if l else ' ')for h,u,l in zip(suelo(grid,*q.T),heights(c,q),freeze[where(*q.T)])))
if __name__=='__main__':
 for k in ['LE','VR','SA','Z1','SU','P']:exam(k)
