from cala import *
from scipy.interpolate import CubicSpline,PchipInterpolator
s13='S13d'
s14='S14b'
class Curso(Orilla):
 def __init__(self,k):
  super().__init__(k,dist=110.)
  self.fijos()
  j=k==s13
  self.ids=list(range(16832069,16832085)if j else range(16826306,16826311))
  self.juntas=[cross(self,i,i+1,'vista')for i in [self.ids[0]-1,*self.ids]]
  assert all(t.shape==(2,3)for t in self.juntas)
  self.grava=[cross(self,i,i+1,'gravaV')for i in [self.ids[0]-1,*self.ids]]
  self.g0=np.array(self.juntas).mean(1)
  self.fijar()
 def fijar(self,puntos=None):
  if self.k==s13:
   controles=[[3725.36,2195.86],[3730.57,2197.78],[3732.80,2201.35],[3734.84,2206.14],[3739.53,2207.89],
    [3745.73,2209.11],[3748.97,2212.27],[3751.74,2217.62],[3756.60,2220.15],[3760.49,2222.66],
    [3761.95,2226.61],[3762.07,2229.73],[3762.02,2233.06],[3763.90,2236.12],[3767.65,2237.30],[3771.56,2237.60]]
  else:
   controles=[[5927.61,1469.93],[5922.66,1476.27],[5916.81,1480.30],
    [5912.02,1485.68],[5910.25,1490.69],[5909.97,1496.35],[5910.03,1499.36],
    [5909.72,1503.18],[5907.48,1507.42],[5901.60,1513.43],[5896.28,1517.67],
    [5892.55,1523.31],[5892.04,1528.89]]
  if puntos is not None:controles=puntos
  p=np.vstack([self.g0[0,::2],controles,self.g0[-1,::2]])
  def tang(k):
   side=unit(np.diff(self.juntas[k][:,::2],axis=0)[0]);t=perp(side)
   return t*np.sign(t@(p[k]-p[k-1]if k else p[1]-p[0]))
  knots=cum(p)
  c=CubicSpline(knots,p,bc_type=((1,tang(0)),(1,tang(-1))))
  v=np.linspace(0,knots[-1],4097);ps=c(v);ss=cum(ps)
  self.L=ss[-1];self.eje=CubicSpline(ss,ps)
  self.radio=1./np.maximum(1.e-10,leng(self.eje(ss,2)))
  self.arr=ss;self.raw=ps
  for i,t in enumerate(self.juntas):
   if i and i+1!=len(self.juntas):continue
   n=perp(unit(self.eje(self.L if i else 0.,1)))
   self.juntas[i]=t[(t[:,::2]@n).argsort()]
   self.grava[i]=self.grava[i][(self.grava[i][:,::2]@n).argsort()]
  self.sta=cum(self.g0[:,::2]);self.sta*=self.L/self.sta[-1]
  assert np.max(np.diff(self.g0[:,1]))<.20
  zz=np.minimum.accumulate(self.g0[:,1])
  if self.k==s13:zz=ndi.gaussian_filter1d(zz,.94,mode='nearest');zz[[0,-1]]=self.g0[[0,-1],1]
  zz=(zz[0]+(zz[-1]-zz[0])*self.sta/self.L) if self.k==s14 else zz
  self.agua=PchipInterpolator(self.sta,zz)
  self.mitad=ss[np.argmin(leng(ps-self.p))]
  self.ancho0=leng(np.array(self.juntas)[[0,-1],1,::2]-self.g0[[0,-1],::2])
 def guiado(self,s):
  return self.eje(np.clip(s,0,self.L))
 def xyz(self,s,d):
  return self.guiado(s)+d[...,None]*perp(unit(self.eje(s,1)))
 def localizar(self,p):
  r,i=cKDTree(self.raw).query(p)
  s=self.arr[i];n=perp(unit(self.eje(s,1)));d=np.sum((p-self.eje(s))*n,axis=1)
  return s,d
 def analiza(self):
  print(self.k,'longitud',round(self.L,2),'radios mínimos',np.round(np.percentile(self.radio,[0,1,5]),2),'medio',round(self.mitad,2))
  for i in np.flatnonzero((self.radio<ndi.minimum_filter1d(self.radio,181)+1e-8)&(self.radio<6)):
   print('rad',round(self.radio[i],2),round(self.arr[i],2),self.raw[i].round(1))
  print('altura',np.round(self.g0[:,1],2),self.ancho0)
  dp=cKDTree(self.raw).query(self.plantas[:,::2])[0]-self.rad
  print('plantas',np.round(np.sort(dp)[:4],2))
  print('apoyos',np.round(cKDTree(self.raw).query(self.pies[:,::2])[0].reshape(-1,4).min(1),2))
  print('desvío anterior',np.round(cKDTree(self.raw).query(self.g0[:,::2])[0],2))
  q=celda(*self.raw.T);print('bloqueos',[(n,int(np.sum(campo[n][q])))for n in ('humedal','reserva','apoyos','navegable','tren','firme')])
  print('pendiente',np.round(np.percentile(self.agua(self.arr,1),[0,100]),3))
if __name__=='__main__':
 for k in (s13,s14):Curso(k).analiza()
