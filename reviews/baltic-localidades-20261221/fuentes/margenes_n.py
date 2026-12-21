"""Grava de transición en el Orédezh. Mantener el terreno, los niveles, todas las instancias y las capas anteriores."""
from huerta_n import *
MODELO3='baltic_water_v30/p31_943de50920862755.p3d'
ID3=16820981
P3=np.array([7902.,NIVEL,6744.])
PIN3='42f543f9154b60efa254e895e78c0625c9a1f734573f6e366df67c1241bed045'
ML3='bf5af6e94ee6b6b3f316c577c3fee60a9f456d2a41db56dd4bf70e8007051b36'

# Control en metros desde una referencia local. Signo positivo desplaza la orilla hacia la izquierda del eje.
SUR={
 'tajo':(1,.71,.143,[(102,12.7),(106.1,13.83),(109.08,14.73),(110.75,15.34),(112.78,17.38),(114.25,19.66),(117.15,20.98),(119.24,21.93),(120.78,24.77),(122.,25.5)]),
 'nido':(-1,.89,.138,[(62.,9.85),(65.,10.26),(67.,10.61),(68.52,11.48),(70.18,13.68),(72.65,15.13),(76.53,16.7),(78.0,16.96),(81.34,16.54),(83.63,16.87),(85.62,17.74),(87.62,19.92),(89.,21.)]),
 'olmo':(1,.93,.116,[(63.,1.21),(65.7,2.4),(67.35,4.10),(68.91,5.19),(71.58,4.86),(74.12,5.32),(77.35,6.51),(79.5,7.23),(81.55,8.16),(82.30,8.50)]),
 'vado':(1,.82,.131,[(82.65,8.76),(84.6,10.48),(86.7,11.42),(90.3,11.29),(93.22,10.94),(95.66,12.14),(99.7,12.59),(101.5,12.67)]),
 'sauzal':(-1,.90,.153,[(26.,-8.06),(27.27,-7.51),(28.24,-5.89),(28.96,-4.13),(29.98,-2.90),(31.3,-2.31),(32.84,-1.83),(33.92,-.77),(34.84,.86),(36.4,2.21),(38.62,2.85),(40.71,3.08),(42.7,3.15),(44.46,3.09),(46.09,3.77),(47.32,5.61),(47.64,6.11)]),
 'punta':(1,.74,.15,[(36.38,-5.92),(37.72,-4.08),(38.75,-2.16),(39.38,-1.40),(40.62,-.69),(42.16,-.29),(43.48,-.29)]),
 'sauce':(-1,.98,.15,[(95.8,22.26),(98.4,23.54),(100.4,25.86),(102.14,27.56),(104.87,29.24),(106.55,31.98),(107.61,33.92)])
}
NORTE={
 'cortado':(-1,.7,.167,[(216.,114.91),(216.89,111.24),(216.48,108.44),(214.64,105.69),(213.48,103.39),(213.78,99.84),(214.55,96.93),(215.94,94.84),(218.47,92.88),(220.82,91.23),(222.15,90.82),(223.93,90.91),(226.71,90.6)]),
 'haya':(1,.81,.167,[(199.65,109.8),(201.83,103.95),(204.56,97.98),(205.42,91.59),(206.66,88.36),(208.14,86.16),(211.68,83.8),(215.95,82.48),(220.05,82.25),(222.13,82.55),(225.75,81.29),(227.,80.92)]),
 'carrizo':(1,.72,.135,[(132.55,68.42),(133.07,71.94),(133.30,74.18),(134.93,77.22),(135.97,81.62),(137.85,84.17),(139.56,86.52),(142.89,92.04)]),
 'brezo':(-1,.80,.16,[(120.,71.6),(120.96,73.43),(122.12,77.34),(123.2,79.18),(124.99,81.33),(126.88,85.16),(127.97,91.05),(129.85,94.67),(131.14,97.47),(135.53,102.50),(141.3,108.07),(146.4,113.78),(150.12,117.83),(153.03,120.9)]),
 'salida':(-1,.74,.131,[(163.91,130.75),(167.91,133.7),(172.12,135.37),(175.13,136.68),(179.56,137.43),(182.17,137.18),(184.17,136.67),(188.2,135.39)]),
 'soto':(1,.75,.138,[(165.2,114.96),(169.7,119.28),(173.38,122.97),(177.2,124.38),(180.23,124.77),(184.16,124.01),(187.35,122.82)]),
 'chopo':(1,.82,.16,[(147.68,97.20),(153.15,103.61),(158.98,110.17),(164.87,114.65)])
}

