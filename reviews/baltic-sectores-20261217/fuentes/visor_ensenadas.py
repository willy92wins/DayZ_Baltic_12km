from contacto_litoral import *
import visor_fluido as vf
puntos=[
 (30,[3272,7384],[.97,-.16],'Kingisepp · recodo','La orilla donde una punta de tierra se adentraba en el agua.'),
 (31,[4171,8948],[.72,.69],'Nezhnovo · paso estrecho','Los dos bordes del arroyo al cruzar el humedal.'),
 (32,[4298,5999],[.51,.86],'Hacia Maly Sabsk','Encuentro de un brazo bajo con el cauce más ancho.'),
 (33,[3145,7410],[.82,.56],'Kingisepp · brazo bajo','Tramo encajado entre el bosque y el borde del humedal.'),
 (34,[2739,8552],[.76,.65],'Costa al oeste de Nezhnovo','La superficie abierta y la llegada de los árboles a la orilla.')]
def longitud(x):return np.linalg.norm(x,axis=-1)
def elegir(num,c,dir,nombre,subt,t,plant,radio):
 c=np.array(c,dtype=float);dir=np.array(dir,dtype=float);dir/=longitud(dir)
 cero=.75
 objetivo=max(cero,tierra(t,c[None]).item())+.14
 assert objetivo<1.6,(c,objetivo)
 # Posiciones sobre el terreno, 10 a 18 m del punto de interés. Conservar el agua al fondo y los dos bordes en el cuadro.
 s=np.arange(-18.,18.1,.375)
 q=c+np.stack(np.meshgrid(s,s),-1).reshape(-1,2)
 u=c-q;dist=longitud(u);h=tierra(t,q)
 rumbo=u/np.maximum(dist[:,None],1.e-10)
 ang=np.degrees(np.arctan2(objetivo-h-1.6,dist))
 pendiente=abs(tierra(t,q[:,None]+np.array([[.4,0],[-.4,0],[0,.4],[0,-.4]]))-h[:,None]).max(1)
 mask=(dist>9.75)&(dist<17.3)&(h>1.24)&(ang>=-23)&(ang< -8.)&(pendiente<.19)&(np.abs(rumbo@dir)>.21)
 ids=np.flatnonzero(longitud(plant-c)<40)
 assert len(ids)>0
 bosque=cKDTree(plant[ids])
 def distancias(pts):
  dis,j=bosque.query(pts,k=min(len(ids),10))
  return np.min((dis-radio[ids[j]]).reshape(len(pts),-1),axis=1)
 mask&=distancias(q)>.98
 fr=np.linspace(.03,.975,24)
 idx=np.flatnonzero(mask);assert len(idx)>12,(num,len(idx))
 qa=q[idx];altura=h[idx]+1.6
 banda=np.stack([rumbo[idx,1],-rumbo[idx,0]],axis=-1)
 def ver(p,estimado):
  r=qa[:,None]*(1.-fr[None,:,None])+p[:,None]*fr[None,:,None]
  z=altura[:,None]*(1.-fr)+estimado[:,None]*fr
  minimo=np.min(z-np.maximum(tierra(t,r),cero),axis=1)
  libres=distancias(r.reshape(-1,2)).reshape(len(idx),-1)
  return minimo,libres
 cielo,ves=ver(np.broadcast_to(c,qa.shape),np.full(len(idx),objetivo))
 peso=(np.sum(np.maximum(.88-ves,0.),1)*3.2+np.mean(ves<.16,1)*18.+np.maximum(.17-cielo,0.)*80
       +.19*abs(ang[idx]+14.9)+.23*abs(dist[idx]-13.2)+.55*abs(np.abs(rumbo[idx]@dir)-.659))
 # Ver bien los tres puntos del cauce y dejar la vegetación como marco lateral.
 for desplazamiento in (-5.8,-2.8,2.8,5.8):
  p=c+np.broadcast_to(desplazamiento*dir,qa.shape)
  vy=np.maximum(tierra(t,p),cero)+.085
  cima,acceso=ver(p,vy)
  peso+=np.maximum(.06-cima,0.)*4.3+np.minimum(4,np.sum(np.maximum(.56-acceso,0.),1)*.86)
  peso+=np.maximum(0.,2.8-np.abs(desplazamiento*(banda@dir)))*.38
 def ficha(i):return [round(float(q[i,0]),6),round(float(h[i]),6),round(float(q[i,1]),6)]
 orden=np.argsort(peso)
 for m in orden:
  i=idx[m]
  if cielo[m]<.03 or ves[m].min()<-.47:break
  vecinos=[]
  for j in orden:
   k=idx[j]
   if peso[j]>peso[m]+4.:break
   if not .365<longitud(q[i]-q[k])<1.67 or abs(h[i]-h[k])>.24:continue
   if cielo[j]>.03 and ves[j].min()>-.72 and all(longitud(q[k]-q[l])>.365 for l in vecinos):vecinos.append(k)
   if len(vecinos)>=4:break
  if len(vecinos)>=3:break
 assert cielo[m]>.03 and ves[m].min()>-.47 and len(vecinos)>=3,(num,peso[m],cielo[m],ves[m].min())
 iid='V%02d'%num
 sec=int(q[i,0]//3072+4*((12288.-q[i,1])//3072)+1)
 print(iid,sec,nombre,ficha(i),objetivo,round(ang[i],1),len(vecinos),round(ves[m].min(),3),round(cielo[m],3),flush=True)
 return (dict(id=iid,feet=ficha(i),target=[int(c[0]),round(objetivo,6),int(c[1])],alts=[ficha(k)for k in vecinos]),
    dict(id=iid,sector=sec,lugar=c,titulo=nombre,subtitulo=subt,tipo='ribera',coste=peso[m],angulo=ang[i],libre=ves[m].min()))
def visita():
 root=D/'N1';r=read(root/'wrp.json')
 raw=(root/'baltic_trial.wrp').read_bytes();assert code(raw)==r['wrp']
 t=np.load(root/'altura_prueba.npy');assert code(t.tobytes())==r['alturas']
 filas=np.frombuffer(raw,dtype=vv.DTYPE,offset=r['offset'],count=r['objetos'])
 cat=read(E/'especies.json')
 lut=np.zeros((r['catalogo'],4))
 for j,u in cat.items():lut[int(j)]=[*u['centro'],u['radioV']]
 pts=filas['matrix'][:,9::2]
 dist=cKDTree([q[1]for q in puntos]).query(pts,distance_upper_bound=65.)[0]
 sel=filas[(dist<65.)&np.isin(filas['model'],np.array(list(map(int,cat))))]
 pro=lut[sel['model']];tr=sel['matrix'].astype(float)
 pie=tr[:,9:]-np.einsum('ij,ijk->ik',pro[:,:3],tr[:,:9].reshape(-1,3,3))
 radio=np.clip(pro[:,3]*longitud(tr[:,:3]),.35,2.4)
 assert np.min(np.linalg.norm(pro[:,:3],axis=1))>=0.
 vals=[elegir(*v,t,pie[:,::2],radio)for v in puntos]
 save(D/'rutaN1.json',[v for v,k in vals]);save(D/'rutaN1-sitios.json',[k for v,k in vals])
if __name__=='__main__':
 if 'seleccion'in sys.argv:visita()
 if 'construir'in sys.argv:
  assert vf.perfil.count("'V29')")==1
  vf.perfil=vf.perfil.replace("'V29')","'V29','V30','V31','V32','V33','V34')")
  vf.construir('N1','visitaN','rutaN1.json')
