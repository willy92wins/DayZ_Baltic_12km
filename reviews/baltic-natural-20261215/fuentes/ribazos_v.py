from ribazos_u import *
import ribazos_u as baseU
def prado(h,p,pts,seed,amp=.62):
 if not len(pts):return 0
 rng=np.random.default_rng(seed+370);a=len(h.faces)
 matas(h,p,pts,seed,amp=amp)
 for j in range(a,len(h.faces),12):
  dry=rng.random()<.39
  for f in h.faces[j:j+12]:
   f.texture=rush if dry else meadow
   # Usar el recorte alfa de la textura local, sin la deformación del clutter del terreno.
   f.material=''
 return (len(h.faces)-a)//12
def plantas(h,p,t,water,seed,maximo=152):
 rng=np.random.default_rng(seed+719)
 surf=abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1])*.5
 n=int(round(surf.sum()*18))
 q=np.einsum('nk,nkj->nj',rng.dirichlet(np.ones(3),n),t[rng.choice(len(t),n,p=surf/surf.sum())])
 x,y,z=q.T;g=suelo1(q[:,::2]);w=lamina(water,q[:,::2]);dry=y-g
 # Manchas de orilla rotas por lenguas de grava y bancos desnudos.
 a=(np.sin(x*.65-z*.22)+np.cos(x*.29+z*.55)+.65*np.sin(x*.94+z*.81)+.6*np.cos(1.7*x-.76*z))
 b=(.31+.69*fade((a+1.63)/2.93))*fade((y-1.694)/.061)
 b*=fade((dry+.13)/.16)*fade((2.44-y)/.35)
 mask=(w+.032<y)&(rng.random(len(x))<b*.40)&(dry>-.059)
 use=q[mask];use[:,1]=np.maximum(use[:,1],g[mask])
 return prado(h,p,use[:maximo],seed,.71)
def rectificar():
 s,b,n,f,w,e,env=plan();t=n.copy()
 # Varía la pendiente de entrada y la anchura de la berma en cada lado por separado.
 for sign in (-1,1):
  j=sign*2+19
  flank=t[:,j,::2];end=t[:,j+sign*17,::2];r=np.linalg.norm(end-flank,axis=1)
  ph=sign*1.76
  cliff=fade(.49+.38*np.sin(.29*s+ph)+.23*np.sin(.63*s+.52*ph))
  influencia=fade((s-5.)/6.)*fade((s[-1]-s-1.)/8.)
  orilla=19+sign
  # Una zona somera de anchura variable y una cara de erosión más tendida.
  foreshore=fade(.46+.44*np.cos(.24*s-ph)+.22*np.sin(.66*s-2*ph))
  pct=(.535+.097*cliff-.048*foreshore)[:,None]
  canal=t[:,19,::2]
  t[:,orilla,::2]+=influencia[:,None]*(canal+pct*(flank-canal)-t[:,orilla,::2])
  t[:,orilla,1]+=influencia*(1.285+.124*foreshore-t[:,orilla,1])
  h=1.723+.066*cliff+.016*np.sin(s*.81+ph)
  for off in range(2,20):
   k=19+off*sign
   x,y,z=t[:,k,:].T
   d=np.linalg.norm(t[:,k,::2]-flank,axis=1)
   g=suelo1(t[:,k,::2])
   # Espalda abombada y faldón sin borde recto. La dirección del canal se mantiene.
   crown=h+(.056+.112*cliff)*fade(d/(.94+cliff*.35))
   mic=.039*np.sin(x*1.52-z*.7)+.035*np.cos(.85*z+.68*x)+.029*np.sin(.61*z-x*.47)
   crown+=mic*fade(d/.69)
   dist=.93+.21*np.sin(.36*s+ph)+.39*cliff
   feather=np.minimum(np.maximum(2.33,r-.55),5.24+np.sin(.35*s+ph))
   feather=np.clip(feather,1.15,np.maximum(1.15,r-.05))
   alpha=fade((d-np.minimum(dist,feather*.46))/(feather-np.minimum(dist,feather*.46)))
   # Una vez que el suelo asciende por encima de la grava, enterrar la superficie.
   plane=crown*(1-alpha)+np.minimum(g-.121,crown-.045)*alpha
   # Unir al prado sin dejar una cresta paralela al agua. En el intradós
   # corto se llega antes al suelo, en el exterior se extiende la transición.
   labio=1.722+.026*cliff+.009*np.sin(.54*s+ph)
   nueva=labio+(.006+.052*cliff)*fade(d/1.48)+.54*mic*fade(d/.95)
   tramo=np.clip(5.65+1.20*np.cos(.32*s+ph)+.37*np.sin(.53*s+1.25*ph),1.2,np.maximum(1.2,r-.05))
   mezcla=fade((d-.18*cliff)/(tramo-.18*cliff))
   cota=nueva+mezcla*(np.minimum(g-.10,nueva-.022)-nueva)
   plane+=influencia*(cota-plane)
   hold=fade((s-1.22)/3.18)*fade((s[-1]-s)/7.75)
   if off>=5:
    hold=np.maximum(hold,fade((s[-1]-s)/8.)*fade((d-1.88)/2.3))
   if off==19:plane=np.minimum(plane,g-.13)
   t[:,k,1]=y+(plane-y)*hold
 # El primer perfil muere en la poza. La antigua grava quedaba 9.6 cm bajo la lámina.
 for j,top in enumerate((1.748,1.739,1.722,1.705)):
  for k,extra in ((17,0.),(16,.017),(15,.04)):
   t[j,k,1]=max(t[j,k,1],top+extra)
 # Asentar el contacto con el banco de roca de la curva. Nunca elevar el fondo mojado.
 at=t[:,:,::2]
 for xx,zz,r in [(11451.2,6818.8,2.1),(11426.9,6802.8,1.7)]:
  lock=fade((r-np.linalg.norm(at-[xx,zz],axis=2))/.88)
  lock[:,17:22]=0
  t[:,:,1]+=lock*(b[:,:,1]-t[:,:,1])
 fondo_seco(t)
 return s,b,t,f,w
