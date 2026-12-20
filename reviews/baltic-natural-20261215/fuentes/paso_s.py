from control_s import *
from scipy.ndimage import distance_transform_edt
def corredor(box):
 # Verificar en planta desde el remanso de arriba hasta la salida e incluir las rocas
 # sólidas tanto sobre el agua dibujada como sobre el agua de contacto.
 cat={int(i):r for i,r in read(box/'grupo.json').items()};a=[objnew(OR,cat[OR])]+[obR(i)for i in range(16820623,16820633)]
 x,y=np.meshgrid(np.arange(7499.4,7514,.05),np.arange(6638.,6653.9,.05))
 q=np.c_[x.ravel(),y.ravel()]
 h=np.maximum.reduce([suelo1(q),lamina(multi(a,'grava'),q),lamina(multi(a,'gravaV'),q)])
 inicio=((x-7502.)**2+(y-6639.91)**2<1.6**2)
 fin=((x-7510.8)**2+(y-6650.16)**2<1.59**2)
 cuenta={}
 for k in ['vista','agua']:
  d=lamina(multi(a,k),q)-h;ok=d.reshape(x.shape)>.035
  r=distance_transform_edt(ok)*.05
  def existe(p):
   t=label(r>p)[0];return sorted(map(int,(set(t[inicio])&set(t[fin]))-{0}))
  assert existe(0.)and not existe(8.)
  antes=[(round(float(j),2),existe(j))for j in np.arange(0.,2.55,.05)]
  radio=max(j for j,paths in antes if paths)
  cuenta[k]=dict(radio_libre_m=radio,paso=bool(existe(0.)))
 print('Paso Orédezh',cuenta)
 assert min(v['radio_libre_m']for v in cuenta.values())>=.3
 save(box/'descenso.json',cuenta)
if __name__=='__main__':corredor(D/sys.argv[1])
