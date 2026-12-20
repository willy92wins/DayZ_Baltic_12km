from medidas import *
from vistas import blueprints
# Section axes in XZ, positive towards east or north.
sects={'LE':(5687.9,5380,1,0,4.35),'SC':(6039.45,4506.,0,1,4.6),'SO':(5936,4531.1,0,1,6.15),'LI':(5652,5394.6,0,1,6.1),'SE':(6132.4,4419,1,0,6.4),'LO':(5639.6,5409,1,0,5.8),'SM':(6010.5,4500.1,.52,1,5.8),'SF':(6059,4499,0,1,7.8),'Z1':(1424.,1158.6,1,0,4.15),'SU':(8411.9,7577.25,.33,1.,3.85),'PU':(8431.4,7559,1,0,5.15)}
def sections():
 g=np.load(P/'alturas_finales.npy');db=dbcompiled(P/'cauces')[0][1]
 out={}
 for name,(x,z,dx,dz,r) in sects.items():
  lin=np.linspace(-r,r,481)
  q=np.c_[x+lin*dx/np.hypot(dx,dz),z+lin*dz/np.hypot(dx,dz)]
  rec={'eje':[q[0],q[-1]],'radio':r,'sector':blueprints[name][0]}
  for h,d,t in [(grid,dbs[1],'antes'),(g,db,'ahora')]:
   base=suelo(h,*q.T);rock=heights(d.local('lechos',x,z,r+3),q);y=heights(d.local('laminas',x,z,r+3),q)
   bed=np.maximum(base,rock)
   mask=y>bed+.001
   rec[t]=dict(suelo=bed.round(4),agua=np.where(y>0,y,-1).round(4),grava=1*(rock>base))
   if t=='ahora':
    runs=np.split(np.flatnonzero(mask),np.flatnonzero(np.diff(np.flatnonzero(mask))>1)+1)
    print(name,[(round(lin[a[0]],2).item(),round(lin[a[-1]],2).item(),round(float((y-bed)[a].max()),2))for a in runs if len(a)])
  out[name]=rec
 save(P/'perfiles.json',out)
if __name__=='__main__':sections()
