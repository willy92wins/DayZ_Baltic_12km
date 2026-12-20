from piezas import *
import scipy.ndimage as nd
from dibujo import plan,png
import base64
pair=[DB(dict(np.load(P/'real.npz')),j)for j in range(2)]
blueprints={
 'A':('Recodo',1451.,1179.,29.,2.65,'Primer tramo · Zhelcha','La orilla serpentea desde la poza. Arrastra la barra para comparar las esquinas de las celdas de seis metros con el nuevo perfil de grava.'),
 'B':('Isla',1466.,1228.,20.,2.65,'Curva junto a la isla','La curva acompaña la punta sumergida. La grava cubre menos de un metro cuadrado de agua dentro del contorno cartográfico. Todos los nodos de apoyo se mantienen.'),
 'C':('Vega',1487.,1273.,40.,2.65,'Sector central','Las dos orillas tienen pendientes distintas. El lecho se abre en los remansos y se estrecha entre las raíces. El perfil permite ver cómo se redondea el fondo.'),
 'D':('Meandro',1498.,1351.,35.,2.65,'Giro al nordeste','Los bancos de grava se alternan con taludes de tierra. La sección A–B atraviesa la curva que antes seguía las diagonales de la cuadrícula.'),
 'E':('Lago',1520.,1391.,22.,2.71,'Entrada al lago','Las dos orillas se abren a distinta altura del recorrido para evitar dos puntas en la entrada al lago.'),
 'ZD':('Boca',1427.8,1153.74,5.65,2.88,'Transición bajo el agua','La grava prolonga el lecho bajo la unión del arroyo con la poza. Se mantiene la pendiente de la lámina de agua. El efecto de los reflejos requiere comprobarlo en DayZ.')}
sects={'ZD':(1428.,1153.64,0.,1.,2.82)}
for name,u in zip(['A','B','C','D','E'],[26,84.2,119.,228.,269.]):
 k=int(round(u*4));sects[name]=(*c[k],*n[k],9.5)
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

