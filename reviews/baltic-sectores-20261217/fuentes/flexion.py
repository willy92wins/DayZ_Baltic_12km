from ribazo import *
from scipy.spatial import Delaunay
def interp(o,s):
 return mix(s,.03,2.38)*(1.-mix(s,o.L-2.27,o.L-.03))
def agua_linea(o):
 s=np.hstack([np.linspace(u,v,math.ceil((v-u)/getattr(o,'paso_agua',.48)),endpoint=False)for u,v in pairwise(o.sta)]+[np.array([o.L])])
 lado=np.array([-1.,1.]);w=ancho0(o,s[:,None],lado[None,:])
 base=np.where(s<.5*o.L,o.ancho0[0],o.ancho0[1])
 f=interp(o,s)[:,None]
 cot=o.agua(s)
 extension=.448-.117*cerca_paso(o,s)
 amplitud=(1-f)*base[:,None]+f*(w+extension[:,None])
 q=o.xyz(s[:,None],lado[None,:]*amplitud)
 pts=np.stack([q[:,:,0],np.broadcast_to(cot[:,None],q.shape[:2]),q[:,:,1]],2)
 pts[0]=o.juntas[0];pts[-1]=o.juntas[-1]
 g=pts.copy();g[:,:,1]-=.07*(1-f)+.011*f
 idx=np.vstack([np.arange(0,len(s)*2-2,2)[:,None]+np.array(d) for d in [(0,1,2),(1,3,2)]])
 def totris(p):
  t=p.reshape(-1,3)[idx]
  assert np.min(cruza((t[:,1]-t[:,0])[:,::2],(t[:,2]-t[:,0])[:,::2])*(-1.))>.27
  return t
 return s,pts,g,totris(pts),totris(g)
def lengueta(o,puntos,t):
 # Seguir la curva final con una banda que se pierde antes de la cota del humedal.
 ss=np.arange(-4.95,2.77,.071)
 k=np.minimum(ss+o.L,o.L)
 u=ss.clip(0)
 q=o.eje(k)+np.stack([.695*u-.133*u*u,.72*u+.082*u*u],1)
 tangent=unit(np.where((ss<0)[:,None],o.eje(k,1),np.stack([.695-.266*u,.72+.164*u],1)))
 d=np.array([-2.12,-1.69,-1.34,-1.1,-.825,-.669,0.,.669,.825,1.1,1.36,1.72,2.12])
 xs=(q[54::4,None]+perp(tangent)[54::4,None]*d[:,None]).reshape(-1,2)
 xs=xs[(cKDTree(puntos[:,::2]).query(xs)[0]>.131)&(xs[:,1]<2241.)]
 m=np.ones(len(xs),bool)
 for i,j in sorted(cKDTree(xs).query_pairs(.139)):
  if m[i]:m[j]=False
 xs=xs[m]
 a=np.vstack([puntos,np.c_[xs[:,0],suelo(xs,t)-.128,xs[:,1]]])
 xp=a[:,0];zp=a[:,2]
 dist,j=cKDTree(q).query(a[:,::2]);ld=ss[j]+np.sum((a[:,::2]-q[j])*tangent[j],1)
 bz=mix(ld,-4.41,-2.36)*(1.-mix(ld,1.22,2.51))*(1.-mix(dist,1.56,2.75))*(1.-mix(zp,2240.19,2241.))
 bz[(j==0)|(j==len(q)-1)]=0.
 k=bz>0.
 w=.943-.144*mix(ld,-2.57,-.09)+.071*mix(ld,.03,1.53)
 nivel=o.agua(np.minimum(o.L,o.L+ld))+.009-.028*np.maximum(0.,ld)
 rel=np.minimum(1.,dist/w)
 ideal=nivel-.339*(1.-rel**2.36)+np.maximum(dist-w,0.)*.35
 a[k,1]=(1-bz[k])*a[k,1]+bz[k]*ideal[k]
 return a
