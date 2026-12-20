from saba_obra import *
from scipy.spatial import ConvexHull
import subprocess as sp
from boca_revision import costa
mat=world+'/streams/data/sababrava.rvmat'
mask=world+'/streams/data/sababrava_mask.paa'
def viejo():
 a=D/'saba2'
 with np.load(a/'salida.npz')as f:return [np.load(C/'hu.npy'),f['vista'],f['gravaV']]
def agua_viva(t,w,r):
 # Partir cada triángulo nuevo por las medianas para conservar la unión con la lámina anterior.
 x=superficie();a,b,c=x.transpose(1,0,2);d=(a+b)*.5;e=(b+c)*.5;f=(a+c)*.5
 tris=np.vstack([np.stack(qq,1)for qq in [(a,d,f),(d,b,e),(f,e,c),(d,e,f)]])
 p,k=np.unique(tris.reshape(-1,3),axis=0,return_inverse=True)
 q=p[:,::2];s,n=sn(q);j=n-curva(s)
 u=np.minimum(1.,np.maximum(0.,(p[:,1]-.54)/.7))
 h=suelo(q,t);g=np.maximum(Plano(r).top(q),h);prof=p[:,1]-g
 # Variación de fase a lo largo del cauce. En las zonas someras queda exactamente la lámina anterior.
 t0=s+.54*np.sin(.92*n+.36*s)+.33*np.sin(.39*s-1.6*n)+.19*j
 wave=.045*np.sin(1.34*t0+.85)+.017*np.cos(2.07*t0-1.04*n)
 delta=-.042*np.tanh((s-12.65)*1.3)+wave
 delta*=mix(s,4.,7.5)*(1.-mix(s,15.,18.5))*mix(prof,.14,.38)*(1.-mix(abs(j),1.6,2.85))
 delta=np.maximum(delta,np.minimum(0.,.315-prof))
 p[:,1]+=delta
 assert np.max(abs(delta))<.108
 return p[k.reshape(-1,3)]