def armar(root):
 poner()
 assert len(data(verde.replace(chr(92),'/')))>100
 s,bank,t,f,w=rectificar()
 out={};preparo(root)
 for ix,i in enumerate(vat):
  m=mR(i);p=ubicR(i)
  a=slice(4*ix,4*ix+5)
  h,g,me,rd=m.lods;recortar(h)
  assert len(rd.points)==205 and np.max(abs((points(h)[:205]-points(rd)[:205])[:,::2]))<.001
  pre=totria(rd,[f for f in rd.faces if 'gravel'in f.texture])+p
  for l in [h,rd]:
   old=points(l)+p
   assert np.max(abs(old[:195]-bank[a].reshape(-1,3)))<.001
   v=t[a].reshape(-1,3)
   for j,pt in enumerate(v):l.points[j].coords=tuple(pt-p)
   for j,pt in enumerate(w[a].reshape(-1,3)):l.points[195+j].coords=tuple(pt+[0,old[195+j,1]-pt[1],0]-p)
   normales(l,[f for f in l.faces if 'gravel'in f.texture])
  post=totria(rd,[f for f in rd.faces if 'gravel'in f.texture])+p
  assert np.min(np.abs(np.cross(post[:,1]-post[:,0],post[:,2]-post[:,0])[:,1]))>.0001
  ajustar_cantos(h,p,pre,post)
  fisico(m,post,p)
  water=totria(h,[f for f in h.faces if 'flowmap'in f.texture])+p
  count=(baseU.plantas if not ix else plantas)(h,p,post,water,i)
  vertices(h,[points(m.lods[1]).min(0),points(m.lods[1]).max(0),points(me).min(0),points(me).max(0)])
  setbounds(h,centro(i))
  out[i]=nmodelo(root,i,m,cauce='Tigoda 105-107',matas=count)
 # La confluencia y su pieza de entrada no cambian.
 i=16828130
 import shutil
 src=D/'vegaU'
 old=read(src/'resultado.json')[str(i)]
 f=Path(old['name']).name
 shutil.copyfile(src/'project/tramos'/f,root/'project/tramos'/f)
 assert sha(root/'project/tramos'/f)==old['sha']
 out[i]=dict(old)
 print('Modelos',len(out),sum(t['matas']for t in out.values()))
 finish(root,out)
if __name__=='__main__':armar(D/sys.argv[1])
