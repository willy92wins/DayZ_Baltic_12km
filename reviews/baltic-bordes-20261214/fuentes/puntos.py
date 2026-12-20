from arcos import *
from revisar import dbcompiled
updated,_,_=dbcompiled(P/'bordes')
def cross(k,p):
 out=[]
 for old,new in zip(dbs,updated):
  h0,h1=[crop(k,d)for d in (old,new)]
  def readings(h):
   y=heights(h[0],p)
   soil=suelo(grid,*p.T);grava=heights(h[1],p)
   return np.column_stack((y,soil,grava,y-np.maximum(soil,grava)))
  r0,r1=map(readings,[h0,h1])
  print(k,old.visible,'diferencia_cota',np.abs(r0[:,0]-r1[:,0]).max(),np.c_[p,r0].round(5).tolist())
  out.append([r0,r1])
 return dict(posicion=p,contacto=out[0],vista=out[1])
a=cross('Z1',np.array([[1427.,z] for z in [1154.,1153.5,1153.42,1153.38,1153.34,1153.32,1153.30,1153.28,1153.2,1153.1,1153.,1152.9,1152.75,1152.45,1152.,1151.5]]))
b=cross('LE',np.array([[x,5372.26] for x in [5669.99,5670.01]]))
save(P/'puntos.json',dict(Z1=a,LE=b))
