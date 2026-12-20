from acabar import *
from dibujo import plan,png
import base64
blueprints={
 'SU':('Suyda',8432,7563,37,3.8,'Paso bajo la vía','El arroyo recorre el antiguo terraplén entre dos estribos en seco. Se conserva la rasante del tren. La parte más estrecha está entre las rocas del oeste. En la vista 3D puedes mirar bajo el puente.'),
 'Z1':('Zhelcha',1427,1159,19,2.65,'Curva al oeste','El paso rodea la punta de la isla por el oeste a la cota original de 2,65 m. La curva nueva mantiene intacto el terreno bajo la isla. Activa las zonas protegidas para ver dónde se evitó excavar.'),
 'LE':('Lemovzha',5666,5389,35,2.12,'Salida de la curva','Los cambios de dirección de más de 60° bajan del 12,08 % al 8,54 % de la orilla muestreada. El codo sur sigue siendo cerrado, junto a las raíces y al límite del canal.'),
 'SA':('Saba',6030,4476,124,2.66,'Brazo norte','Los giros de más de 60° bajan del 6,47 % al 4,65 % de la orilla muestreada. Se han suavizado ambos extremos y se mantiene el paso central junto al humedal.'),
 'PU':('Puente',8433,7557,12,4.2,'Detalle del Suyda','El tablero sigue la vía original. Los dos estribos apoyan en la orilla seca con las bases enterradas al menos 72 cm. En 3D, gira a ras de agua para ver los apoyos y las rocas del cauce.'),
 'SC':('Meandro',6039,4501,25,2.66,'Detalle del Saba','Este brazo rodea el humedal. Se ha conservado el giro central más marcado para no estrechar el paso. El ajuste se concentra en la entrada y la salida de este codo.')}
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
 t=np.load(P/'alturas_finales.npy');db=dbcompiled(P/'finales')[0][1];m=[]
 rails=[obj(railID).lods[0],od.ODOL.from_bytes((P/'finales/native/output/blt_06_0106.p3d').read_bytes(),strict=True).lods[0]]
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
  if key in ['SU','Z1']:
   for side in ['ini','fin']:
    a,b=casos[key][side];marker.append([(a-x)/r,(z-b)/r])
  m.append(dict(id=key,title=title,center=[x,z],r=r,state=state,caption=caption,mask=png(masks(x,z,r)),images=images,mesh=mesh,marker=marker,trace=read(P/'hilo.json')['coordenadas']if key in ('PU','SU')else []))
  print(key,len(mesh[-1]))
 save(P/'vistas.json',m)
if __name__=='__main__':main()
