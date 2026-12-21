"""Lecho continuo del recodo. Sin modificar la silueta de las orillas ni la altura del agua."""
from cauce_n import *
PIEDRA=r'dz\water\streambed\data\cp_stream_gravel_co.paa'
SUELO=r'dz\surfaces\data\roadway\gravel_small_ext.paa'
ARENA=r'dayz_baltic_12km_dev\tb\narva_trial\streams\data\riberas51_arena.rvmat'
TALLER='741ba3db588e947dab8f7affb0728a4b241c1ed9437a39ba5e05a17246cbdec4'
def centro(s,r=0.):
 u=np.asarray(s)/np.sqrt(2);v=np.asarray(r)/np.sqrt(2)
 return np.stack((7938.+u+v,6798.+u-v),-1)
def paso(x):
 t=np.clip(x,0.,1.);return t*t*(3-2*t)
def formar(h):
 s,r=np.meshgrid(np.linspace(-12,55,61),np.linspace(-8,10,19))
 # La entrada del recodo llega desde el sur y la salida vuelve hacia el este.
 d=3.7*paso((-s-1)/12)+4.2*paso((s-41)/14)+.51*np.sin(s*.173)
 q=centro(s,r+d)
 y=cota(h,q)
 t=r-.82-.53*np.cos(s*.117-.37)
 m=3.661+.021*np.sin(s*.241+.73)+.0075*np.cos(s*.46-t*.55)+.005*np.sin(s*.25+t*1.72)
 m+=.108*(1.-np.exp(-.044*t*t))
 f=paso((s+11.7+.47*np.sin(t))/11.3)*paso((54.5-s+.43*np.sin(t*.96))/11.4)*paso((r+7.7)/3.)*paso((9.6-r)/3.7)
 m=m*f+np.minimum(y-.185,3.54)*(1.-f)
 pts=np.stack([q[:,:,0],m,q[:,:,1]],-1).reshape(-1,3)
 a=np.arange(s.size).reshape(s.shape);i=a[:-1,:-1].ravel();w=s.shape[1]
 t=np.stack([i,i+1,i+1+w,i+w],-1)
 t[(i%2)>0]=np.roll(t[(i%2)>0],1,axis=1)
 caras=t[:,[[0,1,3],[1,2,3]]].reshape(-1,3)
 # Recortar triángulos enterrados. Control posterior del perímetro y el fondo, incluidas las diagonales.
 under=pts[:,1]-y.ravel()
 sel=under[caras].max(1)>-.153
 idx,orden=np.unique(caras[sel],return_inverse=True)
 p=pts[idx];ix=orden.reshape(-1,3)
 return p,ix
def medir(h,tris,agua=None):
 red=obtn(tris)
 m=sh.coverage_union_all(sh.polygons(tris[:,:,::2]))
 assert m.geom_type=='Polygon' and not len(m.interiors) and m.is_valid
 # Examinar los lados físicos, incluso donde la pendiente del terreno cambia entre dos extremos.
 n=collections.Counter()
 for t in tris:
  for i in range(3):n[tuple(sorted([tuple(t[i]),tuple(t[(i+1)%3])]))]+=1
 assert max(n.values())==2
 lim=np.array([v for v,c in n.items()if c==1])
 f=np.linspace(0,1,49)
 b=(lim[:,0,None,:]+f[None,:,None]*(lim[:,1,None,:]-lim[:,0,None,:])).reshape(-1,3)
 sep=cota(h,b[:,::2])-b[:,1]
 xx,rr=np.meshgrid(np.linspace(-13.,56.,1381),np.linspace(-9,15,481))
 pg=centro(xx,rr)
 t=cota(h,pg);g=np.concatenate([red.top(j,-100.) for j in np.array_split(pg.reshape(-1,2),20)]).reshape(t.shape)
 y=np.maximum(t,g)
 real=g>t
 m=[t,y];s=(xx>=0)&(xx<42.45)
 i=(rr==0.)&s
 stats=dict(triangulos=len(tris),margen=float(sep.min()),agua=float(NIVEL-g.max()),altura=float(np.max(y-t)),
  relieve=[float(np.ptp(a[i])) for a in m],cotas=[[float(a[i].min()),float(a[i].max())] for a in m],
  pendiente=[float(np.max(np.abs(np.diff(a[i])))/.05)for a in m],afloramientos=int(np.sum(real&(y>=NIVEL))),
  expuesta=float(real.sum()*.0025),manchas_mayores=int((np.bincount(ndi.label(real)[0].ravel())[1:]*.0025>.1).sum()))
 if agua is not None:
  w=np.concatenate([agua.top(k,-100.) for k in np.array_split(pg[real],10)])
  stats['fuera']=int(np.sum(abs(w-NIVEL)>.0001))
 print('Lecho',stats,flush=True)
 return stats