def playa(k,h,red,top):
 from scipy.interpolate import CubicSpline
 signo,ds,pend,ctrl=red[k]
 punto=np.array(ctrl)+[7800.,6700.]
 l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(punto,axis=0),axis=1))]
 f=CubicSpline(l,punto,bc_type='natural')
 s=np.linspace(0,l[-1],1+int(np.ceil(l[-1]/ds)))
 a=f(s);d=f(s,1);e=f(s,2)
 normal=d[:,::-1]*[-signo,signo]/np.linalg.norm(d,axis=1)[:,None]
 cur=np.abs(np.sum(normal*e,axis=1)/(d*d).sum(axis=1))
 prof=np.array([-1.95,-.97,0.,.48,1.29] if k in ('tajo','cortado')else[-1.42,-.65,0.,.48,1.29])
 scale=np.minimum(1.,.78/np.maximum(.01,abs(prof[0])*np.maximum(cur,ndi.gaussian_filter1d(cur,.62))))
 r=prof[None,:]*scale[:,None]
 p=a[:,None,:]+normal[:,None,:]*r[:,:,None]
 xz=p.reshape(-1,2)
 y=top(xz).reshape(r.shape)
 al=NIVEL-r*(pend*(1+.085*np.sin(.61*s[:,None]+.75)))+.008*r*r
 al=np.where(r>0.,np.minimum(al,np.maximum(y-.023,al-.16*r)),al)
 t=np.abs(prof)[None,:]
 fx=np.where(prof[None,:]<0.,fondo.paso((abs(prof[0])+.07-t)/(abs(prof[0])*.585)),fondo.paso((1.65-t)/1.20))
 coef=fx*fondo.paso((s[:,None]+.02)/1.95)*fondo.paso((l[-1]-s[:,None]+.02)/1.95)
 v=np.minimum(y-.14,al-.04)*(1.-coef)+al*coef
 v[0]=y[0]-.135;v[-1]=y[-1]-.135;v[:,0]=y[:,0]-.135;v[:,-1]=y[:,-1]-.135
 pts=np.stack([p[:,:,0],v,p[:,:,1]],axis=-1).reshape(-1,3)
 ix=np.arange(len(pts)).reshape(len(s),len(prof))[:-1,:-1].ravel()
 q=ix[:,None]+[0,len(prof),1+len(prof),1]
 q[(ix%2)>0]=np.roll(q[(ix%2)>0],1,axis=1)
 tri=pts[q[:,[[0,1,3],[1,2,3]]].reshape(-1,3)]
 if signo<0:tri=tri[:,::-1,:]
 sel=(tri[:,:,1]-top(tri[:,:,::2].reshape(-1,2)).reshape(-1,3)).max(1)>-.087
 tri=tri[sel].copy()
 return tri

