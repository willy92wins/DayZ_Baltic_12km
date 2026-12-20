from tLeer import *
from artesano import meadow,face3
U=D/'U'
# Elipses en las zonas secas que todavía dan un brillo demasiado uniforme en T.
# El primer eje de la elipse se mide respecto del este, con giro positivo hacia el norte.
manchas={
 16830680:[(1408.21,1115.69,2.64,3.98,-.10,98,1.08)],
 16830684:[(1421.1,1134.,2.85,4.1,.07,84,1.04)],
 16817686:[(1431.9,1150.62,2.31,3.52,-.18,62,1.035)],
 16827273:[(5966.3,4484.,2.68,3.66,.08,78,1.025)],
 16831520:[(11265.65,6548.27,1.72,.79,-.68,21,.78),(11266.94,6548.8,.85,1.58,.24,13,.83)],
 16826258:[(5879.84,1238.81,5.8,1.52,-.76,67,.998)],
 16826259:[(5886.,1232.7,4.18,1.71,-.739,58,1.025)],
 16819847:[(5891.36,1228.41,2.61,1.53,-.90,39,.986)],
 19399031:[(9134.63,10350.50,3.34,.71,-.94,34,.806)]
}
def ubica(i,h,p):
 k0=destinos[i];d=terreno(k0)
 rng=np.random.default_rng(i+660691)
 old=points(h)+p
 lo=old.min(axis=0);hi=old.max(axis=0)
 road=i>=19000000
 dz,dx=np.gradient(ndi.gaussian_filter(d['techo'],.12/d['step']),d['step'])
 chosen=[]
 for x0,z0,L,R,theta,lim,esc in manchas[i]:
  n=lim*52
  x1,z1=rng.uniform(-1.,1.,(2,n))
  x=x0+x1*L*np.cos(theta)-z1*R*np.sin(theta)
  z=z0+x1*L*np.sin(theta)+z1*R*np.cos(theta)
  at=lambda b:eval2(d,b,x,z)
  top=at(d['techo']);sep=at(d['humedo'])
  root=np.c_[x,top,z]
  gx=at(dx);gz=at(dz)
  good=(sep>.543)&(np.hypot(gx,gz)<.57)
  if road:
   dist=at(d['d'])
   good&=(dist>.849)&(dist<2.83)&(at(d['slab'])<top-.06)
   good&=np.all((root>lo+[.497,.222,.497])&(root<hi-[.497,.515,.497]),axis=1)
  else:
   good&=(top>at(d['w'])+.072)&(top>at(d['u'])+.072)
   if i==16826258:good&=x<=5883.84
   if i==16826259:good&=(x>5883.84)&(x<=5890.)
   if i==16819847:good&=x>5890.
   dist=sep
  # El borde se mezcla con la grava a ambos lados, dejando pequeñas calvas.
  f=.45*np.cos(1.47*x+2.2*z)+.27*np.cos(4.17*x-1.11*z)+.28*np.cos(.66*x-3.21*z)
  g=.52*np.cos(2.51*x+.87*z)+.48*np.cos(2.46*z-3.7*x)
  pos=np.hypot(x1,z1)
  weight=1.-fade((pos+.169*f-.52)/.52)
  priority=weight*(.58+.35*g+.28*f)
  if i==16830680:
   priority+=.52*np.exp(-((z-1114.-.824*(x-1407.))/.51)**2)*weight
  if road or i==16831520:priority+=.47*np.exp(-(3.36*z1)**2)
  ids=np.flatnonzero(good&(weight>.025)&(priority>.163))
  xy=root[ids][:,::2]
  assert len(ids),i
  avail=np.ones(len(xy),bool)
  if chosen:avail&=cKDTree(np.array(chosen)[:,[0,2]]).query(xy)[0]>.219
  tree=cKDTree(xy)
  order=np.argsort(-(priority[ids]+rng.uniform(0.,.83,len(xy))))
  n0=len(chosen)
  for ix in order:
   if not avail[ix]:continue
   j=ids[ix]
   r=rng.uniform(.252,.435)*esc*(.97+.1*g[j])
   chosen.append([x[j],top[j],z[j],gx[j],gz[j],r,sep[j],dist[j]])
   avail[tree.query_ball_point(xy[ix],r*.72+rng.uniform(.038,.142))]=False
   if len(chosen)-n0>=lim:break
 obs=np.array(chosen);pts=obs[:,:3]
 cen=pts[:,::2].mean(0);side=float(np.max(abs(pts[:,::2]-cen))+1.)
 if road:G=sArcenes.banca('COMUNA')[1]
 else:
  ids=set(cerca(*cen,side))|set(reach(*cen,side))
  G=np.vstack([clipped(nuevaT(j)[0],*cen,side)for j in ids])
 actual=np.maximum(alturas(pts[:,0],pts[:,2]),calc(G,pts[:,::2]))
 use=abs(pts[:,1]-actual)<.029
 pts[:,1]=actual
 if road:
  use&=np.all((pts>lo+[.463,.19,.463])&(pts<hi-[.463,.511,.463]),axis=1)
 if not np.any(use):raise ValueError((i,pts.shape))
 obs=obs[use]
 print(i,k0,len(obs),obs.min(0).round(2),obs.max(0).round(2),flush=True)
 return obs
