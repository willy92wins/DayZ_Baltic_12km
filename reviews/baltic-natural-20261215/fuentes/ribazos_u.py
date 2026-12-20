from vega import *
verde=r'dz\plants_bliss\clutter\data\c_grass.rvmat'
def normales(h,car):
 # No mezclar normales de piedras, plantas ni agua por proximidad espacial.
 t=points(h);s=defaultdict(list)
 for f in car:
  a,b,c=t[[v.point_index for v in f.vertices][:3]]
  n=normal(np.cross(b-a,c-a));assert n@n>.99
  for v in f.vertices:
   j=v.normal_index
   if h.resolution>1e12:s[j].append(n if n[1]>0 else -n)
   else:s[j].append(n if n[1]<0 else -n)
 for j,arr in s.items():
  n=normal(np.sum(arr,axis=0));assert n@n>.99
  h.facenormals[j]=tuple(n)
def fisico(m,t,p,dep=.36):
 g=py.LOD();g.resolution=m.lods[1].resolution;g.properties.update(m.lods[1].properties)
 for j,a in enumerate(t):st31.add_prism(g,a-p,j+1,depth=dep)
 m.lods[1]=g
def recortar(h):
 ids=[i for i,f in enumerate(h.faces)if f.texture in (rush,meadow)]
 if ids:
  assert all(f.texture in (rush,meadow)for f in h.faces[min(ids):])
  del h.faces[min(ids):]
 assert not h.selections
 end=max(v.point_index for f in h.faces for v in f.vertices)+1
 del h.points[end:]
 end=max(v.normal_index for f in h.faces for v in f.vertices)+1
 del h.facenormals[end:]
def prado(h,p,pts,seed,amp=.62):
 if not len(pts):return 0
 rng=np.random.default_rng(seed+370);a=len(h.faces)
 matas(h,p,pts,seed,amp=amp)
 for j in range(a,len(h.faces),12):
  dry=rng.random()<.54
  for f in h.faces[j:j+12]:
   f.texture=rush if dry else meadow
   f.material=carrizo if dry else verde
   for v in f.vertices:v.uv_sets[1]=v.uv
 return (len(h.faces)-a)//12
def ajustar_cantos(h,p,pre,post):
 # Cada canto entero se traslada desde su antiguo apoyo hasta la nueva sección.
 stones=[f for f in h.faces if 'stone_tex' in f.texture]
 if not stones:return
 edges=np.vstack([[k.point_index for k in f.vertices]for f in stones])
 import scipy.sparse as sp
 adj=sp.coo_matrix((np.ones(len(edges)*3),(edges.ravel(),np.roll(edges,1,1).ravel())),shape=(len(h.points),)*2)
 _,link=sp.csgraph.connected_components(adj,directed=False)
 arr=points(h)+p;ix=np.unique(edges.ravel())
 gr=[ix[link[ix]==j]for j in np.unique(link[ix])]
 a=np.vstack([arr[k,::2].mean(0) for k in gr])
 dx=post-pre
 drift=np.array([lamina(np.stack((pre[:,:,0],dx[:,:,j],pre[:,:,2]),2),a) for j in (0,2)]).T
 drift[abs(drift)>2]=0
 orig=np.maximum(suelo(G0,*a.T),lamina(pre,a))
 tt=a+drift
 final=np.maximum(suelo1(tt),lamina(post,tt))
 for n,ids in enumerate(gr):
  top=arr[ids,1].max()
  if top<orig[n]-.09 and top<final[n]-.09:continue
  dy=final[n]-orig[n]
  # El zócalo de cada roca debe interceptar la grava incluso en una ladera curva.
  dy=min(dy,final[n]-arr[ids,1].min()-.035)
  for j in ids:h.points[j].coords=tuple(arr[j]+[drift[n,0],dy,drift[n,1]]-p)
def plantas(h,p,t,water,seed,maximo=152):
 rng=np.random.default_rng(seed+719)
 surf=abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1])*.5
 n=int(round(surf.sum()*18))
 q=np.einsum('nk,nkj->nj',rng.dirichlet(np.ones(3),n),t[rng.choice(len(t),n,p=surf/surf.sum())])
 x,y,z=q.T;g=suelo1(q[:,::2]);w=lamina(water,q[:,::2]);dry=y-g
 # Manchas de orilla rotas por lenguas de grava y bancos desnudos.
 a=(np.sin(x*.65-z*.22)+np.cos(x*.29+z*.55)+.65*np.sin(x*.94+z*.81)+.6*np.cos(1.7*x-.76*z))
 b=(.31+.69*fade((a+1.63)/2.93))*fade((y-1.719)/.145)
 b*=fade((dry+.13)/.16)*fade((2.44-y)/.35)
 mask=(w+.032<y)&(rng.random(len(x))<b*.52)&(dry>-.059)
 use=q[mask];use[:,1]=np.maximum(use[:,1],g[mask])
 return prado(h,p,use[:maximo],seed,.58)
