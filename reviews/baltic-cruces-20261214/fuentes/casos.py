from geometria import *
from scipy.optimize import minimize
import shapely.ops as ops
from PIL import Image,ImageDraw
def sel(t,x,z,r):
 return ((t[:,:,::2].min(1)<=[x+r,z+r])&(t[:,:,::2].max(1)>=[x-r,z-r])).all(1)
class DB:
 def __init__(self,a,b):self.db=a;self.visible=b
 def local(self,key,x,z,r,ids=False):
  key={'laminas':'vista' if self.visible else 'agua','lechos':'gravaV' if self.visible else 'grava'}.get(key,key)
  t=self.db[key];q=sel(t,x,z,r)
  return (t[q],self.db[key+'id'][q]) if ids else t[q]
raw=dict(np.load(P/'scenes.npz'));dbs=[DB(raw,k)for k in range(2)]
fixed=dict(np.load(P/'limites.npz'))
freeze=np.logical_or.reduce(list(fixed.values()))
casos=m0['uniones']
def blocked(win,mask=freeze,pad=3):
 x,z,r=win
 i,j=where(x,z);s=int(np.ceil(r/6))+3
 sl=np.s_[i-s:i+s+1,j-s:j+s+1]
 u,v=np.nonzero(mask[sl]);X,Z=(j-s+v)*6,12282-(i-s+u)*6
 return sh.union_all(sh.box(X-pad,Z-pad,X+pad,Z+pad))
def river(db,k,g=grid,lim=None,eps=.001):
 w=lim or win[k]
 return wet(db.local('laminas',*w),g,db.local('lechos',*w),w,eps)
def sides(w,k):
 parts=components(w)
 return [min(parts,key=sh.Point(casos[k][key]).distance)for key in ['ini','fin']]
def crop(k,db):return [db.local(tag,*win[k])for tag in ['laminas','lechos']]
def shapearea(t):
 return join(sh.polygons(flat(t)[:,:,::2])) if len(t)else Polygon()
def samples(q,step=.12):
 if q.is_empty:return np.empty((0,2))
 return np.concatenate([sh.get_coordinates(sh.line_interpolate_point(p,np.linspace(0,p.length,int(p.length/step)+2))) for p in sh.get_parts(q)])
def nodes(X,Z):
 u=np.asarray(X)/6;v=2047.-np.asarray(Z)/6
 i=v.astype(int);j=u.astype(int);u=u-j;v=v-i
 a=i*2048+j
 return np.stack((a,a+2049,a+2048,a+1),1),np.stack((1-np.maximum(u,v),np.minimum(u,v),np.maximum(v-u,0),np.maximum(u-v,0)),1)
def maskgrid(k,x0,x1,z0,z1):
 print(k,'X',list(range(x0,x1,6)))
 for z in range(z1,z0-1,-6):
  row=[]
  for x in range(x0,x1,6):
   q=where(x,z)
   label=''.join(c for n,c in zip(['firme','tren','apoyos','isla','nucleo','humedal','reserva','navegable'],'FTAIXHRN')if fixed[n][q])
   row.append(('%03d'%round(grid[q]*100)+label).ljust(5))
  print(z,' '.join(row))
land=sh.union_all([shape(f) for _,f,r in read(P/'islas.json')])
def islandtest(g):
 t=terrain(grid,1428,1158,24)
 xy=sh.get_coordinates(sh.intersection(sh.polygons(t[:,:,::2]),land))
 a,b=suelo(grid,*xy.T),suelo(g,*xy.T)
 print('soporte isla',float((a-b).max()),a.min(),b.min(),xy[(a-b).argmax()])
def baseline():
 for k in ['SU','Z1','LE','SA']:
  print('zona',k,'protecciones',[(n,round(blocked(win[k],m).area))for n,m in fixed.items() if not blocked(win[k],m).is_empty])
  for db in dbs:
   a=river(db,k);s,t=sides(a,k)
   print(db.visible,'separacion',round(s.distance(t),4),'distancias al corte',[round(Point(casos[k][n]).distance(s if n=='ini'else t),3)for n in ('ini','fin')],len(components(a)))
   if k=='Z1':print([list(x.coords)for x in nearest_points(s,t)],'dist',s.distance(land),t.distance(land))
   (P/f'inicial-{k}-{db.visible}.wkb').write_bytes(a.wkb)
 maskgrid('SU',8406,8461,7542,7584);maskgrid('Z1',1416,1441,1140,1170)
 g=grid.copy();g[where(1428,1158)]=2.52;islandtest(g)
 print('isla',land.bounds,land.intersection(sh.box(1422,1152,1434,1158)).simplify(.05).wkt[:480])
 for x in (19400239,16829904,16829905):
  print(model(x),pose(x).round(2).tolist())
 print('listo')
if __name__=='__main__':baseline()