def preparar(py,modelo,mat,h):
 # Mismo material ya usado en la poza al sur de la pista, misma textura base y contacto de grava pequeña.
 assert code(contenido(*capas.fuente(ARENA.replace(chr(92),'/'))))=='1d8da1bc08cb785a2684f915886fefadae50d124d31c434e868c046023b2f3d0'
 a=recuperar(R51.with_name('trias.py'),TALLER,('add_mesh','add_prism'),np=np,py3d=py,py=py)
 p,i=formar(h)
 vl,g,mem,rw=modelo.lods
 q=p-mat[3];delta=p[:,::2]-[7955.,6812.]
 uv=delta/[4.8,-4.8];uv1=.5+delta/[76.,-76.]
 assert uv1.min()>.025 and uv1.max()<.975
 a['add_mesh'](vl,q,i,texture=PIEDRA,material=ARENA,uv=uv,uv1=uv1)
 a['add_mesh'](rw,q,i,texture=SUELO,upward_normal=True,uv=uv)
 for j,t in enumerate(q[i]):a['add_prism'](g,t,j+1,depth=1.125)
 assert len(i)==len(g.selections)<4094
 return np.max(np.abs(np.array([pt.coords for l in (vl,g,rw)for pt in l.points],float)),0)+.004
def comparar_grava(t,u):
 assert len(t)==len(u)
 def red(x):
  # Emparejar por centroides y buscar en los tres vértices sin depender del orden del compilador.
  return cKDTree(x.mean(1))
 er,idx=red(u).query(t.mean(1))
 assert np.max(er)<.0001 and len(np.unique(idx))==len(t)
 e=np.linalg.norm(t[:,:,None,:]-u[idx][:,None,:,:],axis=3).min(2)
 assert e.max()<.0001
 return float(e.max())
def revision(geo,tris,mat):
 # Comparar las tapas de todos los prismas físicos con el contacto real del objeto.
 p=np.array([fm.xyz(v) for v in geo.vertices])@mat[:3]+mat[3]
 cara=np.array([f.vertex_indices for f in geo.faces],int)
 assert cara.shape==(8*len(tris),3) and len(geo.named_selections)==len(tris)
 t=p[cara];cr=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 # En el ODOL los triángulos del techo apuntan hacia Y positiva, a diferencia de la fuente MLOD.
 v=t[cr[:,1]>.01];b=t[cr[:,1]<-.01].copy();b[:,:,1]+=1.125
 return [comparar_grava(tris,v),comparar_grava(tris,b)]
def control(h,gravas,geo,mat,control_total=None):
 p,i=formar(h)
 a,b=gravas
 err=[comparar_grava(p[i],a),comparar_grava(p[i],b),comparar_grava(a,b)]+(revision(geo,b,mat)if control_total is None else control_total)
 r=medir(h,a,capas_locales('recodo',True)[0])
 assert r['afloramientos']==r['fuera']==0 and r['margen']>.09 and r['manchas_mayores']==1
 assert r['altura']<.96 and r['agua']>.19 and r['pendiente'][1]<.026 and r['relieve'][1]<.07<.77<r['relieve'][0]
 return dict(**r,errores=err,plantilla=TALLER,grava=ARENA,espesor=1.125)