def area_alta(h,top):
 # Encuentro de dos laderas sobre el terreno nativo. Radio del perfil de grava en metros.
 from scipy.interpolate import CubicSpline,RegularGridInterpolator
 x,z,u,v=(7843.2,6705.6,7852.8,6712.4)
 xs=np.linspace(x,u,241);zs=np.linspace(z,v,171)
 pg=np.stack(np.meshgrid(xs,zs),-1)
 y=top(pg.reshape(-1,2)).reshape(pg.shape[:2])
 # No usar el pico como objetivo del suavizado a ambos lados de la divisoria.
 a=ndi.gaussian_filter(ndi.maximum_filter(y,3),5.0)
 c=CubicSpline([7843.2,7845.,7846.,7847.55,7849.,7850.5,7852.8],[6706.2,6708.,6709.,6710.,6710.,6709.55,6708.6],bc_type='natural')
 t=(pg[:,:,0]-7847.73)/4.33;r=(pg[:,:,1]-c(pg[:,:,0]))/1.93
 d=np.sqrt(t*t+r*r)
 acc=fondo.paso((1.-d)*2.65)
 a=a+(.048+.026*np.exp(-((pg[:,:,0]-7846.46)**2+(pg[:,:,1]-6709.94)**2)/.36))*acc-(1.-acc)*.19
 # Borde enterrado respecto de las tres piezas y del terreno.
 a=np.where(d>1.,np.minimum(a,y-.132),a)
 a=np.where((pg[:,:,1]<6706.0)|(pg[:,:,1]>6712.0),np.minimum(a,y-.166),a)
 fun=RegularGridInterpolator((zs,xs),a)
 X=np.linspace(x,u,25);Z=np.linspace(z,v,18)
 xz=np.stack(np.meshgrid(X,Z),-1)
 yt=fun(xz[:,:,::-1])
 pt=np.stack([xz[:,:,0],yt,xz[:,:,1]],axis=-1).reshape(-1,3)
 iz=np.arange(len(pt)).reshape(len(Z),len(X))[:-1,:-1].ravel()
 j=np.array([0,1,len(X)+1,len(X)])
 quad=iz[:,None]+j
 sel=(iz%2)>0;quad[sel]=np.roll(quad[sel],1,axis=1)
 tri=pt[quad[:,[[0,1,2],[0,2,3]]].reshape(-1,3)]
 dt=tri[:,:,1]-top(tri[:,:,::2].reshape(-1,2)).reshape(-1,3)
 return tri[dt.max(1)>-.094]

def exterior(t):
 ps,inv=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
 i=inv.reshape(-1,3);e=np.sort(np.vstack((i[:,[0,1]],i[:,[1,2]],i[:,[2,0]])),axis=-1)
 a,c=np.unique(e,axis=0,return_counts=True)
 return ps[a[c==1]]
def conjunto():
 # Grava de los tres modelos que coinciden en la huerta, con sus posiciones originales.
 ref=muestras()[2]
 box=sh.box(7824,6684,7870,6713)
 return obtn(ref.t[np.unique(ref.tree.query(box))])
def junto(h,mesh,q):
 return np.maximum(cota(h,q),mesh.top(q,-100.))
def medir_dientes(h,antes,despues):
 # Trece cortes a lo largo de cada arista. Dos muestras separadas 8 mm en el eje normal.
 path='baltic_water_v30/p31_5559b11f3a26ba88.p3d'
 b=contenido(*capas.fuente(path))
 assert code(b)=='661b868a06f197354594b7af17061eb137c7f7c91c90a613e2910aeb08b7f092'
 o,cap=leer(b)
 assert len(cap[2])==len(cap[3])==3550
 a=exterior(cap[2]-P0+[7806.,NIVEL,6684.])
 a=a[(a[:,:,0].mean(1)>7825)&(a[:,:,2].mean(1)>6684)&(a[:,:,1].max(1)>NIVEL-.08)]
 delta=a[:,1,::2]-a[:,0,::2]
 eje=(delta[:,::-1]*[1,-1])/np.linalg.norm(delta,axis=1)[:,None]
 r=.004*eje[:,None,:]
 p=a[:,0,None,::2]+delta[:,None,:]*np.linspace(.025,.975,13)[None,:,None]
 qt=[q.reshape(-1,2)for q in (p+r,p-r)]
 y=[junto(h,antes,q)for q in qt]
 w=[np.maximum(l,despues.top(q,-100.))for q,l in zip(qt,y)]
 def alto(vals):
  hi,lo=vals
  x=abs(hi-lo);x[np.maximum(hi,lo)<NIVEL-.04]=0.
  return x.reshape(len(a),-1).max(1)
 d,e=alto(y),alto(w)
 print('Encuentro seco',int(np.sum(d>.01)),float(d.max()),float(e.max()),flush=True)
 assert d.max()>.17 and np.sum(d>.01)>=18 and e.max()<.005
 return dict(bordes=len(a),secciones=13*len(a),antes=int(np.sum(d>.01)),ahora=int(np.sum(e>.01)),max_antes=float(d.max()),max_ahora=float(e.max()))
