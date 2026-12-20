from comun import *
def coord(c):
 q=np.rint(c*np.array([31.,63.,31.])/255.).astype(int)
 return int((q[0]<<11)+(q[1]<<5)+q[2])
def color(k):
 v=np.array([k>>11,(k>>5)&63,k&31],dtype=int)
 return (v<<[3,2,3])|(v>>[2,4,2])
def remate(muestra,before,goal,peso,raw,post):
 # Afinar sólo los bloques de 4x4 m donde el decodificador aún crea una mancha de bosque bajo agua.
 y,x,d,r,g,s,z,f,h=muestra
 problema=(post[y,x,0]>45)&(d<=0.)&~f
 if not np.any(problema):return raw,post
 inmerso=np.zeros(peso.shape,bool);estero=inmerso.copy()
 inmerso[y,x]=(d<=0.)&~f;estero[y,x]=s
 out=bytearray(raw)
 for k in np.unique(x[problema]//4+96*(y[problema]//4)):
  j,i=divmod(k,96)
  t=np.s_[j*4:j*4+4,i*4:i*4+4]
  old=before[t][:,:,:3].reshape(-1,3).astype(float);ahora=post[t][:,:,:3].reshape(-1,3).astype(float);want=goal[t].reshape(-1,3)
  mo=inmerso[t].ravel();wet=estero[t].ravel();wt=peso[t].ravel()
  fijos=wt==0
  if np.all(fijos):continue
  # Probar un extremo sin componente de pinar y otro anclado a los tonos realmente presentes.
  c0,c1=struct.unpack_from('<HH',raw,int(k*16+8))
  pal=sorted({c0,c1,0,*[coord(a)for a in np.vstack([np.unique(old,axis=0),np.unique(ahora,axis=0),np.unique(want[mo],axis=0)])]})
  pares=[(p,q)for p in pal for q in pal if p>=q and min(p,q)<(6<<11)]
  arr=np.array([[color(p),color(q)]for p,q in pares]);a,b=arr[:,0],arr[:,1]
  cp=np.stack([a,b,(2*a+b)//3,(a+2*b)//3],1).astype(float)[:,None]
  dif=cp-old[None,:,None]
  mal=(cp.sum(3)>260)|(dif[:,:, :,0]>4)|(dif.sum(3)>7)|(fijos[None,:,None]&np.any(dif!=0,3))
  mal|=(np.abs(dif[:,:,:,1:]).max(3)>8.)&wet[None,:,None]
  mal|=((~mo)[None,:,None]&((np.abs(cp-ahora[None,:,None])).max(3)>25.))
  mal|=((mo&(ahora[:,0]<=45))[None,:,None]&(cp[:,:,:,0]>45))
  def precio(px):
   diferencia=((px-want[None,:,None])**2).sum(3)
   return diferencia*(wt[None,:,None]+1.)+mo[None,:,None]*(px[:,:,:,0]>45.)*1.6e6+mo[None,:,None]*(px[:,:,:,0]**2)*13.
  c=precio(cp)+mal*1.e12
  total=c.min(2).sum(1)
  m=np.argmin(total)
  if total[m]+.1>=precio(ahora[None,:,None]).sum()or total[m]>1.e11:continue
  sel=c[m].argmin(1)
  nuevo=cp[m,0,sel]
  if np.sum((nuevo[:,0]>45)&mo)>=np.sum((ahora[:,0]>45)&mo):continue
  bits=int(np.sum(sel.astype(np.int64)<<(np.arange(16)*2)))
  struct.pack_into('<HHI',out,int(k*16+8),*pares[m],bits)
  post[t][:,:,:3]=nuevo.reshape(4,4,3).astype('B')
 return bytes(out),post