def fondo_seco(t):
 # Techo de la pieza de la poza vecina a 1.4492. Hundir la grava bajo
 # el WRP destapaba una lengua independiente al otro lado de la curva.
 x,y,z=t.transpose(2,0,1)
 r=np.hypot((x-11400.52)/2.62,(z-6772.47)/1.81)
 h=1.589+.041*np.sin(.63*x-.81*z)+.039*np.cos(.41*x+.58*z)
 a=fade((1.62-r)/.65)*fade((11404.-x)/1.18)
 t[:,:,1]+=a*np.maximum(h-y,0)
def rectificar():
 s,b,n,f,w,e,env=plan();t=n.copy()
 # Varía la pendiente de entrada y la anchura de la berma en cada lado por separado.
 for sign in (-1,1):
  j=sign*2+19
  flank=t[:,j,::2];end=t[:,j+sign*17,::2];r=np.linalg.norm(end-flank,axis=1)
  ph=sign*1.76
  cliff=fade(.49+.38*np.sin(.29*s+ph)+.23*np.sin(.63*s+.52*ph))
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
  count=plantas(h,p,post,water,i)
  vertices(h,[points(m.lods[1]).min(0),points(m.lods[1]).max(0),points(me).min(0),points(me).max(0)])
  setbounds(h,centro(i))
  out[i]=nmodelo(root,i,m,cauce='Tigoda 105-107',matas=count)
 # El primer abanico del 105 (13 perfiles) enlaza el agua del estanque con la sección de 39.
 i=16828130;m=mR(i);h,g,me,rd=m.lods;p=ubicR(i);recortar(h)
 pre=totria(rd,[f for f in rd.faces if 'gravel'in f.texture])+p
 A=points(rd)[:507].reshape(13,39,3)+p;B=A.copy()
 assert np.max(abs(A[-1]-bank[0]))<.01
 d=np.linalg.norm(A[:,:,::2]-A[:,19,None,::2],axis=2)
 sueloa=suelo1(A[:,:,::2].reshape(-1,2)).reshape(13,39)
 a=fade((d-2.6)/3.3)*fade(np.arange(13)[:,None]/5.)
 B[:,:,1]-=a*np.maximum(0,A[:,:,1]-sueloa+.108)
 fondo_seco(B)
 B[-1]=t[0]
 # Pie de la entrada ceñido a la curva exterior del abanico. No desplazar el eje ni el agua.
 for row,crest in [(9,1.657),(10,1.754),(11,1.754)]:
  B[row,14:18,1]=np.maximum(B[row,14:18,1],crest+np.array([.037,.028,.017,0.]))
  if row>=10:
   B[row,17,::2]=points(rd)[507+2*(row-8),::2]+p[::2]+[-.014,.0054]
 B[10,18,1]=1.57
 for j,v in enumerate(B.reshape(-1,3)):rd.points[j].coords=tuple(v-p)
 post=totria(rd,[f for f in rd.faces if 'gravel'in f.texture])+p
 ajustar_cantos(h,p,pre,post)
 ix={k.point_index for f in h.faces if 'gravel'in f.texture for k in f.vertices}
 v=points(h)+p
 g2=pre.copy();g2[:,:,1]=pre[:,:,1]-post[:,:,1]
 dy=lamina(g2,v[:,::2]);dy[dy< -3]=0
 dy[:507]=(A-B)[:,:,1].ravel()
 mover(h,p,ix,dy,True)
 for j,pt in enumerate(B.reshape(-1,3)):h.points[j].coords=tuple(pt-p)
 normales(h,[f for f in h.faces if 'gravel'in f.texture])
 normales(rd,[f for f in rd.faces if 'gravel'in f.texture])
 fisico(m,post,p)
 w0=totria(h,[f for f in h.faces if 'flowmap'in f.texture])+p
 count=plantas(h,p,post,w0,i,189)
 vertices(h,[points(m.lods[1]).min(0),points(m.lods[1]).max(0),points(me).min(0),points(me).max(0)])
 setbounds(h,centro(i))
 out[i]=nmodelo(root,i,m,cauce='Tigoda 105',matas=count)
 print('Modelos',len(out),sum(t['matas']for t in out.values()))
 finish(root,out)
if __name__=='__main__':armar(D/sys.argv[1])
