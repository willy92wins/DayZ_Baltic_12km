from saba_umbral import *
from pasos_madera import caras_originales
from pasos_sur import geo as arco
from dataclasses import dataclass
tfin=np.load(C/'hv.npy')
pasos=read(D/'paso2/obra.json')['objetos']
param=read(D/'pasosSur.json')
def pasarela(k):
 n,r=next((n,r)for n,r in pasos.items()if r['paso']==k)
 return n,r
class Orilla:
 def __init__(self,k,dist=100):
  self.k=k
  n,r=pasarela(k);pos=param[k]
  self.n=n;self.r=r;self.org=np.array(r['origen']);self.p=np.mean(pos['eje'],0)
  self.pies=np.asarray(r['pies']).reshape(-1,3)
  self.obra=read(D/'via2/obra.json')['objetos'][n]
  tr=arco(pos)
  q=tr(np.linspace(0,pos['largo'],101)[:,None],np.linspace(-1.07,1.07,7)).reshape(-1,3)
  self.tablero=sh.convex_hull(sh.MultiPoint(q[:,::2]))
  self.ts={};self.pl={};self.ix={}
  for key in ('vista','gravaV','agua','grava'):
   with np.load(C/('rio_'+key+'.npz'))as f:t=f['t'];idx=f['i']
   lo=np.max(np.abs(t.mean(1)[:,::2]-self.p),1)<dist
   self.ts[key]=t[lo].astype(float);self.pl[key]=Plano(self.ts[key]);self.ix[key]=idx[lo]
 def muestra(self,q,extra=None,juego=False):
  g=self.pl['grava'if juego else 'gravaV'].top(q)
  y=np.maximum(suelo(q,tfin),g)
  if extra is not None:y=np.maximum(y,extra.top(q))
  w=self.pl['agua'if juego else 'vista'].top(q)
  return y,w
 def fijos(self):
  with np.load(D/'D1/vegetacion.npz')as v:
   p=raices.copy()
   p[v['planta']]+=v['nuevo'].astype(float)-v['antes']
  ix=np.flatnonzero(np.max(abs(p[:,::2]-self.p),1)<85)
  self.plantas=p[ix].astype(float)
  self.mi=mi[ix];self.rad=np.array([cat[str(j)]['radio']for j in self.mi])
  self.indice=ix
def croquis(o,x,z,b,a,step,tit,ex=None,carpeta=D):
 v,u=np.meshgrid(np.arange(x-b*.5,x+b*.5,step),np.arange(z+a*.5,z-a*.5,-step))
 q=np.stack([v,u],-1).reshape(-1,2)
 y,w=o.muestra(q,ex)
 y0,y1=np.gradient(y.reshape(v.shape),step)
 vis=np.clip(.92+.43*y0+.29*y1,.57,1.14)[:,:,None]
 im=np.broadcast_to(np.array([142.,156.,105.]),v.shape+(3,)).copy()
 im[(w>0).reshape(v.shape)]=[173.,144.,101.]
 im[(w>y).reshape(v.shape)]=[74.,154.,179.]
 im[((w-y)>.18).reshape(v.shape)]=[37.,101.,142.]
 im*=vis
 def pix(p):return tuple((p-q[0])*[1/step,-1/step])
 pic=Image.fromarray(np.uint8(im));dr=ImageDraw.Draw(pic,'RGBA')
 for par in np.asarray(o.r['pies']):
  dr.polygon([pix(p[::2])for p in par[[0,1,3,2]]],(237,182,32,255))
 dr.line([pix(np.array(p))for p in o.tablero.exterior.coords],(241,243,210,210),3)
 for i in np.arange(math.floor((x-b*.5)/6)*6,x+b*.5,6):
  for j in np.arange(math.floor((z-a*.5)/6)*6,z+a*.5,6):
   d,e=pix([i,j]);dr.ellipse((d-1,e-1,d+1,e+1),(255,255,255,144))
 for p,rad in zip(o.plantas,o.rad):
  i,j=pix(p[::2]);an=max(.14,rad)/step
  if i<0 or j<0 or i>v.shape[1] or j>v.shape[0]:continue
  dr.ellipse((i-an,j-an,i+an,j+an),(44,88,36,160),(37,50,37,190),1)
 bf=io.BytesIO();pic.save(bf,format='PNG');put(carpeta/(tit+'.png'),bf.getvalue())
if __name__=='__main__':
 for k,x,z,b,a in [('S14b',5918,1491,58,66),('S13d',3761,2228,50,44)]:
  o=Orilla(k);print(k,o.org,o.p,flush=True)
  o.fijos()
  croquis(o,x,z,b,a,.08,k+'-borde')