def talud(o,t):
 # Red propia en el interior con dos hileras alrededor de cada línea mojada. Tierra triangulada más abierta al exterior.
 s=np.linspace(0,o.L,math.ceil(o.L/getattr(o,'paso_malla',.512))+1)[1:-1]
 if hasattr(o,'filas'):s=np.sort(np.r_[s,o.filas])
 d=np.hstack([-ancho0(o,s[:,None],-1.)*np.array([1.,1.,.817,.49])+[-.49,-.091,0,0],
   np.zeros((len(s),1)),ancho0(o,s[:,None],1.)*np.array([.49,.817,1.,1.])+[0.,0.,.091,.49]])
 s=np.broadcast_to(s[:,None],d.shape).ravel();d=d.ravel()
 # Perfil de transición en el primer y el último metro. El anillo inicial y el final son los de las piezas vecinas.
 q=o.xyz(s,d)
 h=fondo(o,s,d)
 for j in [0,-1]:
  p=o.grava[j]
  dist=s if j==0 else o.L-s
  coord=(p[:,::2]-o.g0[j,::2])@perp(o.eje(0. if j==0 else o.L,1))
  v=1.-mix(dist,.113,2.14)
  h=h*(1.-v)+np.interp(d,coord,p[:,1])*v
 if hasattr(o,'cierre'):h=o.cierre(s,d,h)
 a=np.vstack([o.grava[0],np.c_[q[:,0],h,q[:,1]],o.grava[-1]])
 k=cKDTree(a[:,::2])
 # En el exterior, la tierra continua recupera la altura y la pendiente de las dos márgenes.
 centro=np.round((o.raw.max(0)+o.raw.min(0))/2.)
 ex=np.ceil((o.raw.max(0)-o.raw.min(0))/2.+19)
 x,z=np.meshgrid(*[np.arange(u-w,u+w+.01,.75)for u,w in zip(centro,ex)])
 q=np.stack([x,z],2).reshape(-1,2)
 sn0,di=o.localizar(q)
 dentro=(sn0>=.37)&(sn0<=o.L-.38)
 val=abs(di)>ancho0(o,sn0,np.sign(di))+.835
 incluir=(k.query(q)[0]>.46)&np.where(dentro,val,True)
 q=q[incluir];s=sn0[incluir];d=di[incluir]
 ini=suelo(q,getattr(o,'prev',tfin));now=suelo(q,t)
 geo=fondo(o,s,d)
 # La inclinación hacia la orilla se apaga al volver al terreno, sin una pared en el canto del modelo.
 cubre=interp(o,s)*(1.-mix(abs(d),2.28,5.75))
 original=ini-.144
 meta=geo*cubre+original*(1.-cubre)
 meta=np.minimum(meta,np.maximum(now+.115,o.agua(s)+.8)+np.maximum(0.,ini-now))
 meta=np.where((s<.1)|(s>o.L-.1),original,meta)
 ext=np.c_[q[:,0],meta,q[:,1]]
 puntos=np.vstack([a,ext])
 if o.k==s13:puntos=lengueta(o,puntos,t)
 dist,_=cKDTree(o.pies[:,::2]).query(puntos[:,::2])
 # Conservar tal cual la tierra que soporta los pies de madera y los dos arranques.
 natural=suelo(puntos[:,::2],t)
 factor=mix(dist,.307,.83)*mix(sh.distance(sh.MultiPoint(np.asarray(param[o.k]['eje'])),sh.points(puntos[:,::2])),1.41,2.65)
 puntos[:,1]=(natural-.136)*(1.-factor)+factor*puntos[:,1]
 # Suelo donde las coronas de grava y la tierra salen una de otra. Retirar paños ciegos, manteniendo una faja completamente enterrada de cierre.
 tri=Delaunay(puntos[:,::2])
 u=tri.simplices
 if o.k==s13:
  # Igualar la inclinación junto a la última curva, manteniendo el fondo y el canal.
  e=np.vstack((u[:,[0,1]],u[:,[1,2]],u[:,[2,0]]))
  adj=np.unique(np.vstack([e,e[:,::-1]]),axis=0)
  x,y,z=puntos.T
  reg=(x>3769.)&(x<3776.)&(z>2235.8)&(z<2241.)
  s,d=o.localizar(puntos[:,::2])
  pesos=reg*mix(y-o.agua(s),.038,.232)*mix(y-natural,-.11,.03)
  i,j=adj.T
  w=1./(np.sum((puntos[i,::2]-puntos[j,::2])**2,1)+.012)
  for _ in range(3):
   delta=np.bincount(i,(y[j]-y[i])*w)/np.bincount(i,w)
   y+=.52*pesos*np.clip(delta,-.085,.087)
 p=puntos[u]
 lados=np.array([[a,b,1.-a-b]for a in [0,.5,1.]for b in [0.,.5,1.]if a+b<=1.])
 v=(lados@p)
 base=suelo(v[:,:,::2].reshape(-1,2),t).reshape(len(v),-1)
 maximo=np.max(v[:,:,1]-base,1)
 flag=maximo>-.003
 for _ in range(2):
  ix=tri.neighbors[flag]
  flag[ix[ix>=0]]=True
 # Retener las primeras hileras del lecho aun cuando casi todo él está bajo la tierra original.
 flag|=(u<len(a)).any(1)
 keep=p[flag]
 longitudes=leng((np.roll(keep,1,1)-keep)[:,:,::2]).max(1)
 if longitudes.max()>2.51:print('mayor',round(longitudes.max(),2),len(keep[longitudes>2.51]),keep[np.argmax(longitudes)].round(2).tolist(),flush=True)
 return keep
