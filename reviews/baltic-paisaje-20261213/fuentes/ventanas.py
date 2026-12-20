from contacto import *
import base64,zlib
zones=[
 (7,'Chiórnaya · El meandro',15064,57,.76,-.38,'El rebaje se abre a ambos lados de la curva. Oculta el agua para seguir el escalonado del fondo.'),
 (3,'Pliussa · Aguas abajo',1125,61,.64,.36,'La orilla interior gana una zona de poca pendiente. Los apoyos del puente de Pliussa quedan fuera de esta intervención.'),
 (4,'Desmonte de carretera',-1,78,.57,-.19,'El cambio se reparte entre la coronación y el pie de la ladera. La línea gris indica la superficie de rodadura.'),
 (2,'Chiórnaya · Ribera oriental',21533,69,.65,-.33,'El fondo se ensancha en los entrantes entre las dos curvas. La cámara mantiene la escala vertical real.'),
 (5,'Orédezh · Canal del este',27230,61,.74,.34,'La transición hacia la margen baja ocupa más terreno. El agua conserva su cota.'),
 (6,'Chiórnaya · Tramo bajo',10553,68,.59,.56,'La curva atraviesa la cuadrícula en diagonal. Las dos riberas tienen pendientes diferentes.'),
 (1,'Chiórnaya · Norte',19035,74,.68,-.58,'El ensanche de la vaguada se detiene antes de la zona de marea protegida.'),
 (8,'Orédezh · Curva del sur',30935,74,.75,-.26,'El retoque de la orilla enlaza las zonas anchas y las estrechas del cauce.'),
 (0,'Ribera del noroeste',13667,70,.63,.36,'Intervención ligera en los hombros exteriores. La anchura del agua se conserva en esta sección.'),
 (4,'Chiórnaya · Centro',17756,75,.63,.38,'Desde arriba se distingue la entrada del cauce entre las dos laderas.'),
 (2,'Tosna · Talud oriental',42733,56,.83,-.35,'El relieve acompaña la orilla en un tramo muy estrecho. El lecho modelado y el borde exterior de la lámina limitan la apertura.'),
 (2,'Talud ferroviario',-2,63,.51,.22,'Se suaviza el borde del terraplén. La franja oscura representa su superficie física.'),
 (3,'Pliussa · El recodo',1225,72,.80,-.28,'Aquí persisten esquinas de la cuadrícula junto a raíces y bordes de agua protegidos. Es uno de los puntos que conviene ver en el cliente.')]
def pack(t):
 b=zlib.compress(np.ascontiguousarray(t,dtype='<f4').tobytes(),6)
 return base64.b64encode(b).decode('ascii')
def ventana():
 out=[];axis=np.load('ejes.npy');s=read('medidas.json')['sectores']
 g=np.load('nuevo.npy')
 geom={}
 for k in ['laminas','lechos','rail','firme']:
  tri=np.load(k+'.npy',mmap_mode='r')
  geom[k]=(tri,cKDTree(tri[:,0,::2]))
 for zone,name,idx,r,pitch,shift,caption in zones:
  river=idx>=0
  if river:
   x,z,y,_,nx,nz=axis[idx,:6]
   angle=np.arctan2(-nz,-nx)+shift
   size=18.
  else:
   x,z,nx,nz,angle=(5202.,7104.,.23,.973,-.58)if idx==-1 else (8663.,9133.,.57,-.822,2.38)
   y=float(suelo(h,np.array([x]),np.array([z]))[0]);size=48.
  origin=np.asarray([x,y,z])
  I,J=np.meshgrid(np.arange(-33,34)+round((12282-z)/6),np.arange(-33,34)+round(x/6),indexing='ij')
  assert I.min()>=0 and J.min()>=0 and I.max()<2048 and J.max()<2048
  terrain=np.stack([6*J-x,h[I,J]-y,z-12282+6*I,g[I,J]-y],axis=-1)
  a=np.arange(67*67).reshape(67,67)[:-1,:-1].ravel()
  faces=terrain.reshape(-1,4)[a[:,None]+[0,1,68,0,68,67]].reshape(-1,4)
  buf=[np.column_stack([faces,np.zeros(len(faces))])]
  u=np.linspace(-size,size,193)
  pts=np.column_stack([x+u*nx,z+u*nz])
  floor=suelo(h,*pts.T);finish=suelo(g,*pts.T)
  mask=np.zeros(len(u),dtype=bool)
  for k,typ in [('lechos',1),('firme',2),('rail',3),('laminas',4)]:
   t,tree=geom[k];face=t[tree.query_ball_point([x,z],224.)]
   if not len(face):continue
   if k=='laminas':
    level=lamina(face,pts);mask=level>0
   data=(face-origin).reshape(-1,3)
   buf.append(np.column_stack([data[:,0],data[:,1],-data[:,2],data[:,1],np.full(len(data),typ)]))
  curve=dict(span=size,before=floor.round(3),after=finish.round(3),water=[round(l,3)if m and river else None for l,m in zip(level,mask)]if mask.any()else [None]*len(u))
  obj=dict(name=name,zone=zone,n=idx,center=[round(float(t),1)for t in origin],distance=r,angle=angle,pitch=pitch,note=caption,sector=s[zone],section=curve,bin=pack(np.vstack(buf)))
  print(zone,name,len(obj['bin']))
  out.append(obj)
 save('ventanas.json',out)
if __name__=='__main__':ventana()
