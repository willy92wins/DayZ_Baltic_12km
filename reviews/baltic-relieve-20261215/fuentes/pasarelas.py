from obrador import *
import sys
def caballetes(root):
 i=16833337
 m=blank()
 # Coordenadas locales de los pies reales del tablero elegido. No hay un segundo camino a media altura.
 upper=tri(obj(16833336).lods[0],pose(16833336)).reshape(-1,3)
 parts=(upper[upper[:,1]<5.13]-pose(i)[3])@pose(i)[:3].T
 top=parts[:,1].min()
 assert 2.3<top<2.6
 stations=np.array([-12.2,-8.6,-4.65,-.3,4.1,8.85,12.12])
 xs=[];edges=[]
 for x in stations:
  col=parts[abs(parts[:,0]-x)<.63]
  assert len(col)
  mid=(col[:,0].max()+col[:,0].min())*.5;xs.append(mid)
  edges.append([float(np.median(col[col[:,2]*sign>0,2]))for sign in [-1,1]])
  z0,z1=edges[-1];assert z0< -3 and z1>3
  for h in m.lods[:2]:
   beam(h,[mid,top-.108,z0-.31],[mid,top-.108,z1+.31],.53,.31)
   for z in [z0,z1]:
    a=np.array([mid,0,z])@pose(i)[:3]+pose(i)[3]
    bottom=min(-2.66,float(suelo1(a[None,::2])[0]-pose(i)[3,1]-.34))
    beam(h,[mid,bottom,z],[mid,top-.19,z],.41,.4)
    if h is m.lods[0]:
     for y in [top-.43,-.23,-.33]:beam(h,[mid,y,z-.215],[mid,y,z+.215],.44,.079,rust)
    beam(h,[mid,top-1.10,z],[mid,top-.23,.56*z],.176,.176)
 for j,(x,b)in enumerate(pairwise(xs)):
  for k in (0,1):
   q,z=edges[j][k],edges[j+1][k]
   for h in m.lods[:2]:
    beam(h,[x,top-.38,q],[b,top-.38,z],.255,.258)
    side=.103*(-1 if k==0 else 1)
    beam(h,[x,-1.24,q+side],[b,top-.50,z+side],.18,.19)
    beam(h,[x,top-.50,q-side],[b,-1.24,z-side],.18,.19)
 couple(m);m.lods.pop()
 return save_model(root,i,m,path=nuevo(i),vanos=len(xs)-1,conjunto='A120',cota_cabeza=float(top+pose(i)[3,1]+.047),pilares=2*len(xs),apoyos=xs)
def road_source(i):
 if i in nref:return ml(i)
 if i in [19399094,19399104]:
  if i==19399094:f=Path(os.environ['BALTIC_H'])/'cruces-015/rama41/tigoda_77_79_002.p3d'
  else:f=D/'pliussa_25_001.p3d'
 else:
  f=V/'lot03/project'/model(i)
  assert sha(V/'lot03/native/output'/f.name)==code(raw(i)),f.name
 m=py.P3D(io.BytesIO(f.read_bytes()))
 assert [len(h.faces)for h in m.lods]==[len(l.faces)for l in odol(i).lods],i
 return m
def tune(root,i):
 m=road_source(i);h=m.lods[0]
 p=origen(i);g=points(h)+p
 count=[0,0];sides=[]
 spans=defaultdict(list)
 for f in h.faces:
  if 'concrete_panel' not in f.texture:continue
  t=g[[q.point_index for q in f.vertices]]
  n=normal(np.cross(*(t[1:3]-t[0])))
  if abs(n[1])<.55:
   count[0]+=1
   axis=np.array([n[2],-n[0]])
   f.texture=concrete
   uv=np.c_[(t[:,::2]-p[::2])@axis,-(t[:,1]-p[1])]/3.7
   if i in range(19399025,19399037):
    u=np.unique(t[:,::2],axis=0)
    if len(u)==2:spans[tuple(u.ravel())].extend(t.tolist())
  else:
   count[1]+=1
   f.texture=dark if n[1]<0 else concrete
   s=4.73 if i<19400000 else 2.4
   uv=(t[:,::2]/s-np.floor(p[::2]/s))
   uv[:,1]*=-1
  f.material=''
  for j,q in zip(f.vertices,uv):j.uv=tuple(q);j.uv_sets.clear()
 assert sum(count)>0
 # Extender el pie sólo en los bordes bajos que descansan en terreno seco.
 if spans:
  for key,vals in spans.items():
   a,b=np.array(key).reshape(2,2);v=np.array(vals);length=np.linalg.norm(b-a)
   if length<.1:continue
   dy=np.ptp(v[:,1])
   if not .098<dy<.375:continue
   c0,c1=(v[(v[:,::2]==x).all(1),1].max()for x in (a,b))
   axis=normal(b-a)
   dep=np.linspace(0,1,max(2,int(length/.49)+1))
   X=a+(b-a)*dep[:,None]
   yy=c0+(c1-c0)*dep
   # Ambos sentidos, el interior queda oculto bajo la plataforma.
   for sign in (-1,1):
    out=sign*np.array([-axis[1],axis[0]])
    t0=suelo1(X);delta=yy-t0
    if np.min(delta)<.11 or np.max(delta)>.91 or np.min(t0)<1.86:continue
    wid=.39+1.04*delta+.095*np.cos(X[:,0]*1.3+X[:,1]*1.2)
    B=X+out*wid[:,None];F=suelo1(B)
    if np.min(F)<1.78:continue
    def vert(v,y):return np.c_[v[:,0],y,v[:,1]]
    y=yy-.094
    top=vert(X-.047*out,y)
    mid=vert(X+.37*(B-X),y*.74+F*.26)
    foot=vert(B,F-.105)
    t=np.stack([top,mid,foot],1).reshape(-1,3)[st31.strip_faces(len(X),3)]
    sides.append(t)
  if sides:
   tria(h,np.vstack(sides),p,bed,scale=3.55)
   from soportes import setbounds
   setbounds(h,centro(i))
 return save_model(root,i,m,verticales=count[0],firme=count[1],taludes=len(sides))
if __name__=='__main__':
 root=D/sys.argv[1];preparo(root)
 rows={16833337:caballetes(root)}
 for i in [19399094,19400655,19400330,*range(19399025,19399037)]:
  if i not in nref and i<19399090:continue
  rows[i]=tune(root,i)
 print([(k,r.get('taludes'))for k,r in rows.items()])
 finish(root,rows)
