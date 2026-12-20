from obrador import *
import sys
# Los controles guían el centro hidráulico, no las aristas exteriores.
cursos={
'Tosna_sur':(range(16831537,16831542),[(10098,8458.9),(10097.9,8465),(10098.3,8469.9),(10101,8472.1),(10103.7,8474.8),(10104,8478),(10104.3,8482),(10105.2,8486.2)],[16822626],1.45,1.52),
'Tosna_norte':(range(16831542,16831545),[(10048,8599.15),(10043.25,8604.6),(10038.6,8609.4),(10037.9,8615),(10038.3,8623.0),(10037.6,8628.1),(10032.1,8634.3),(10026.6,8639.6),(10025.8,8642.4)],[16822583,16822599],1.45,1.47),
'Tigoda':(range(16831516,16831531),[(11261.5,6526.2),(11262,6531.3),(11264.5,6534.1),(11267.6,6536.8),(11268.4,6542.7),(11273.3,6548.6),(11274.25,6554.8),(11274.4,6560.25),(11278,6563.7),(11284.6,6564.2),(11286.15,6568.1),(11285.8,6576.5),(11287.05,6580.7),(11291.45,6582.45),(11293,6585.2),(11294,6590.3)],[16823924,16824012],1.45,1.72),
'Lyuta_oeste':([16831017,16831016,16831015],[(3064,4092.4),(3068.3,4092),(3071.35,4093.6),(3073.3,4096.95),(3076.1,4098.3),(3080.25,4097.5)],[16818683,16818703],7.06,1.8),
'Lyuta_este':([16831014,16831013,16831012,16831011],[(3131.2,4102.7),(3132.1,4106.25),(3134.3,4109.3),(3138.6,4109.86),(3142.7,4110.72),(3144.1,4113.25),(3144,4116.8)],[16818731],6.79,1.6),
'Saba':([16827273],[(5958.3,4493.65),(5961.7,4490.48),(5964.9,4488.33),(5968.8,4488.16),(5972.4,4488.03),(5974.25,4487.14),(5976.27,4486.23),(5977.9,4486.48)],[],2.27,1.72),
'Zhelcha':([16830688],[(1427.9,1142.1),(1428.17,1146.8),(1427.8,1150.62),(1427.9,1154.7)],[],3.012,1.95)}
def caida(x,z):
 return 2.65+.54*(1-fade((z-1145.94+.14*(1427.8-x))/10.74))
def height(n,pts):
 y=cursos[n][3];x,z=pts.T
 if n=='Zhelcha':return caida(x,z)
 if n=='Saba':return y+.21-.038*fade((x-5962)/7)+.096*fade((x-5973)/6)
 if n=='Lyuta_este':return y+.162*fade((z-4112.1)/3.3)
 if n=='Tosna_sur':return y+.206*fade((8465.36-z)/5.)
 return np.full(len(pts),y)
def grad(n,pts):
 if n=='Zhelcha':return np.minimum(3.012,caida(*pts.T))
 if n=='Saba':return 2.27+.144*fade((pts[:,0]-5961.8)/4.3)
 return np.full(len(pts),cursos[n][3])