def cantos(t,lamina,ter):
 # Conjuntos bajos a ambas márgenes, en coordenadas longitudinal y transversal locales.
 nucleos=[
 (4.72,-3.65,.73,.45,.44,.17),(4.36,-4.23,.37,.31,-.26,.078),
 (5.45,-3.31,.45,.34,-.6,.083),(6.37,-3.6,.52,.33,.13,.115),
 (7.02,-4.04,.77,.45,-.54,.18),(7.81,-3.81,.38,.26,.45,.086),
 (8.57,-3.26,.85,.67,.27,.249),(9.42,-2.61,.80,.52,.52,.136),(8.58,-2.62,.39,.33,.72,.096),
 (9.777,-3.06,.54,.39,-.39,.14),(10.69,-2.19,.40,.26,-.46,.06),
 (11.57,-2.74,.64,.48,-.80,.154),(12.47,-2.61,.96,.78,.85,.245),
 (12.95,-1.92,.55,.44,.15,.126),(13.75,-1.75,.56,.27,-.82,.079),
 (13.45,-2.93,1.05,.60,.21,.23),(14.6,-2.74,.69,.52,.46,.085),
 (14.26,-3.49,.46,.37,-.3,.17),(15.29,-3.38,.54,.47,.12,.143),
 (16.15,-3.18,.44,.28,.84,.110),(17.96,-2.38,.62,.34,.45,.112),
 (2.1,3.8,.52,.37,.4,.136),(5.76,2.47,.72,.44,.89,.120),
 (6.28,3.08,.54,.29,.88,.084),(7.72,2.39,.51,.31,-.43,.123),
 (8.05,3.02,.80,.48,-.37,.273),(8.79,2.11,.84,.49,-.13,.185),
 (9.43,2.48,.46,.33,.27,.063),(10.84,2.97,.94,.46,.19,.207),
 (11.51,2.49,.55,.34,.75,.112),(12.08,3.28,.94,.55,-.25,.182),
 (12.56,2.37,1.04,.61,.18,.229),(12.44,1.88,.42,.26,-.6,.104),
 (13.31,2.81,.93,.43,.84,.142),(13.64,3.50,.65,.44,-.13,.133),
 (14.31,2.05,.56,.41,.42,.045),(14.99,2.37,.45,.35,-.3,.071),(15.84,3.09,.75,.38,.47,.116),
 (16.38,3.42,.51,.34,.34,.157),(18.93,4.35,.67,.4,.91,.162),
 (19.87,4.78,.57,.31,.17,.086),(19.92,4.19,.46,.24,-.65,.086),
 (22.81,.77,.51,.3,-.56,.129)]
 rng=np.random.default_rng(6768)
 gd=Plano(ter);w=Plano(lamina)
 def bed(q):return np.maximum(gd.top(q),suelo(q,t))
 def base(q):return np.maximum(w.top(q,.762),bed(q))
 rocks=[]
 for j,(s,d,a,b,theta,alto) in enumerate(nucleos):
  n=8+j%3
  centro=inv(s,d);eta=base(centro[None,:])[0]
  pts=[];h=eta+alto
  slope=rng.uniform(-.079,.079,2)
  for di,sc,ca in [(1.056,0.,0.),(.707,.38,.22),(.48,.91,-.21),(.16,.97,.18)]:
   ar=(np.arange(n)+rng.uniform(-.167,.17,n)+ca)*2.*math.pi/n;rad=di*rng.uniform(.963 if di>1 else .882,1.045,n)
   xx=np.sign(np.cos(ar))*abs(np.cos(ar))**.81*rad*a
   yy=np.sign(np.sin(ar))*abs(np.sin(ar))**.81*rad*b
   xz=inv(s+xx*np.cos(theta)-yy*np.sin(theta),d+xx*np.sin(theta)+yy*np.cos(theta))
   ht=eta+(sc+rng.uniform(-.185,.08,n))*alto+(xz-centro)@slope
   if di>1.:ht=np.minimum(ht-.13,bed(xz).min()-.122-rng.uniform(0.,.063,n))
   elif di>.69:ht=np.minimum(ht,eta-.06+.08*rng.normal(0.,.32,n))
   pts.append(np.c_[xz[:,0],ht,xz[:,1]])
  pts=np.vstack(pts)
  hull=ConvexHull(pts);ar=hull.simplices
  assert hull.volume>.003
  # Cada roca es un único volumen cerrado. La colisión no necesita un prisma independiente por triángulo.
  ip=np.unique(ar);t0=pts[ip];ix=np.searchsorted(ip,ar)
  p=t0[ix];norm=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);outward=np.sum(norm*hull.equations[:,:3],1)>0
  ix[outward]=ix[outward,::-1]
  pos=hull.equations[:,1]>.0001
  assert min(np.linalg.norm(norm,axis=1))>1.e-7
  # Los puntos del contorno se entierran. El agua y el eje libre se contrastan por separado.
  idx=ix[pos];f=np.vstack([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]]);q,k=np.unique(np.sort(f,axis=1),axis=0,return_counts=True)
  z=t0[np.unique(q[k==1])]
  borde=t0[q[k==1]]
  arco=(borde[:,0,None,:]+np.linspace(0,1,16)[None,:,None]*(borde[:,1]-borde[:,0])[:,None,:]).reshape(-1,3)
  encaje=np.max(arco[:,1]-bed(arco[:,::2]))
  rocks.append((t0,ix,pos,float(hull.volume),encaje))
 return rocks
