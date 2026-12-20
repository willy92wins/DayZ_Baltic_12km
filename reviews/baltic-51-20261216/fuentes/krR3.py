from krR2 import *
from giroQ4 import curva
from cauceR import station
a0=10
def portsK():
 a,b=orillas(ki[0])
 front=np.asarray([b[a0],a[a0]])
 end=frontera(ki[1])[1][::-1]
 return front,end
def shapeK():
 a,b=portsK()
 way=np.array([[5869.9,1241.93],[5872.23,1241.71],[5874.36,1241.21],[5876.15,1239.93],[5877.54,1238.12],[5879.84,1235.83],[5881.62,1234.08],[5883.64,1232.33]])
 c,L=curva(a[:,::2],b[:,::2],way)
 def y(s):
  return a[0,1]+(2.46108-a[0,1])*fade(s/(L-6.1))+(b[0,1]-2.46108)*fade((s-L+6.78)/6.78)
 return c,L,a[:,::2],b[:,::2],y
def metric():
 c,L,A,B,y=shapeK()
 s=np.linspace(0,L,24)
 r=radius(c,s)
 an=un(c(s,1))
 q=c(s)[:,None,:]+cv(an)[:,None,:]*np.linspace(-2.87,2.87,231)[None,:,None]
 G=np.vstack([complemento(i)[0]for i in [*ki,16826260,16826257]])
 W=np.vstack([complemento(i)[1]for i in [*ki,16826260,16826257]])
 w=calc(W,q)
 h=np.maximum(calc(G,q),alturas(q[:,:,0],q[:,:,1]))
 z=y(s)[:,None]-h
 print('puertos',np.round(A,3),np.round(B,3))
 print(np.round(np.c_[s,c(s)-piv,r,z[:,115],(z>.012).sum(1)*.025,((w-h)>.012).sum(1)*.025],2))
 print('stone',pose(16832396)[3])
if __name__=='__main__':cambiar(bajo);metric()