def curve(n):
 q=np.array(cursos[n][1]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 distances=np.linspace(0,s[-1],int(s[-1]/.078)+1)
 return CubicSpline(s,q,bc_type='natural')(distances)
def prep():
 change(1428,1158,2.18,'Zhelcha')
 for n in cursos:
  if n in ('Zhelcha','Saba'):continue
  # Suavizar las esquinas de las celdas que cortan el eje y el primer metro de la sección.
  xy=curve(n);tree=cKDTree(xy)
  a=np.floor(xy.min(0)/6-1).astype(int);b=np.ceil(xy.max(0)/6+2).astype(int)
  pts=np.array(np.meshgrid(*[np.arange(u,v)*6 for u,v in zip(a,b)])).reshape(2,-1).T
  d,k=tree.query(pts);y=grad(n,pts)
  for q,dd,yy in zip(pts,d,y):
   h=float(G[where(*q)]);m=where(*q)
   if dd>8 or any(M[j][m] for j in ('humedal','reserva','navegable','nucleo','firme','tren','apoyos')):continue
   goal=yy-.38+.048*dd**1.87
   if goal<h-.018:change(*q,max(h-.48,goal),n)
 # Asegurar la sección mojada en los cambios de diagonal sin talar ni descalzar.
 for n in cursos:
  if n in ('Zhelcha','Saba'):continue
  axis=curve(n);right=normal(np.gradient(axis,axis=0))[:,::-1]*[1,-1]
  probes=np.vstack([axis+.325*a*right for a in [-1,0,1]])
  needed=grad(n,probes)-.088
  for turn in range(72):
   diff=suelo1(probes)-needed
   if diff.max()<.002:break
   moves={}
   for t in np.flatnonzero(diff>.001):
    x,z=probes[t];u,v=x/6,2047.-z/6;i,j=int(v),int(u);u-=j;v-=i
    adj=[(i,j,1-max(u,v)),(i+1,j+1,min(u,v)),(i+1,j,max(v-u,0)),(i,j+1,max(u-v,0))]
    ok=[(r,c,w)for r,c,w in adj if w>.013 and all(not M[l][r,c] for l in ('humedal','reserva','navegable','nucleo','firme','tren','apoyos')) and G[r,c]>max(.8,grid[r,c]-1.015)]
    den=sum(w*w for r,c,w in ok)
    for r,c,w in ok:moves[r,c]=max(moves.get((r,c),0),min(.32,w*diff[t]/den))
   if not moves:break
   for (r,c),dy in moves.items():
    change(c*6,(2047-r)*6,max(G[r,c]-dy,.79,grid[r,c]-1.02),n)
def tris(pol):
 a=sh.get_parts(sh.constrained_delaunay_triangles(sh.make_valid(sh.set_precision(pol,.00016))))
 if not len(a):return np.empty((0,3,2))
 return sh.get_coordinates(a).reshape(-1,4,2)[:,:3]
def poly(t):
 a=sh.polygons(t[:,:,::2]);return sh.union_all(a[sh.area(a)>.0000001],grid_size=.00002)
def wetarea(n):
 ids,cp,ponds,level,wide=cursos[n];axis=curve(n)
 a=sh.union_all([LineString(axis).buffer(3.52),*([poly(only('agua',i))for i in ids] if n not in ('Saba','Zhelcha')else[])])
 a=a.buffer(.56).buffer(-.56).simplify(.07)
 if n=='Zhelcha':a=Polygon([(1424.89,1153.20965),(1430.286,1153.56323),(1431.109,1140.99),(1425.71,1140.63)])
 elif n=='Saba':a=LineString(axis).buffer(3.59)
 else:
  pn=sh.union_all([poly(only('vista',i))for i in ponds])
  a=a.difference(pn)
 return a
def t3(xz,y):
 q=xz.reshape(-1,2);return np.c_[q[:,0],y,q[:,1]].reshape(-1,3,3)
def bank(n,points0):
 axis=curve(n);d,k=cKDTree(axis).query(points0);x,z=points0.T
 y=height(n,points0);base=suelo1(points0)
 width=cursos[n][4]+.16*np.sin(x*.71+z*.37)+.19*np.sin(z*.68-x*.48)
 width+=.48*np.exp(-((k-len(axis)*.48)/(len(axis)*.13))**2)
 if n=='Zhelcha':width+=.53*fade((z-1146)/4.3)
 if n=='Saba':width+=.13*np.cos(x*.94)
 r=d/width
 inner=y-.318+.038*np.sin(.76*x+z*.57)+.036*np.sin(z*1.72-x*.44)+.055*r**2
 lip=y+.079+.058*np.cos(x*1.21+z*.66)+.086*np.sin(z*.43-x*.38)
 shape=inner+(lip-inner)*fade((r-.32)/.93)
 shape+=.082*np.maximum(d-width-.47,0)
 # Arroyo fondo ahuecado y blando. La terraza se pierde 6-14 cm dentro de la tierra.
 A=fade((4.58-d)/1.52)*fade((d+.48)/1.28)
 A*=fade(np.minimum(k,len(axis)-1-k)/18.)
 if n=='Zhelcha':A*=fade((1153.39-z)/1.75)
 return np.minimum(np.maximum(shape,base-.12),base+.43)*A+(np.minimum(inner,base-.107))*(1-A)
def surface(n):
 a=wetarea(n)
 x,z,b,d=a.bounds
 # Cortar cada fila en el contorno, no generar tapas que sobresalen de una orilla baja.
 step=.78
 xx,zz=np.meshgrid(np.arange(x-1,b+1,step),np.arange(z-1,d+1,step))
 u=sh.box(xx,zz,xx+step,zz+step).ravel()
 parts=sh.get_parts(sh.intersection(u[sh.intersects(u,a)],a))
 t=sh.get_parts(sh.constrained_delaunay_triangles(sh.set_precision(parts,.00005)))
 xz=sh.get_coordinates(t).reshape(-1,4,2)[:,:3]
 xz=xz[sh.area(t)>2e-6]
 q=xz.reshape(-1,2);x,z=q.T
 vis=height(n,q);levels=grad(n,q)
 if n=='Tosna_sur':levels=vis-.008*fade((8465.36-z)/5.)
 if n=='Lyuta_este':
  vis=np.maximum(vis,6.79+.116*fade((4109.6-z)/4.2))
  levels=vis
 if n=='Saba':levels=levels+.092*fade((x-5973)/6)
 return t3(xz,vis),t3(xz,levels)
def channel(n,root):
 ids=np.array(cursos[n][0]);qs=np.stack([pose(i)[3,::2]for i in ids])
 axis=curve(n);line=cKDTree(axis);tree=cKDTree(qs)
 water,ct=surface(n)
 gmin=axis.min(0)-5.33;gmax=axis.max(0)+5.42
 x,z=np.meshgrid(*[np.arange(b,c,.71)for b,c in zip(gmin,gmax)])
 t=st31.strip_faces(*x.shape)
 xz=np.c_[x.ravel(),z.ravel()]
 dist,ind=line.query(xz[t].mean(1));t=t[(dist<4.88)&(ind>0)&(ind<len(axis)-1)]
 g=np.c_[xz[:,0],bank(n,xz),xz[:,1]][t]
 # No añadir sólidos enterrados. La topografía ya sostiene esas zonas.
 roof=suelo1(g[:,:,::2].reshape(-1,2)).reshape(-1,3)
 use=(g[:,:,1]-roof).max(1)>-.017
 g=g[use|(g[:,:,1].mean(1)>suelo1(g[:,:,::2].mean(1))-.01)]
 if n=='Zhelcha':g=g[g[:,:,2].max(1)<1153.54]
 def part(t):return ids[tree.query(t[:,:,::2].mean(1))[1]]
 wall=part(g);sites=part(water)
 out={}
 for i0 in ids:
  i=int(i0);p=pose(i)[3];m=blank(True);h,geo,mem,road=m.lods
  w=water[sites==i];contact=ct[sites==i];s=g[wall==i];assert len(w)and len(s),(n,i)
  tria(h,s,p,bed,scale=3.97)
  tria(h,w,p,pooltex,poolmat,16.)
  for j,top in enumerate(s):st31.add_prism(geo,top-p,j+1,depth=.48)
  tria(road,s,p,st31.BED_ROAD)
  tria(road,contact,p,st31.WATER_ROAD)
  samples=s.mean(1);pt=samples[:,::2];d0=suelo1(pt)
  samples[:,1]=np.maximum(d0,samples[:,1])
  x,y,z=samples.T;sel=(y>height(n,pt)+.032)&(y<height(n,pt)+.83)
  sel&=(np.sin(x*1.72+z*.44)+np.sin(z*1.17-x*.57)+np.cos(x*.54-z*.61)>.11)
  rng=np.random.default_rng(i);sel&=rng.random(len(sel))<.64
  matas(h,p,samples[sel],i,amp=.392)
  couple(m)
  out[i]=save_model(root,i,m,path=nuevo(i),world_space=True,cauce=n,arbustos=int(sel.sum()))
 yy=height(n,axis)-np.maximum(lamina(g,axis),suelo1(axis))
 wet=lamina(water,axis)>0
 print(n,len(water),len(g),'min',round(yy[wet].min(),3),'seco',int(np.sum((yy<0)&wet)), 'zona',axis[wet&(yy<0)][::15].round(1))
 return out
if __name__=='__main__':
 root=D/sys.argv[1]
 prep();preparo(root);out={}
 for n in cursos:out.update(channel(n,root))
 save(root/'nodos.json',[[int(x),int(z),*row]for (x,z),row in patches.items()])
 finish(root,out)
