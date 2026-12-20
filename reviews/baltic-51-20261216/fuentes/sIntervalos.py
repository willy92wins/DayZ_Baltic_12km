# Funciones de referencia de baltic-cruces-20261214/fuentes/geometria.py:14-18,48-50 y de hilo.py:35-71
import numpy as np
from itertools import pairwise
def terrain(g,x,z,r):
 i,j=np.mgrid[max(0,int(np.floor((12282-z-r)/6))):min(2047,int(np.ceil((12282-z+r)/6))),max(0,int(np.floor((x-r)/6))):min(2047,int(np.ceil((x+r)/6)))]
 i=i.ravel()[:,None]+[0,0,1,1];j=j.ravel()[:,None]+[0,1,0,1]
 q=np.stack([6*j,g[i,j],12282-6*i],axis=2)
 return q[:,[0,1,3,0,2,3],:].reshape(-1,3,3)
def flat(t):
 x=t[:,:,0];z=t[:,:,2]
 return t[np.abs((x[:,0]-x[:,2])*(z[:,1]-z[:,2])-(x[:,1]-x[:,2])*(z[:,0]-z[:,2]))>1e-9]
class Surface:
 def __init__(self,t):
  a=flat(t);self.a=a
  self.b=np.linalg.inv(np.concatenate([a[:,:,::2]-a[:,0:1,::2],np.ones((len(a),3,1))],axis=2))
 def runs(self,x,y):
  def bary(q):
   p=np.c_[q-self.a[:,0,::2],np.ones(len(self.a))]
   return np.einsum('ij,ijk->ik',p,self.b)
  u=bary(x);v=bary(y)-u
  # Each barycentric coordinate must stay nonnegative along the interval.
  cut=np.divide(-u,v,out=np.zeros_like(u),where=abs(v)>1.e-14)
  l=np.maximum(0,np.maximum.reduce(np.where(v>1.e-14,cut,-1.),axis=1))
  r=np.minimum(1,np.minimum.reduce(np.where(v< -1.e-14,cut,2.),axis=1))
  valid=(l<r)&(~((abs(v)<=1e-14)&(u<0)).any(1))
  q0=np.sum(u[valid]*self.a[valid,:,1],1)
  slope=np.sum(v[valid]*self.a[valid,:,1],1)
  return np.stack((l[valid],r[valid],q0,slope),axis=1)
def check(path,w,bed,roof):
 holes=[];depth=100.;height=100.;pieces=0
 for x,y in pairwise(path):
  a,b,c=[s.runs(x,y)for s in (w,bed,roof)]
  allcuts=np.unique(np.r_[0.,a[:,:2].ravel(),b[:,:2].ravel(),c[:,:2].ravel(),1.])
  for l,r in pairwise(allcuts):
   half=(l+r)/2
   def subset(u):return u[(u[:,0]<=half)&(u[:,1]>=half),2:]
   above,floor,over=map(subset,(a,b,c))
   if not len(above)or not len(floor):
    holes.append([float((r-l)*np.linalg.norm(y-x)),*(x+half*(y-x)).tolist()]);continue
   pieces+=1
   # Compare both endpoints of each affine interval against every active substrate and ceiling triangle.
   ends=np.array([[1.,1.],[l,r]])
   high=above@ends;low=(floor@ends).max(0)
   depth=min(depth,float((high-low).min(1).max()))
   if len(over):height=min(height,float(((over@ends).min(0)-high.max(0)).min()))
 return dict(intervalos=pieces,hueco_max_m=max([v[0]for v in holes],default=0),hueco_total_m=sum(v[0]for v in holes),altura_libre_minima_m=height,profundidad_minima_m=depth)
