from piezas import *
import scipy.ndimage as nd
from dibujo import plan,png
import base64
from shapely.geometry import shape
islands=sh.union_all([shape(poly)for _,poly,_ in read(P/'islas.json')])
pair=[DB(dict(np.load(P/'real.npz')),j)for j in range(2)]
blueprints={
 'A':('Tigoda',11378.,6741.,39.,1.45,'Perfil 105 · Antes y después','El nuevo lecho enlaza las dos curvas sin seguir los escalones de seis metros. En la margen oeste también se ha integrado una poza aislada.'),
 'B':('Puente',11356.8,6720.,22.,1.45,'Cruce de carretera','La grava se estrecha entre las bases del puente. En la vista baja puedes ver el tablero y los apoyos. El perfil atraviesa el cauce bajo el tablero.'),
 'C':('Entrada',11325.,6699.,12.,1.45,'Extremo suroeste','La lámina enlaza con la pieza que entra por la izquierda. La orilla gira sobre el nuevo fondo de grava.'),
 'D':('Unión',11403.,6768.,11.,1.52,'Extremo nordeste','Los 25 cm de desnivel de la superficie visible se reparten en una rampa de 3,83 m. El corte A–B sigue la corriente. La superficie de contacto conserva su cota.'),
 'E':('Meandro',11447.,6822.,28.,1.6,'Perfiles 106 y 107 · Sin cambios','El cauce conserva el giro abierto y la pendiente hacia la curva. Las dos vistas coinciden en esta zona.'),
 'S':('Suyda',8432.,7558.,17.,3.,'Bajo el ferrocarril · Sin cambios','El paso se estrecha antes de la vía. La sección A–B muestra el agua bajo el puente. Las piedras quedan sumergidas. El paso visible se estrecha hasta unos 93 cm aguas arriba de la vía.'),
 'ZD':('Zhelcha',1427.8,1153.74,5.65,2.88,'Salida de la poza · Sin cambios','El fondo se prolonga bajo la unión del arroyo con la poza. El reflejo y el borde oscuro solo se pueden valorar en el motor.')}
sects={'ZD':(1428.,1153.64,0.,1.,2.82),'S':(8434.,7556.,.6,1.,6.),'E':(11455.,6822.,1.,0.,8.),'D':(11403.,6767.82,1.,.84,5.1),'B':(11357.,6720.,0.,1.,4.7)}
for name,u in [('A',78.),('C',5.)]:
 k=int(round(u/.175));sects[name]=(*c[k],*n[k],7.)
def sections():
 result=pair
 out={}
 for name,(x,z,dx,dz,r) in sects.items():
  j=1;db=result[j]
  lin=np.linspace(-r,r,761)
  q=np.c_[x+lin*dx/np.hypot(dx,dz),z+lin*dz/np.hypot(dx,dz)]
  rec={'eje':[q[0],q[-1]],'radio':r,'sector':blueprints[name][0]}
  for h,d,t in [(grid,dbs[j],'antes'),(g,db,'ahora')]:
   base=suelo(h,*q.T);rock=heights(d.local('lechos',x,z,r+3),q);y=heights(d.local('laminas',x,z,r+3),q)
   bed=np.maximum(base,rock)
   mask=y>bed+.001
   rec[t]=dict(suelo=bed.round(4),agua=np.where(y>0,y,-1).round(4),grava=1*(rock>base))
   if t=='ahora':
    runs=np.split(np.flatnonzero(mask),np.flatnonzero(np.diff(np.flatnonzero(mask))>1)+1)
    print(name,[(round(lin[a[0]],2).item(),round(lin[a[-1]],2).item(),round(float((y-bed)[a].max()),2))for a in runs if len(a)])
  out[name]=rec
 save(P/'perfiles.json',out)

def masks(x,z,r,n=852):
 u,v=np.meshgrid(x+np.linspace(-r,r,n),z-np.linspace(-r,r,n));ij=where(u,v)
 img=np.zeros((n,n,4),'u1')
 support=(fixed['navegable']|fixed['isla'])[ij]
 img[support]=[113,91,36,25];img[support&~nd.binary_erosion(support,iterations=2,border_value=1)]=[144,103,23,162]
 for name,col in [('humedal',[20,100,72]),('reserva',[90,62,132]),('apoyos',[142,45,54]),('tren',[142,45,54]),('firme',[142,45,54])]:
  f=fixed[name][ij]
  img[f]=col+[79];img[f&~nd.binary_erosion(f,iterations=2)]=col+[182]
 for geom,col in [(p9,[26,76,151]),(islands,[100,67,140])]:
  sh.prepare(geom)
  f=sh.intersects_xy(geom,u,v)
  img[f]=col+[102];img[f&~nd.binary_erosion(f,iterations=2,border_value=1)]=col+[226]
 return Image.fromarray(img)
def prepared(h,db,x,z,r,y):
 groups=[]
 objs=[(0,terrain(h,x,z,r+9)),(1,db.local('lechos',x,z,r+8)),(2,db.local('laminas',x,z,r+8))]
 for idx,kind in [(19399094,6),(19400239,9)]:
  if np.linalg.norm(pose(idx)[-1,::2]-[x,z])>185:continue
  t=tri(obj(idx).lods[0],pose(idx))
  t=t[np.all(t[:,:,::2].max(1)>[x-r,z-r],axis=1)&np.all(t[:,:,::2].min(1)<[x+r,z+r],axis=1)]
  objs.append((kind,t))
 for code,src in objs:
  if not len(src):continue
  t=src.reshape(-1,3)-np.array([x,y,z])
  groups.append(np.c_[t,np.full(len(t),code)])
 # Vertical cut surfaces of the viewer, outside the terrain saved in the WRP.
 for u0,z0,u1,z1 in [(-r,-r,r,-r),(-r,r,r,r),(-r,-r,-r,r),(r,-r,r,r)]:
  q=np.linspace((x+u0,z+z0),(x+u1,z+z1),min(650,int(22*r)+1))
  top=np.c_[q[:,0]-x,suelo(h,*q.T)-y,q[:,1]-z];foot=top.copy();foot[:,1]=-max(4.,r*.056)
  v1=np.stack([top[:-1],top[1:],foot[1:],foot[1:],foot[:-1],top[:-1]],axis=1).reshape(-1,3)
  groups.append(np.c_[v1,np.full(len(v1),4)])
 a=np.vstack(groups).astype('<f4')
 return base64.b64encode(a.tobytes()).decode()
def main():
 t=g;result=pair;m=[]
 for key,(title,x,z,r,y,state,caption) in blueprints.items():
  j=1;db=result[j];images=[];mesh=[]
  for num,(data,h) in enumerate([(dbs[j],grid),(db,t)]):
   im=plan(data,h,x,z,r)
   images.append(png(im));mesh.append(prepared(h,data,x,z,r,y))
   im.save(P/f'vista_{key}{num}.png')
  marker=[]
  m.append(dict(id=key,title=title,center=[x,z],r=r,state=state,caption=caption,mask=png(masks(x,z,r)),images=images,mesh=mesh,marker=marker,trace=[]))
  print(key,len(mesh[-1]))
 save(P/'vistas.json',m);sections()
if __name__=='__main__':main()

