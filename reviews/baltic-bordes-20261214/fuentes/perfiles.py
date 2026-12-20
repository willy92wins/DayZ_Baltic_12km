from arcos import *
from vistas import blueprints
# Section axes in XZ, positive towards east or north.
sects={'LE':(5667.94,5372.07,1,-1,2.24),'Z1':(1426.27,1158.13,1,0,2.06),'LM':(5670.16,5372.46,0,1,5.6),'ZG':(1427.,1155.62,0,1,5.75)}
def sections():
 g=grid;db=dbcompiled(P/'bordes')[0][1]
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