def control_cara(k,t,top):
 # A lo largo de los bordes externos la grava ha de quedar enterrada. Comprobar la orientación en planta.
 b=exterior(t)
 p=(b[:,0,None,:]+(b[:,1]-b[:,0])[:,None,:]*np.linspace(0,1,49)[None,:,None]).reshape(-1,3)
 margen=top(p[:,::2])-p[:,1]
 cr=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 deg=np.degrees(np.arctan2(np.linalg.norm(cr[:,::2],axis=1),abs(cr[:,1])))
 g=(t[:,:,1]-top(t[:,:,::2].reshape(-1,2)).reshape(-1,3)).max(1)
 pol=sh.polygons(t[:,:,::2])
 area=float(sh.area(pol).sum())
 assert abs(area-sh.union_all(pol).area)<.00001
 assert margen.min()>.06 and cr[:,1].max()<-.01 and np.max(g)<.28 and deg[g>0].max()<35.,k
 return dict(triangulos=len(t),margen=float(margen.min()),alza_maxima_en_vertices=float(g.max()),pendiente=float(deg[g>0].max()),area=area)
def firma(g):
 return code(np.asarray(g,dtype='<f8').tobytes())
@lru_cache(maxsize=1)
def formas():
 h=terreno_sv()[0]
 viejo=conjunto()
 def planta(q):return junto(h,viejo,q)
 f={'encuentro':area_alta(h,planta)}
 for red in (SUR,NORTE):
  for k in red:f[k]=playa(k,h,red,planta if k in ('sauzal','punta')else lambda q:cota(h,q))
 return f
def obtener(red):
 return np.concatenate([formas()[k]for k in (['encuentro',*SUR]if red is SUR else list(NORTE))])
def add_mesh(py,m,mat,red,prof):
 # Incorporar las caras al modelo local. Reservar un único componente convexo por triángulo.
 api=recuperar(R51.with_name('trias.py'),fondo.TALLER,('add_mesh','add_prism'),np=np,py3d=py,py=py)
 vis,g,mem,rd=m.lods
 inicio=len(g.selections)
 for k in (['encuentro',*SUR]if red is SUR else list(NORTE)):
  a=formas()[k]
  p,idx=np.unique(a.reshape(-1,3),axis=0,return_inverse=True)
  ix=idx.reshape(-1,3);q=p-mat[3]
  # Vetear a tamaño de piedra. El enmascarado se queda dentro de la segunda capa de UV previa.
  centro=(p[:,::2].min(0)+p[:,::2].max(0))*.5
  pt=p[:,::2]-centro
  uv=pt/[4.8,-4.8]+[.22,-.18]
  uv1=pt/[78.,-78.]+[.43,.46]
  assert uv1.min()>.06 and uv1.max()<.80
  api['add_mesh'](vis,q,ix,texture=fondo.PIEDRA,material=fondo.ARENA,uv=uv,uv1=uv1)
  api['add_mesh'](rd,q,ix,texture=fondo.SUELO,upward_normal=True,uv=uv)
  for t in q[ix]:api['add_prism'](g,t,len(g.selections)+1,depth=prof)
 assert len(g.selections)==inicio+len(obtener(red))and len(g.selections)<4094
 return np.max(np.abs(np.array([pt.coords for l in (vis,g,rd)for pt in l.points],float)),0)+.004
def previo():
 b=contenido(*capas.fuente(MODELO3))
 assert code(b)==PIN3
 return b