def tallo(i,h,p,pts):
 rng=np.random.default_rng(i+73422)
 uv=[(.002,.395),(.998,.395),(.002,.002),(.998,.002)]
 prev=points(h)
 extreme=[]
 for x,y,z,gx,gz,r,_,_ in pts:
  axis=rng.uniform(-np.pi,np.pi)
  for n in range(3):
   a=axis+n*np.pi/3.+rng.uniform(-.255,.255)
   right=np.array([np.cos(a),0,np.sin(a)])
   ortho=np.cross([0,1,0],right)
   side=right*r*rng.uniform(.713,.995)
   side[1]=np.dot([gx,gz],side[::2])
   base=np.array([x,y-.087,z])-p
   tip=base+np.array([0,(r+.093)*rng.uniform(.87,1.128),0])+ortho*r*rng.uniform(-.213,.213)
   v=[base-side*.71,base+side*.71,tip-side,tip+side]
   extreme.extend(v)
   off=vertices(h,v)
   for tri in [(0,1,2),(1,3,2)]:
    for sgn in (-1,1):
     normal=sgn*.635*ortho+[0,-.772512,0]
     face3(h,off,tri if sgn==1 else tri[::-1],tuple(normal),meadow,uv)
 b=np.asarray(extreme)+p
 d=terreno(destinos[i])
 info=dict(distancia_agua_vertices_m=float(eval2(d,d['humedo'],b[:,0],b[:,2]).min()))
 assert info['distancia_agua_vertices_m']>.075,(i,info)
 if i>=19000000:
  assert np.array_equal(prev.min(0),points(h).min(0))and np.array_equal(prev.max(0),points(h).max(0))
  info['distancia_asfalto_vertices_m']=float(eval2(d,d['d'],b[:,0],b[:,2]).min())
  assert info['distancia_asfalto_vertices_m']>.53
 else:info['centro']=setbounds(h,np.zeros(3)).tolist()
 return info
def armar():
 cambios()
 cat=read(T/'comparado.json')
 for name in (capaN,arena,capa,pesos,editaN.oldmat,editaN.oldmat.replace('.rvmat','_mask.paa')):
  enlace(T/'project'/name,U/'project'/name)
 for i in manchas:
  r=cat[str(i)].copy();src=T/'project/tramos'/Path(s.nombre(i)).name
  assert sha(src)==r['mlod']and r['despues']==sha(T/'native/output'/src.name)
  if (U/f'reglas/{i}.json').exists():continue
  m=s.py.P3D(io.BytesIO(src.read_bytes()))
  p=origen(i);h=m.lods[0]
  pts=ubica(i,h,p)
  f=U/f'plantas/{i}.npy';f.parent.mkdir(exist_ok=True,parents=True)
  if not f.exists():np.save(f,pts)
  assert np.array_equal(pts,np.load(f))
  r.update(tallo(i,h,p,pts))
  r.update(prefinal=r.pop('despues'),fuenteT=r['mlod'],brotes_U=len(pts),hierba=r.get('hierba',0)+len(pts),u_plantas=sha(f),distancia_agua_raices_m=float(pts[:,6].min()))
  s.cerrar(i,m,U,r)
  del h,m
  gc.collect()
if __name__=='__main__':
 if 'cocer'in sys.argv:
  assert set(manchas)==set(int(f.stem)for f in(U/'reglas').glob('*.json'))
  assert sha(U/'project'/pesos)==read(T/'mezcla.json')['mascara']
  if not(U/'native.log').exists():native(U)
 else:armar()
