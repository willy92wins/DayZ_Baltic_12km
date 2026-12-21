from orillas_n import *
import functools
def profundidad_a_contorno(xx,zz,prof):
 # Cada celda del mapa se parte en la misma diagonal NO-SE. Unir las tiras interiores y las caras recortadas en el cero.
 a=prof>0;bit=sum(v.astype('u1')for v in (a[:-1,:-1],a[:-1,1:],a[1:,:-1],a[1:,1:]))
 if not bit.any():return sh.Polygon()
 if (bit==4).all():return sh.box(xx[0],zz[0],xx[-1],zz[-1])
 zt=np.diff(np.pad((bit==4).astype('b'),((0,0),(1,1))),axis=1)
 ix,j=np.where(zt>0);i2,j2=np.where(zt<0);assert np.array_equal(ix,i2)
 geom=[*sh.box(xx[j],zz[ix],xx[j2],zz[ix+1])]
 idx=np.stack(np.nonzero((bit>0)&(bit<4)),1)
 if len(idx):
  pos=idx[:,None,:]+[[0,0],[0,1],[1,1],[1,0]]
  z,x=pos[...,0],pos[...,1];cen=np.stack([xx[x],zz[z],prof[z,x]],2)
  mod=cen[:,[[0,1,3],[3,1,2]]].reshape(-1,3,3)
  for tri in mod:
   vs=[];p=tri[-1]
   for b in tri:
    if (p[2]>0)!=(b[2]>0):vs.append(p[:2]+(b[:2]-p[:2])*p[2]/(p[2]-b[2]))
    if b[2]>0:vs.append(b[:2])
    p=b
   if len(vs)>=3:geom.append(sh.Polygon(vs))
  assert len(geom)
 return sh.union_all(geom,grid_size=.0005).simplify(.07)
def probar():
 x=np.arange(4.);z=np.arange(5.)
 q=np.meshgrid(x,z);qq=np.stack(q,-1)
 assert profundidad_a_contorno(x,z,np.full((5,4),-1.)).is_empty
 assert profundidad_a_contorno(x,z,np.full((5,4),1.)).area==12
 for p,ar in [(q[0]-.75,9),(.25-q[1],.75),(q[0]+q[1]-1,11.5),(1-q[0]-q[1],.5)]:
  c=profundidad_a_contorno(x,z,p);assert c.is_valid and abs(c.area-ar)<.001,(ar,c.area)
def obtn(t):
 sc=recuperar(R17,'e9bf45c5de046e54730b56e128f13997eae2c1e3d831c9c5aa858878f7fcdb35',('cruza','Plano'),np=np,sh=sh)
 return sc['Plano'](t)
def activar_agua(caja):
 t=T/caja;pr=read(t/'wrp.json')
 if pr['alturas']!=code(relieve().tobytes()):
  h=zona_alturas(read(t/'seleccion.json'))
  assert code(h.tobytes())==pr['alturas']
  utilizar(h)
 return encender(caja)
@functools.lru_cache(maxsize=1)
def encender(caja):
 # Consulta pura. Comparar un cauce con su estado anterior no cambia el relieve activo.
 t=T/caja;pr=read(t/'wrp.json')
 with np.load(t/'cotas-hidricas.npz',allow_pickle=False)as f:
  assert str(f['wrp'])==pr['wrp']
  return [obtn(f[k])for k in ('placa','rio','grava')]
def medir_hidrica(pt,md,det=False):
 lake,rio,grava=md
 yy=elev(pt);lag=lake.top(pt,.75);r=rio.top(pt)
 t=np.maximum(yy,grava.top(pt));w=np.maximum(lag,r)
 if det:return np.stack([yy,lag,r,t,w-t],axis=-1)
 return w-t
def cartas(caja,box,k):
 x,y,u,v=box.bounds;paso=min(.42,max(.12,(u-x)/1460.))
 x,u=max(.01,x),min(12281.99,u);y,v=max(.01,y),min(12281.99,v)
 xx=np.linspace(x,u,1+math.ceil((u-x)/paso));zz=np.linspace(y,v,1+math.ceil((v-y)/paso))
 md=activar_agua(caja)
 cont=sh.box(x,y,u,v)
 if not any(len(p.tree.query(cont))for p in md[:2]):
  # El mínimo de la ventana rectilínea supera el nivel del mar incluso en los nodos extremos.
  a,b=math.floor(x/6),math.ceil(u/6)+1;r,s=2047-math.ceil(v/6),2048-math.floor(y/6)
  if relieve()[r:s,a:b].min()>.751:return sh.Polygon()
 pt=np.stack(np.meshgrid(xx,zz),-1).reshape(-1,2)
 prof=np.hstack([medir_hidrica(o,md)for o in np.array_split(pt,1+len(pt)//65000)]).reshape(len(zz),len(xx))
 return profundidad_a_contorno(xx,zz,prof)
def chequeo(caja):
 probar()
 md=activar_agua(caja)
 from trama_n import tomar
 f=T/caja;rg=read(f/'registro.json');result={}
 for k in BLOQUE:
  d=[o for o in rg if o['k']==k and 'salidas'in o]
  pts=[tomar(sh.LineString(v['p']),.35)for o in d for v in o['accesos']]
  if not pts:continue
  pp=np.vstack(pts);res=medir_hidrica(pp,md)
  result[k]=dict(pasos=len(pts),muestras=len(res),profundidad_max=float(res.max()),en_agua=int((res>.01).sum()))
  if res.max()>.01:print(k,result[k],pp[res.argmax()])
 print('Agua',sum(a['pasos']for a in result.values()),sum(a['muestras']for a in result.values()),sum(a['en_agua']for a in result.values()))
 meta=read(f/'accesos.json')['muelle'];pruebas=[]
 for k in ('P01','P22','P26'):
  foco=ca.RIB['puntos'][k];a=np.array([foco['agua'],foco['fin']])
  resp=medir_hidrica(a,md,True)
  print(k,'nivel',foco['nivel'],resp.round(3))
  pruebas.append(dict(k=k,p=a,nivel=foco['nivel'],muestras=resp))
 pp=np.array(meta['tabla'])[:,::2]
 q=medir_hidrica(pp,md,True);print('Muelle',q.round(3))
 assert q[0,-1]<0 and q[1,-1]>.95 and abs(q[1,1]-meta['lamina'])<.002
 assert sum(a['pasos']for a in result.values())==535
 assert sum(a['en_agua']for a in result.values())==0
 save(f/'agua-y-pasos.json',dict(mundo=read(f/'wrp.json')['wrp'],muestras=result,controles=pruebas,muelle=q))
if __name__=='__main__':chequeo(sys.argv[1])