def estudiar(t,z,r,rocks):
 rocas=np.vstack([p[ix[pos]]for p,ix,pos,vol,enc in rocks])
 piedra=Plano(rocas);playa=Plano(r);wat=Plano(z)
 s=np.arange(-21,32,.05);eje=inv(s,curva(s))
 d=wat.top(eje,.65);cuna=np.maximum(playa.top(eje),suelo(eje,t))
 assert (d-cuna).min()>.30 and abs(np.diff(d)).max()<.023
 def malla(step=.047):
  u=np.arange(3.,21.001,step);v=np.arange(-5.,5.+.001,step)
  s,x=np.meshgrid(u,v);n=curva(s)+x;q=inv(s,n).reshape(-1,2)
  b0=np.maximum(playa.top(q),suelo(q,t));a=wat.top(q);roca=piedra.top(q)
  return q,x,s,a,b0,roca
 q,x,longi,a,b0,roca=malla();datos=[]
 for nivel_real in [.55,.65,.75,.85,.95]:
  d=np.maximum(a,nivel_real)-np.maximum(b0,roca);d=d.reshape(x.shape)
  negativo=x<0
  franco=np.min(np.where((d<.207)&negativo,-x,99.),axis=0)+np.min(np.where((d<.207)&~negativo,x,99.),axis=0)-.094
  a0=a.reshape(x.shape);fila=np.abs(a0-nivel_real).argmin(1)
  dist0=np.max(roca-b0)
  datos.append(dict(cota=nivel_real,paso_min=franco.min(),prof_min=d[abs(x)<1.02].min(),margen_min=x[((roca>b0).reshape(x.shape))&~negativo].min(),fondo=dist0))
 print('agua',len(z),'rocas',len(rocks),len(rocas),'paso',min(v['paso_min']for v in datos),'prof',min(v['prof_min']for v in datos),'apoyos max',max(x[-1]for x in rocks),flush=True)
 return datos
