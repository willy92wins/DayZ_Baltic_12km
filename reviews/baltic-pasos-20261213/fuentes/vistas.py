from nativo import *
import base64
blueprints={
 'P':('Pliussa',2041,5273,53,2.52,'Orilla suavizada','Se ha redondeado la curva del oeste y se ha integrado la poza de 1,52 m² en el talud. Al recorrer la orilla cada 5 cm, los giros mayores de 60° bajan del 10,76 % al 0,19 %.'),
 'LE':('Lemovzha',5662,5392,45,2.12,'Unión lateral','El arroyo sale de la grava hacia el este y desemboca en el primer margen libre del cauce mayor. Se conserva la cota de la desembocadura y el corredor navegable.'),
 'VR':('Vruda',5106,5826,43,2.38,'Unión lateral','La unión sigue el lado libre del humedal. El borde de grava se inclina con el lecho. La lámina termina bajo la cresta para evitar una segunda poza.'),
 'SA':('Saba',6030,4476,133,2.66,'Brazo norte','Los dos brazos cortos se conservan dentro del humedal. El nuevo cauce enlaza las dos masas de agua por terreno libre, rodeando la zona protegida.'),
 'SU':('Suyda',8432,7566,45,3.8,'Separado por el tren','Las orillas se han suavizado hasta donde permiten los apoyos. El tren atraviesa un terraplén macizo. Para abrir este paso haría falta una obra de drenaje o un puente.'),
 'Z1':('Zhelcha',1428,1158,28,2.65,'Umbral protegido','La separación de 1,01 m permanece en el apoyo de la isla. Se ha tendido el talud exterior. Los cuatro vértices del paso directo quedan dentro de la protección.')}
roads=Inventory(kinds=['rail','firme'])
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode('ascii')
def plan(db,h,x,z,r,n=852):
 m,w,b=scene(db,h,x,z,r,n);height=np.maximum(m,b)
 step=2*r/(n-1)
 dy,dx=np.gradient(height,step);lite=(.57*dy+.48*dx+.64)/np.sqrt(1+dx*dx+dy*dy)
 d=nd.gaussian_filter(height,4.7/step)-height
 shade=np.clip(.995+.59*(lite-.64)-.094*np.clip(d,-.8,1.3),.51,1.26)
 scale=np.clip((height-2.42)*.35,0,1)
 base=np.array([209,205,158])[None,None,:]-scale[:,:,None]*[52,26,29]
 dusk=.029*np.exp(-((np.sin(height*np.pi)/.116)**2))
 col=np.where((b>m)[:,:,None],[220,197,160],base)*(shade-dusk)[:,:,None]
 dep=w-height;water=np.clip(dep/.63,.0,1.)**.72
 col=np.where((dep>.001)[:,:,None],np.array([107,207,189])-water[:,:,None]*[100,112,80],col)
 im=Image.fromarray(np.clip(col,0,255).astype('u1'))
 draw=ImageDraw.Draw(im,'RGBA')
 for t in roads.local('rail',x,z,r):
  draw.polygon([((u-x)/step+(n-1)/2,(z-v)/step+(n-1)/2) for u,_,v in t],fill=(77,66,54,198))
 return im
def masks(x,z,r,n=852):
 u,v=np.meshgrid(x+np.linspace(-r,r,n),z-np.linspace(-r,r,n));ij=where(u,v)
 img=np.zeros((n,n,4),'u1')
 for name,col in [('ambiental',[100,67,140]),('humedal',[20,100,72]),('navegable',[26,76,151]),('reserva',[90,62,132]),('apoyos',[142,45,54]),('tren',[142,45,54]),('firme',[142,45,54])]:
  f=fixed[name][ij]
  img[f]=col+[79];img[f&~nd.binary_erosion(f,iterations=2)]=col+[182]
 return Image.fromarray(img)
def prepared(h,db,x,z,r,y):
 groups=[]
 for code,src in enumerate([terrain(h,x,z,r+9),db.local('lechos',x,z,r+8),db.local('laminas',x,z,r+8),roads.local('rail',x,z,r+8)]):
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
 t=np.load(P/'alturas_finales.npy');db=Colada(1);m=[]
 for key,(title,x,z,r,y,state,caption) in blueprints.items():
  images=[];mesh=[]
  for num,(data,h) in enumerate([(dbs[1],grid),(db,t)]):
   im=plan(data,h,x,z,r)
   images.append(png(im));mesh.append(prepared(h,data,x,z,r,y))
   im.save(P/f'vista_{key}{num}.png')
  marker=[]
  if key!='P':
   for side in ['ini','fin']:
    a,b=casos[key][side];marker.append([(a-x)/r,(z-b)/r])
  m.append(dict(id=key,title=title,center=[x,z],r=r,state=state,caption=caption,mask=png(masks(x,z,r)),images=images,mesh=mesh,marker=marker))
  print(key,len(mesh[-1]))
 save(P/'vistas.json',m)
if __name__=='__main__':main()
