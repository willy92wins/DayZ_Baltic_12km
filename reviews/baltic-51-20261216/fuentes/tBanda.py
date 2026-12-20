from tTierra import *
from sBTaller import points,brotes
from scipy.spatial import cKDTree
import sArcenes
destinos={16830680:'ZS',16830684:'ZT',16817686:'ZP',16827273:'SB',16826258:'K',16826259:'KR',16819847:'KR',16831519:'TI',16831520:'TI',16831523:'TN',16831538:'TO',19399031:'COMUNA',19399032:'COMUNA'}
def origen(i):
 return (pose(i)[-1]if 'centro_local_compensado'in compS[str(i)] else pos(i))if i>=19000000 else sBLector.real(i)[-1]
def comprueba(i):
 f=entradaT/f'{i}.p3d'
 assert sha(f)==catS['modelos'][str(i)]['fuente']
 return s.py.P3D(io.BytesIO(f.read_bytes()))
def sembrar(i,h,p):
 k=destinos[i];d=terreno(k)
 rng=np.random.default_rng(i+441601)
 x0,z0,L,R=sitios[k]
 n=round(L*R*175)
 x=rng.uniform(-L,L,n)+x0;z=rng.uniform(-R,R,n)+z0
 at=lambda b:eval2(d,b,x,z)
 top=at(d['techo']);sep=at(d['humedo'])
 a=at(d['piezas']);t=at(d['t'])
 step=d['step']
 dry=np.abs(a-t)
 dry=np.where((a<-65.)&(at(edt(d['piezas']<d['t'])*step)<.62),.09,dry)
 lin=at((edt(d['piezas']>d['t'])-edt(d['piezas']<=d['t']))*step)
 fx=.338*np.cos(.79*x-1.6*z)+.27*np.cos(1.81*x+.71*z)+.21*np.sin(2.35*x-2.27*z)+.182*np.cos(3.21*x+.32*z)
 fy=.35*np.sin(1.22*x-1.11*z)+.27*np.cos(2.51*x-.83*z)+.36*np.sin(.52*x+2.67*z)
 root=np.c_[x,top,z]
 old=points(h)+p
 lo=old.min(axis=0);hi=old.max(axis=0)
 ntex=[v.point_index for f in h.faces if 'grass'in f.texture.lower()for v in f.vertices]
 weight=1.-fade((np.hypot((x-x0)/L,(z-z0)/R)-.56)/.44)
 if i>=19000000:
  vec=at(d['d'])
  # El pie de la cuneta se separa de la calzada. Los dos extremos del empalme
  # conservan el volumen original, incluidos el arcén, la calzada y sus apoyos.
  q=(vec>.807)&(vec<3.12)&(sep>.631)&(at(d['slab'])<top-.06)
  band=1.-fade((np.abs(lin)-.211-.078*fy)/.765)
  q&=np.all((root>lo+[.394,.169,.394])&(root<hi-[.394,.51,.394]),axis=1)
  q&=(x>9131.25)&(x<9137.33)&(z>10346.4)&(z<10355.7)
  bias=(.645+.464*band)*(fx+.835*fy+.563+.46*band)
  mind=.163
 else:
  vec=sep
  guard=defend(x0,z0,max(L,R)+2.)
  q=(sep>.523)&(top>at(d['w'])+.067)&(top>at(d['u'])+.067)
  if not guard.is_empty:q&=~sh.intersects_xy(guard.buffer(.29),x,z)
  q&=(at(np.hypot(*np.gradient(d['techo'],step)))<.405)
  band=1.-fade((abs(lin)-.152-.025*fy)/.73)
  a0=1.-fade((sep-1.637-.42*fy)/2.114)
  q&=(band>.025)|(a0>.102)
  q&=np.all((root[:,::2]>lo[::2]-.87)&(root[:,::2]<hi[::2]+.87),axis=1)
  # Manchas de cubierta agrupadas. Reservar grava visible y las vistas del cauce.
  preference=band*.93+a0*.52
  bias=(fx+.782*fy+.266+.441*preference)*preference*weight
  if k=='KR' and i==16819847:q&=x>5890.
  if k=='KR' and i!=16819847:q&=x<=5890.
  if k=='K':q&=x<5883.84
  if k=='TI':
   q&=(z>6546.84)if i==16831520 else (z<=6546.84)
  mind=.181
 if ntex:
  q&=cKDTree(old[ntex][:,::2]).query(root[:,::2])[0]>.154
 choose=np.flatnonzero(q&(bias>.226))
 clearm=np.zeros(len(q),bool)
 done=[]
 cxy=root[choose][:,::2]
 if len(choose):
  sequence=np.argsort(-(bias[choose]+rng.uniform(0.,.61,len(choose))))
  lim={16830680:63,16830684:59,16817686:53,16827273:81,16826258:169,16826259:112,16819847:69,16831519:71,16831520:91,16831523:114,16831538:109,19399031:78,19399032:116}[i]
  tree=cKDTree(cxy)
  for n in sequence:
   j=choose[n]
   if clearm[j]:continue
   done.append(j)
   clearm[choose[tree.query_ball_point(cxy[n],mind+rng.uniform(.016,.143))]]=True
   if len(done)>=lim:break
 if not len(done):return dict(cantidad=0)
 pts=root[done]
 # Eliminar errores de muestreo en el borde de una pieza asegurando la
 # posición contra las caras exactas de la superficie y el terreno nativo.
 cen=pts[:,::2].mean(0);side=float(np.max(abs(pts[:,::2]-cen))+1.)
 if i>=19000000:
  G=sArcenes.banca('COMUNA')[1]
 else:
  v=set(cerca(*cen,side))|set(reach(*cen,side))
  G=np.vstack([clipped(proyecto(j)[0],*cen,side)for j in v])
 actual=np.maximum(alturas(pts[:,0],pts[:,2]),calc(G,pts[:,::2]))
 good=abs(pts[:,1]-actual)<.027
 pts[:,1]=actual
 if i>=19000000:
  good&=np.all((pts>lo+[.39,.159,.39])&(pts<hi-[.39,.50,.39]),axis=1)
 pts=pts[good]
 if not len(pts):return dict(cantidad=0)
 num=int(brotes(h,p,pts,i+25515))
 assert num==len(pts)
 if i>=19000000:
  assert np.max(abs((points(h)+p).min(0)-lo))<.0000001 and np.max(abs((points(h)+p).max(0)-hi))<.0000001
 path=T/f'plantas/{i}.npy';path.parent.mkdir(exist_ok=True,parents=True)
 if not path.is_file():np.save(path,pts)
 assert np.array_equal(np.load(path),pts)
 return dict(cantidad=num,separacion_min_m=float(vec[done][good].min()),referencia='asfalto'if i>=19000000 else 'agua',huella=sha(path),separacion_al_agua_m=float(sep[done][good].min()))
def preparar():
 cambios()
 rec={}
 for i in actores:
  m=comprueba(i);p=origen(i);h=m.lods[0]
  r=sembrar(i,h,p)
  rec[str(i)]=r
  print(i,r['cantidad'],round(r.get('separacion_min_m',0),2),flush=True)
  del m,h
 save(T/'brotes.json',rec)
if __name__=='__main__':preparar()