def peso(root,t,lamina,r,banco=False):
 # Mezcla de arena y grava húmeda con la cubierta real del suelo vecino en el contorno. Imagen propia, ninguna tesela del atlas previo cambia.
 W0=512;w=64.;st=w/W0
 x=4803.+(np.arange(W0)+.5-W0/2)*st;z=5379.-(np.arange(W0)+.5-W0/2)*st
 xx,zz=np.meshgrid(x,z);q=np.c_[xx.ravel(),zz.ravel()]
 def medir(p):return np.hstack([p.top(z)for z in np.array_split(q,6)]).reshape(xx.shape)
 bed=medir(Plano(r));wat=medir(Plano(lamina))
 water=np.maximum(wat,.76);ground=suelo(q,t).reshape(xx.shape)
 ht=np.maximum(bed,ground);expuesto=bed>ground-.01;mojado=ht<water
 dist=(ndi.distance_transform_edt(~mojado)-ndi.distance_transform_edt(mojado))*st
 lim=(ndi.distance_transform_edt(expuesto)-ndi.distance_transform_edt(~expuesto))*st
 # Cargar sólo los dos centros de la capa de tierra ya terminada.
 cells=np.zeros((W0,W0,3),'f')
 a=np.memmap(D/'piel3/m0.dxt','B','r',shape=(3072,3072,16))
 for j in (17,18):
  roi=((12288-zz)//384)==j
  b=np.array(dds(a[96*j:96*(j+1),12*96:13*96].tobytes(),384,384,0xff05))
  cells[roi]=b[np.floor(12288-zz[roi]).astype(int)%384,np.floor(xx[roi]).astype(int)%384,:3]/255.
 bosque=ndi.gaussian_filter(cells[:,:,0],2.65)
 herb=ndi.gaussian_filter(cells[:,:,1:].sum(2),2.65)
 m=.45*np.sin(1.45*xx+.52*zz)+.33*np.cos(1.81*zz-.49*xx)+.22*np.sin(3.21*xx+2.7*zz)
 b=.46*np.cos(.91*xx-1.6*zz)+.29*np.cos(2.61*xx+1.31*zz)+.25*np.sin(5.42*xx-4.52*zz)
 y=.48*np.cos(.46*xx-.19*zz)+.32*np.sin(.31*zz+.75*xx)+.2*np.sin(1.4*xx+1.55*zz)
 borde=np.maximum(1.-mix(lim,.04,1.12+.24*b),1.-mix(bed-ground,.012,.2))
 seco=mix(dist+.14*m,.015,1.41);alto=mix(dist+.22*m-.27*y,.06,2.35)
 punta=mix(dist,-.24,.49)*borde
 arbol=seco*(.17+.77*alto)*(.16+.48*bosque+.072*y+.082*m)
 hoja=seco*(.19+.81*alto)*(.08+.45*herb-.055*b-.04*m)
 arbol=arbol*(1.-punta)+punta*(.9*bosque+.026)
 hoja=hoja*(1.-punta)+punta*(.86*herb+.024)
 piedra=(.73+.081*b+.06*y)*(1.-mix(dist-.25*m-.17*y,-.28,1.15))+.11*(1.-alto)
 piedra=(1.-punta)*piedra+punta*.63*(1.-np.minimum(1.,bosque+herb))
 if banco:
  # En la franja junto al agua domina la arena lavada con lentes discontinuas de grava húmeda.
  mancha=np.clip(.55+.55*y+.52*m+.31*b,0.,1.)
  linde=1.-mix(dist-.13*m-.19*y,-.07,1.66)
  piedra=(.47+.31*mancha-.069*b)*(linde*.93+.077) * (1.-.55*punta)+.38*punta*(1-np.minimum(1.,bosque+herb))
  seco=mix(dist-.21*b+.11*m,.22,1.62)
  arbol=arbol*(.23+.6*seco)+.054*mancha*seco
  hoja=hoja*(.64+.24*seco)+.092*(1.-mancha)*seco
 rgb=ndi.gaussian_filter(np.maximum(0.,np.stack([piedra,arbol,hoja],-1)),(.84,.84,0.))
 rgb/=np.maximum(1.,rgb.sum(-1,keepdims=True));im=np.uint8(np.rint(rgb*255.))
 bf=io.BytesIO();Image.fromarray(im).save(bf,format='PNG');png=put(root/'pesos'/Path(mask).with_suffix('.png').name,bf.getvalue())
 f=root/'project'/mask;f.parent.mkdir(exist_ok=True,parents=True)
 exe=ff.cc.BINARIZE.parents[1]/'ImageToPAA/ImageToPAA.exe'
 assert sha(exe)=='0b786037fc708931bcc85088ba69648bcf57463bcf3b1d3a21a35f29b9c2344a'
 if not f.exists():
  cp=sp.run([str(exe),str(png),str(f)],capture_output=True,timeout=60,creationflags=sp.CREATE_NO_WINDOW,cwd=root)
  assert cp.returncode==0 and f.is_file()and f.stat().st_size>0
 dec=principal(f.read_bytes())[:,:,:3]
 diff=abs(dec.astype(float)-im)/255.;assert dec.shape==im.shape and diff.mean()<.025 and np.percentile(diff,99)<.135
 data=recurso(world+'/streams/data/riberas51_arena.rvmat');ref=data.decode('ascii')
 assert ref.count('riberas51_mask')==1
 tx=ref.replace('riberas51_mask','sababrava_mask')
 deps=re.findall(r'texture="(dz\\[^"]+)"',tx)
 assert len(deps)==8 and mask.replace('/','\\')in tx
 pm=put(root/'project'/mat,tx.encode('ascii'))
 nota=dict(origen=code(data),archivos={mat:sha(pm),mask:sha(f)},png=sha(png),herramienta=sha(exe),tamano=W0,campo_m=w,recursos={s:sha(ff.P/s)for s in deps},error_medio=float(diff.mean()),p99=float(np.percentile(diff,99)))
 save(root/'mezcla.json',nota);return nota
def estudio(root):
 t,w,r=viejo();z=np.vstack([prim()[0],agua_viva(t,w,r)]);rocks=cantos(t,z,r)
 v=estudiar(t,z,r,rocks)
 print('control',v[0],flush=True)
 print('a enterrar',[(j,round(q[-1],3))for j,q in enumerate(rocks)if q[-1]>-.03],flush=True)
 if root:print(peso(root,t,z,r)['p99'])
if __name__=='__main__':estudio(D/sys.argv[1]if len(sys.argv)>1 else None)
