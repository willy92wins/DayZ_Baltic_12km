from acabar import *
from dibujo import plan,png
import base64
blueprints={
 'LE':('Lemovzha',5680,5380,18,2.1,'Codo sur','El codo sur enlaza con el estrechamiento en una curva continua. La esquina que queda abajo a la izquierda pertenece al canal protegido. Activa las zonas protegidas para ver el límite.'),
 'SC':('Saba central',6040,4500,17,2.78,'Doble curva','La orilla interior acompaña al meandro. Al este, las dos raíces más próximas al agua quedan en seco.'),
 'SO':('Saba oeste',5935,4530,18,2.65,'Bifurcación','El agua gira en arco hacia el este. La orilla de grava sale del tramo estrecho y se ensancha en el exterior sin cerrar el brazo lateral.'),
 'LI':('Lemovzha norte',5652,5397,13,2.10,'Margen opuesto','Se rebajó la punta central y se suavizó la orilla de enfrente. El contorno de agua enlaza ambas curvas junto a la zona protegida.'),
 'SE':('Saba este',6126,4420,14,2.82,'Salida del meandro','La punta de tierra que dividía las dos direcciones del cauce termina en una curva corta y redondeada.'),
 'LO':('Lemovzha alto',5641,5409,10,2.14,'Encuentro con la grava','En la margen derecha se ha suavizado la entrada al estrecho junto al lecho anterior. La unión con la grava antigua sigue visible.'),
 'SM':('Saba medio',6012,4503,13,2.75,'Brazo norte','Dos pequeñas curvas sustituyen los quiebros que seguían las diagonales del terreno en el borde del humedal.'),
 'SF':('Saba bajo',6059,4499,13,2.77,'Empalme oriental','El borde exterior pierde la esquina que formaba junto al estrechamiento. El cauce se abre de forma gradual hacia el noroeste.'),
 'Z1':('Zhelcha',1424,1160,11,2.65,'Orilla de la isla','La curva exterior se redondea por el oeste. La punta interior de la isla sigue marcada porque coincide con la zona de apoyo. Activa las zonas protegidas para localizarla.'),
 'SU':('Suyda',8412,7577,11,3.06,'Entrada occidental','Ambas orillas giran hacia el puente sin la esquina de la entrada anterior. Activa el hilo de agua para ver el recorrido entre las piedras.'),
 'PU':('Puente',8432,7563,29,3.8,'Paso ferroviario','La vía y los dos estribos se mantienen en el mismo sitio. El hilo pasa por un punto muy estrecho entre las piedras. La vista baja permite comprobar el apoyo y el paso por debajo del tablero.')}
def masks(x,z,r,n=852):
 u,v=np.meshgrid(x+np.linspace(-r,r,n),z-np.linspace(-r,r,n));ij=where(u,v)
 img=np.zeros((n,n,4),'u1')
 for name,col in [('isla',[100,67,140]),('humedal',[20,100,72]),('navegable',[26,76,151]),('reserva',[90,62,132]),('apoyos',[142,45,54]),('tren',[142,45,54]),('firme',[142,45,54])]:
  f=fixed[name][ij]
  img[f]=col+[79];img[f&~nd.binary_erosion(f,iterations=2)]=col+[182]
 return Image.fromarray(img)
def railmesh(lod,m):
 v=np.array([xyz(q) for q in lod.vertices])@m[:3]+m[3]
 for part in lod.sections:
  if part.texture_index<0:continue
  name=lod.textures[part.texture_index].lower().split(chr(92))[-1]
  code=next((k for sub,k in [('gravel',1),('concrete',5),('metal_plate',6),('metal_dark',7),('wood',8)]if sub in name),3)
  ids=[]
  for i in part.get_face_indices(lod.faces):
   a=lod.faces[i].vertex_indices
   ids.extend([(a[0],x,y) for x,y in pairwise(a[1:])])
  if ids:
   t=v[np.array(ids)]
   if code==1:t=t[t[:,:,1].max(1)>=4.]
   yield code,t
def prepared(h,db,x,z,r,y,rr):
 groups=[]
 objs=[(0,terrain(h,x,z,r+9)),(1,db.local('lechos',x,z,r+8)),(2,db.local('laminas',x,z,r+8))]
 if x>8400:
  for i in np.unique(db.local('rail',x,z,r,ids=True)[1]):
   i=int(i)
   lod=rr if i==railID else obj(i).lods[0]
   for code,src in railmesh(lod,pose(i)):
    objs.append((code,src[sel(src,x,z,r)]))
  for i in [16832978,16832979]:
   stones=tri(obj(i).lods[0],pose(i))
   objs.append((9,stones[sel(stones,x,z,r)]))
 for code,src in objs:
  if not len(src):continue
  t=src.reshape(-1,3)-np.array([x,y,z])
  groups.append(np.c_[t,np.full(len(t),code)])
 # Vertical cut surfaces of the viewer, outside the terrain saved in the WRP.
 for u0,z0,u1,z1 in [(-r,-r,r,-r),(-r,r,r,r),(-r,-r,-r,r),(r,-r,r,r)]:
  q=np.linspace((x+u0,z+z0),(x+u1,z+z1),int(2*r)+1)
  top=np.c_[q[:,0]-x,suelo(h,*q.T)-y,q[:,1]-z];foot=top.copy();foot[:,1]=-max(4.,r*.056)
  v1=np.stack([top[:-1],top[1:],foot[1:],foot[1:],foot[:-1],top[:-1]],axis=1).reshape(-1,3)
  groups.append(np.c_[v1,np.full(len(v1),4)])
 a=np.vstack(groups).astype('<f4')
 return base64.b64encode(a.tobytes()).decode()
def main():
 t=np.load(P/'alturas_finales.npy');db=dbcompiled(P/'cauces')[0][1];m=[]
 rails=[obj(railID).lods[0],od.ODOL.from_bytes((P/'cauces/native/output/blt_06_0106.p3d').read_bytes(),strict=True).lods[0]]
 for key,(title,x,z,r,y,state,caption) in blueprints.items():
  images=[];mesh=[]
  for num,(data,h) in enumerate([(dbs[1],grid),(db,t)]):
   im=plan(data,h,x,z,r)
   if key in ['SU','PU']:
    n=im.width;step=2*r/(n-1)
    stone=np.vstack([tri(obj(i).lods[0],pose(i)) for i in [16832978,16832979]])
    q=raster(stone,x,z,step,n)
    mask=q>np.maximum.reduce(list(scene(data,h,x,z,r,n)))
    out=np.asarray(im).copy()
    a,b=np.gradient(np.where(q<-1,1.9,q),step)
    sun=np.clip(1.+.21*(a+b)/np.sqrt(1+a*a+b*b),.57,1.3)
    out[mask]=np.array([105,99,81])*sun[mask,None];im=Image.fromarray(out)
   images.append(png(im));mesh.append(prepared(h,data,x,z,r,y,rails[num]))
   im.save(P/f'vista_{key}{num}.png')
  marker=[]
  if key in ['PU','Z1']:
   for side in ['ini','fin']:
    a,b=casos['SU' if key=='PU'else key][side];marker.append([(a-x)/r,(z-b)/r])
  m.append(dict(id=key,title=title,center=[x,z],r=r,state=state,caption=caption,mask=png(masks(x,z,r)),images=images,mesh=mesh,marker=marker,trace=read(P/'hilo.json')['coordenadas']if key in ('PU','SU')else []))
  print(key,len(mesh[-1]))
 save(P/'vistas.json',m)
if __name__=='__main__':main()