def arista(t):
 p,k=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
 ids=k.reshape(-1,3)
 tr=np.vstack([ids[:,[0,1]],ids[:,[1,2]],ids[:,[2,0]]])
 a,n=np.unique(np.sort(tr,axis=1),axis=0,return_counts=True)
 assert max(n)<=2
 return p[a[n==1]]
def leer(o,t,a,g,r,frecuencia=.055):
 s=np.linspace(.0009,o.L-.0009,math.ceil(o.L/frecuencia))
 off=np.arange(-3.,3.001,.025)
 v,d=np.meshgrid(s,off);q=o.xyz(v.ravel(),d.ravel())
 suelo0=suelo(q,t)
 def evalp(z):
  p=Plano(z);return np.hstack([p.top(h)for h in np.array_split(q,7)])
 gv=evalp(r)
 bed=np.maximum(suelo0,gv).reshape(v.shape)
 agua=evalp(a).reshape(v.shape);h=evalp(g).reshape(v.shape)
 z=agua-bed;zh=h-bed;mojado=z>0
 def rangos(x):return np.round(np.percentile(x,[0,50,100]),3)
 anch=np.sum(mojado,0)*.025
 secos=np.sum(np.diff(mojado.astype(int),axis=0)>0,0)
 print(o.k,'ancho',rangos(anch),'calado',rangos(z[120]),rangos(zh[120]),'tramos aislados',np.sum(secos>1),flush=True)
 for lado in (-1,1):
  lim=np.min(np.where((d*lado>0)&~mojado,abs(d),4.),0)
  cambios=np.abs(np.diff(lim));peor=np.argmax(cambios)
  print('borde',lado,rangos(lim),'salto',round(cambios[peor],3),'en',round(s[peor],2),flush=True)
 tr=arista(r);pts=(tr[:,0:1]+(tr[:,1:]-tr[:,0:1])*np.linspace(0,1,31)[None,:,None]).reshape(-1,3)
 libre=pts[:,1]-suelo(pts[:,::2],t)
 r0=pts[libre>.001]
 print('bordes a la vista',np.sum(libre>.002),'mayor',round(max(libre),3),r0[:2].round(2).tolist())
 p=Plano(r);t0=suelo(o.pies[:,::2],t);z0=p.top(o.pies[:,::2])
 print('apoyo',np.round([min(t0-z0),min(t0-o.pies[:,1]),min(Plano(a).dist(o.pies[:,::2],10))],4))
 rr=arista(a)
 vec=rr[:,:,::2].mean(1)
 sel=(leng(vec-o.g0[0,::2])>.01)&(leng(vec-o.g0[-1,::2])>.01)
 muestra=rr[sel].mean(1);m=muestra[:,::2]
 est=muestra[:,1]-np.maximum(suelo(m,t),p.top(m))
 print('agua libre',sum(est>.001),np.max(est).round(3),muestra[est>.001][:3].round(2).tolist())
 return s,off,z,zh,bed
def serie_paso(k,completo=True):
 o=Curso(k);t=Excava(o).calcular()
 s,w,c,vis,hid=agua_linea(o)
 r=talud(o,t)
 print(k,len(s),len(r),len(vis),flush=True)
 if completo:leer(o,t,vis,hid,r,.09)
 return o,t,vis,hid,r
if __name__=='__main__':
 for k in (s13,s14):serie_paso(k)