def matriz():
 from paquete_n import cargar_w
 a=cargar_w('zona02')
 assert code(a.buf)==E0
 for uid,base,nom in [(ID3,P3,MODELO3),(16820890,[7806.,NIVEL,6684.],'baltic_water_v30/p31_5559b11f3a26ba88.p3d')]:
  u,=a.obj[a.obj['ids']==uid]
  assert a.n[u['model']]==nom and np.sum(a.obj['model']==u['model'])==1
  mat=u['matrix'].reshape(4,3).astype(float)
  assert np.array_equal(mat[:3],np.eye(3))and np.array_equal(mat[3],base)
 return np.vstack([np.eye(3),P3])
def modelo(py,root):
 assert sha(CAJA2)==PINCAJA2
 with zipfile.ZipFile(CAJA2)as z:
  assert code(z.read('odol/'+MODELO3))==PIN3
  buf=z.read('mlod/'+MODELO3);assert code(buf)==ML3
 m=py.P3D(io.BytesIO(buf));del buf
 vis,geo,mem,rd=m.lods
 assert len(vis.faces)==3584 and len(rd.faces)==2408 and len(geo.selections)==2368
 ext=add_mesh(py,m,matriz(),SUR,.44)
 assert ext[0]<80. and ext[2]<57. and ext[1]<2.6
 for s in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
  pt=py.Point();pt.coords=tuple(ext*s);vis.points.append(pt)
 for s in [-1,1]:
  pt=py.Point();pt.coords=tuple(ext*s);mem.points.append(pt)
 normales(geo)
 assert len(geo.facenormals)==len(geo.points)<30000
 stream=io.BytesIO();m.write(stream)
 return outdata(root/'project'/MODELO3,stream.getvalue())

def certificar_piezas(t,red,h):
 # Recuperar cada paño de la geometría compilada a partir de sus centroides. Medir los bordes físicos en el terreno.
 trazas={}
 bag=[]
 tree=cKDTree(t.mean(1))
 for k in (['encuentro',*SUR]if red is SUR else list(NORTE)):
  a=formas()[k]
  dd,ii=tree.query(a.mean(1))
  assert len(ii)==len(np.unique(ii))and np.max(dd)<.0001
  b=t[ii];bag.extend(ii.tolist())
  # El ODOL usa orientación opuesta al formato editable.
  step=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])[:,1]
  assert np.all(step>.01)or np.all(step<-.01)
  b=b[:,::-1]if step[0]>0 else b
  hist=conjunto()if k in ('encuentro','sauzal','punta')else None
  top=lambda q:junto(h,hist,q)if hist is not None else cota(h,q)
  datos=control_cara(k,b,top)
  datos.update(error=fondo.comparar_grava(a,b),firma=firma(a))
  x=b[:,:,::2].reshape(-1,2)
  datos['caja']=[*x.min(0).tolist(),*x.max(0).tolist()]
  if k=='encuentro':
   tela=obtn(b)
   datos['cosido']=medir_dientes(h,hist,tela)
   x,z=np.meshgrid(np.linspace(7843.,7853.,401),np.linspace(6705.,6712.5,301))
   q=np.stack([x,z],-1).reshape(-1,2)
   y=top(q);v=tela.top(q,-100.)
   assert not np.any((v>y)&(y<=NIVEL+.085))
   datos.update(superficie=float(np.sum(v>y)*.025**2),relleno=float(np.max(v-y)),margen_seco=float(y[v>y].min()-NIVEL))
  trazas[k]=datos
 assert len(set(bag))==len(bag)==len(t)
 return trazas
def capa3d(t,previo,nuevo):
 # Cotejar todas las caras antiguas, incluidas las briznas, y extraer los triángulos nuevos.
 adicional=cotejar_total(previo,nuevo)
 ahora=np.asarray(list(adicional.elements()))
 assert len(ahora)==len(t)
 return fondo.comparar_grava(ahora,t)
