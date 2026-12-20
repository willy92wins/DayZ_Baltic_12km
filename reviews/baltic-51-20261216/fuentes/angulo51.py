from sitios import *
from via import *
from suelo51 import aplicar
def photos():
 aplicar();v=lines()['O-H']
 for s in [213.,216.,218.,219.,220.,285.,287.,288.,290.,291.]:
  a,n=align('O-H',s)
  pt=a+np.array([-8,-7,-6.5,-6,6,6.5,7,8])[:,None]*n
  y=alturas(*pt.T)
  fo=tab[np.flatnonzero((abs(tab['matrix'][:,9]-a[0])<14)&(abs(tab['matrix'][:,11]-a[1])<12))]
  f=[r for r in fo if '/rail/'not in names[r['model']] and '/via/'not in names[r['model']]]
  nbr=np.array([r['matrix'][9::2]for r in f])
  if len(nbr):dist=lens(pt[:,None,:]-nbr[None,:,:]).min(1)
  else:dist=np.full(len(y),99)
  print(s,y.round(2),np.around(dist,1))
def newangle(k,s,u,aim):
 a,n=align('O-H',s);b,t=align('O-H',aim)
 p=a+n*u
 goal=[b[0],np.interp(aim,lines()['O-H']['s'],lines()['O-H']['y'])+.11,b[1]]
 return dict(id=k,feet=anchor(*p),target=goal,alts=[anchor(*(p+n*u/abs(u)*.6)),anchor(*(p+[.04,.84])),anchor(*(p-[.04,.82]))])
if __name__=='__main__':photos()
