from control_z import *
import scipy.ndimage as nd
from dibujo import plan,png
import base64
blueprints={
 'ZR':('Desembocadura',1427.8,1153.74,5.65,2.88,'Agua visible','El arroyo desemboca en el estanque con una pendiente suave. El perfil A–B atraviesa la antigua junta en X 1427. En 3D puedes girar la vista y mirar desde el estanque.'),
 'ZD':('Perfil central',1427.,1154.02,2.07,2.89,'Detalle de la pendiente','La lámina pasa de 3,237 a 2,650 m en unos 1,76 m de recorrido. Entra y sale casi horizontal. El desnivel se distribuye a lo largo de la curva.'),
 'ZI':('Humedal e isla',1428.8,1153.7,10.6,2.83,'Entorno protegido','Activa las zonas protegidas para localizar la isla y el humedal. El tramo conserva sus apoyos y la punta de grava del norte. No cambia ninguna altura de terreno.'),
 'ZC':('Agua de contacto',1427.8,1153.74,5.65,2.78,'Superficie física','Este encuadre representa la superficie de contacto del agua. Desciende 36 cm y llega al nivel del estanque. Se mantienen los lechos y el paso.')}
def masks(x,z,r,n=852):
 u,v=np.meshgrid(x+np.linspace(-r,r,n),z-np.linspace(-r,r,n));ij=where(u,v)
 img=np.zeros((n,n,4),'u1')
 support=(fixed['navegable']|fixed['isla'])[ij]
 img[support]=[113,91,36,25];img[support&~nd.binary_erosion(support,iterations=2,border_value=1)]=[144,103,23,162]
 for name,col in [('humedal',[20,100,72]),('reserva',[90,62,132]),('apoyos',[142,45,54]),('tren',[142,45,54]),('firme',[142,45,54])]:
  f=fixed[name][ij]
  img[f]=col+[79];img[f&~nd.binary_erosion(f,iterations=2)]=col+[182]
 for geom,col in [(p9,[26,76,151]),(land,[100,67,140])]:
  sh.prepare(geom)
  f=sh.intersects_xy(geom,u,v)
  img[f]=col+[102];img[f&~nd.binary_erosion(f,iterations=2,border_value=1)]=col+[226]
 return Image.fromarray(img)
def prepared(h,db,x,z,r,y):
 groups=[]
 objs=[(0,terrain(h,x,z,r+9)),(1,db.local('lechos',x,z,r+8)),(2,db.local('laminas',x,z,r+8))]
 for code,src in objs:
  if not len(src):continue
  t=src.reshape(-1,3)-np.array([x,y,z])
  groups.append(np.c_[t,np.full(len(t),code)])
 # Vertical cut surfaces of the viewer, outside the terrain saved in the WRP.
 for u0,z0,u1,z1 in [(-r,-r,r,-r),(-r,r,r,r),(-r,-r,-r,r),(r,-r,r,r)]:
  q=np.linspace((x+u0,z+z0),(x+u1,z+z1),int(20*r)+1)
  top=np.c_[q[:,0]-x,suelo(h,*q.T)-y,q[:,1]-z];foot=top.copy();foot[:,1]=-max(4.,r*.056)
  v1=np.stack([top[:-1],top[1:],foot[1:],foot[1:],foot[:-1],top[:-1]],axis=1).reshape(-1,3)
  groups.append(np.c_[v1,np.full(len(v1),4)])
 a=np.vstack(groups).astype('<f4')
 return base64.b64encode(a.tobytes()).decode()
def main():
 t=grid;result,_=compiled();m=[]
 for key,(title,x,z,r,y,state,caption) in blueprints.items():
  j=int(key!='ZC');db=result[j];images=[];mesh=[]
  for num,(data,h) in enumerate([(dbs[j],grid),(db,t)]):
   im=plan(data,h,x,z,r)
   images.append(png(im));mesh.append(prepared(h,data,x,z,r,y))
   im.save(P/f'vista_{key}{num}.png')
  marker=[]
  m.append(dict(id=key,title=title,center=[x,z],r=r,state=state,caption=caption,mask=png(masks(x,z,r)),images=images,mesh=mesh,marker=marker,trace=[]))
  print(key,len(mesh[-1]))
 save(P/'vistas.json',m)
if __name__=='__main__':main()