def incorporadas(base,a):
 # cotejar_total ordena vértices al comparar superficies. Para medir normales se recupera el orden real del ODOL.
 dif=cotejar_total(base,a)
 t=obtener(SUR)
 dd,ii=cKDTree(a.mean(1)).query((t-P3+P0).mean(1))
 assert np.max(dd)<.0001 and len(ii)==len(np.unique(ii))==sum(dif.values())
 n=a[ii]
 assert not cotejar_total(np.asarray(list(dif.elements())),n)
 return n-P0+P3
def comprobar(raw):
 ant,(v0,w0,x0,y0)=leer(previo())
 fin,(v1,w1,x1,y1)=leer(raw)
 assert all(len(q)==40 for q in [v0,v1,w0,w1])
 assert np.array_equal(v0,w0)and not cotejar_total(v0,v1)and not cotejar_total(w0,w1)
 assert len(x0)==len(y0)==2368
 assert np.array_equal(fm.xyz(fin.model_info.bounding_center),np.zeros(3))
 vl,geo,mem,rd=fin.lods
 for a,b in zip(ant.lods,fin.lods):
  assert (a.resolution,a.named_properties,set(a.textures))==(b.resolution,b.named_properties,set(b.textures))
  assert sorted(k.material_name for k in a.materials)==sorted(k.material_name for k in b.materials)
 t=obtener(SUR)
 assert len(vl.faces)==3584+len(t)and len(rd.faces)==2408+len(t)
 assert len(geo.named_selections)==2368+len(t)and len(geo.faces)==(2368+len(t))*8
 assert len(mem.vertices)>=2 and not mem.faces
 assert np.allclose(np.array([fm.xyz(p)for p in mem.vertices]).min(0)+np.array([fm.xyz(p)for p in mem.vertices]).max(0),0.,atol=.00002)
 errores=[capa3d(t-P3,poblacion(ant.lods[i]),poblacion(fin.lods[i]))for i in [0,3]]
 v=incorporadas(x0,x1)
 y=incorporadas(y0,y1)
 errores.append(fondo.comparar_grava(v,y))
 techos=np.asarray(list(cotejar_total(poblacion(ant.lods[1]),poblacion(geo)).elements()))+P3
 assert len(techos)==8*len(t)
 # Las caras de cotejar_total están ordenadas. Agrupar por altura individual frente a la superficie y la base.
 plano=abs(np.cross(techos[:,1]-techos[:,0],techos[:,2]-techos[:,0])[:,1])>.01
 unidas=techos[plano]
 errores.append(fondo.comparar_grava(np.concatenate([t,t-[0,.44,0]]),unidas))
 assert max(errores)<.0001
 datos=certificar_piezas(v,SUR,terreno_sv()[0])
 print('Orilla del vivero y huerta',len(v),len(geo.named_selections),errores,flush=True)
 return dict(oid=ID3,modelo=MODELO3,anterior=PIN3,mlod_anterior=ML3,fuente_anterior=PINCAJA2,
  compiled=code(raw),original=[len(o.faces)for o in ant.lods],final=[len(o.faces)for o in fin.lods],
  nuevas=len(t),piezas=datos,errores=errores,puesto=P3.tolist(),pose=[*np.eye(3).tolist(),P3.tolist()])

def recodo(h,gravas,geo,mat):
 # Medir el fondo por separado. Revisar la sección completa de Geometry contra ambas clases de grava.
 p,i=fondo.formar(h)
 a,b=gravas
 destino=p[i]
 def separar(t):
  err,ids=cKDTree(t.mean(1)).query(destino.mean(1))
  assert len(ids)==len(np.unique(ids))==1407 and np.max(err)<.0001
  seleccionar=np.ones(len(t),bool);seleccionar[ids]=False
  return t[ids],t[seleccionar]
 la,orilla=separar(a);lb,contacto=separar(b)
 errores=[fondo.comparar_grava(a,b),fondo.comparar_grava(orilla,contacto)]+fondo.revision(geo,b,mat)
 assert len(a)==1407+len(obtener(NORTE))and max(errores)<.0001
 return fondo.control(h,(la,lb),geo,mat,errores),certificar_piezas(orilla,NORTE,h)
