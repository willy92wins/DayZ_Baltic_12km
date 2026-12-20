from control_s import *
def laminar(h,p,k):return totria(h,[f for f in h.faces if k in f.texture])+p
def cantos(m,p,t,spots,seed,aux=None):
 # Costillas bajas, fracturadas y parcialmente sumergidas. La base sigue el suelo.
 h,g,me,rd=m.lods
 tex=sorted({(f.texture,f.material)for f in mR(OR).lods[0].faces if 'stone_tex' in f.texture})
 rng=np.random.default_rng(seed)
 rocks=[]
 for idx,(cx,cz,a,b,ang,altura)in enumerate(spots):
  ctr=np.array([[cx,cz]])
  w=lamina(t,ctr)[0]
  def bed(q):return np.maximum(suelo1(q),lamina(aux,q))if aux is not None else suelo1(q)
  if w<0:w=bed(ctr)[0]
  n=10;arg=(np.arange(n)+rng.uniform(-.22,.19,n))*2*np.pi/n
  sc=rng.uniform(.85,1.08,n)
  x,z=[(np.abs(f)**.8)*np.sign(f)*sc*rad for f,rad in [(np.cos(arg),a),(np.sin(arg),b)]]
  v=np.c_[x*np.cos(ang)-z*np.sin(ang),x*np.sin(ang)+z*np.cos(ang)]
  head=max(w,bed(ctr)[0])+altura
  slope=rng.uniform(-.11,.12,2)
  pts=[[cx,head,cz]];face=[]
  for k,key in [(.51,.91),(.79,.43),(1.,-.44)]:
   u=v*k
   q=ctr+u
   # Superficie hendida, poco redondeada. La base queda enterrada aun a contracorriente.
   y=head+(key-1.+rng.uniform(-.21,.17,n))*altura+u@slope
   if k==1.:y=np.minimum(bed(q)-.085,y-.082)
   pts.extend(np.c_[q[:,0],y,q[:,1]].tolist())
  for j in range(n):
   u=j+1;v=(j+1)%n+1;face.append([0,u,v])
   for k in (0,n):face.extend([[u+k,u+n+k,v+k],[v+k,u+n+k,v+n+k]])
  pts=np.array(pts);face=np.array(face)
  uv=(pts[:,::2]-p[::2]+rng.uniform(-2,2,2))/1.51
  uv[:,1]-=.52*(pts[:,1]-head)
  st31.add_mesh(h,pts-p,face,*tex[(idx//2+1)%2],uv=uv)
  top=pts[face]
  for tb in top:st31.add_prism(g,tb-p,len(g.selections)+1,depth=.68)
  tria(rd,top,p,st31.BED_ROAD);rocks.append(top)
 return np.vstack(rocks)
def rematar(m,i):
 h,g,me,rd=m.lods
 vertices(h,[points(g).min(0),points(g).max(0),points(me).min(0),points(me).max(0)])
 setbounds(h,centro(i))
def rapido(root):
 i=OR;p=ubicR(i);m=mR(i);h,g,me,rd=m.lods
 v=obR(i)
 borde=poly(v['vista']).boundary
 old=points(h)+p
 at=[f for f in h.faces if 'normalmap1'in f.texture]
 idx=np.unique([u.point_index for f in at for u in f.vertices]);a=old[idx]
 x,y,z=a.T
 # Escalones oblicuos de distinta longitud. El desfase lateral separa los dos brazos.
 d=sh.distance(sh.points(a[:,::2]),borde)
 w=fade(d/1.26)*fade((y-7.22)/.23)*fade((9.44-y)/.28)*fade((7513.2-x)/2.3)*fade((x-7499.3)/2.6)
 eta=y+w*(.139*np.sin((x-7506.4)*.97+.54*(z-6645))+.064*np.sin(.39*x-.73*z)+.039*np.cos(1.43*x+.62*z))
 niveles=[7.,7.24,7.53,7.72,8.08,8.36,8.84,9.12,9.44,9.8]
 altura=[7.,7.24,7.395,7.833,7.931,8.528,8.68,9.211,9.44,9.8]
 delta=(PchipInterpolator(niveles,altura)(np.clip(eta,7.,9.8))-np.clip(eta,7.,9.8))*w
 # En lo somero, no retirar el agua del terreno ni levantar la película en seco.
 prof=y-suelo1(a[:,::2])
 delta*=fade((prof-.02)/.18)
 delta=np.maximum(delta,-.72*np.maximum(prof-.098,0))
 # Los siete vértices repetidos en la costura visual comparten un solo nodo de agua física.
 _,ix,inv=np.unique(a[:,::2],axis=0,return_index=True,return_inverse=True)
 delta=delta[ix[inv.ravel()]]
 assert np.max(abs(delta[d<.0005]),initial=0)<.00001
 for j,dy in zip(idx,delta):h.points[j].coords=tuple(old[j]+[0,dy,0]-p)
 normales(h,at)
 water=[f for f in rd.faces if 'water_ext'in f.texture]
 ids=np.unique([u.point_index for f in water for u in f.vertices])
 ar=points(rd)+p
 dist,k=cKDTree(a[:,::2]).query(ar[ids][:,::2]);assert dist.max()<.0001
 for j,dy in zip(ids,delta[k]):rd.points[j].coords=tuple(ar[j]+[0,dy,0]-p)
 normales(rd,water)
 print('reparto',np.percentile(delta,[0,3,97,100]),int((abs(delta)>.005).sum()),'vertices')
 spots=[(7502.22,6642.87,.91,.39,.43,.235),(7502.84,6643.04,.47,.27,-.28,.116),
 (7503.44,6643.31,.26,.23,.39,.09),(7505.6,6642.83,.72,.345,-.4,.15),
 (7506.16,6642.54,.38,.28,.05,.092),(7507.54,6644.12,1.09,.49,-.53,.276),
 (7507.88,6644.54,.46,.32,-.29,.19),(7508.63,6643.49,.42,.33,.13,.123),
 (7505.27,6645.97,.985,.548,.02,.22),(7505.98,6646.27,.45,.26,-.45,.117),
 (7506.32,6645.99,.23,.19,-.25,.093),(7506.96,6646.62,.29,.2,.3,.06),
 (7509.93,6646.17,.92,.39,-.43,.144),(7510.59,6645.8,.61,.41,-.49,.213),
 (7511.35,6645.78,.27,.15,-.61,.122),(7508.42,6647.31,.45,.28,.05,.091)]
 tv=laminar(h,p,'normalmap1')
 cantos(m,p,tv,spots,116738)
 rematar(m,i)
 preparo(root)
 out=nmodelo(root,i,m,cauce='Oredezh',cantos=len(spots),reperfilados=int((abs(delta)>.005).sum()))
 finish(root,{i:out})
if __name__=='__main__':rapido(D/sys.argv[1])
