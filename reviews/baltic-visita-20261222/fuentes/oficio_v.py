from puertas_v import *
def material_local(t,base,repeat=1,suffix='co'):
 ruta=(t.src/base).relative_to(t.src.parent)
 return pathwin(ruta)+'_'+suffix+'.paa',pathwin(ruta)+'.rvmat',repeat
def torno(t,name,mat,x,y,z,profile,m=20,tier=2,cerrar=False,ondular=None,**kw):
 # Perfil (radio, cota), de abajo arriba por fuera y de arriba abajo por dentro.
 # Cada tramo tiene sus normales radiales, con discontinuidad real al cambiar de dirección.
 assert len(profile)>1 and min(r for r,h in profile)>0
 vertices=[];faces=[];normals={};uv={}
 for j,(r,h)in enumerate(profile):
  for i in range(m):
   a=tau*i/m;dr,dh=(0,0)if not ondular else ondular(j,a)
   vertices.append((x+(r+dr)*cos(a),y+(r+dr)*sin(a),z+h+dh))
 for j,((r,h),(q,k))in enumerate(zip(profile,profile[1:])):
  u=unit(np.array([k-h,h*0.,r-q]))
  def nn(a):return (u[0]*cos(a),u[0]*sin(a),u[2])
  for i in range(m):
   a=i*tau/m;b=(i+1)*tau/m
   ind=j*m+i;nxt=j*m+(i+1)%m
   if abs(u[2])<.98:
    normals[len(faces)]=[nn(a),nn(b),nn(b),nn(a)]
    uv[len(faces)]=[(a*r,h),(b*r,h),(b*q,k),(a*q,k)]
   faces.append((ind,nxt,nxt+m,ind+m))
 if cerrar:
  faces+=[list(reversed(range(m))),list(range(len(vertices)-m,len(vertices)))]
 t.mesh(name,mat,vertices,faces,smooth=normals,uv=uv,tier=tier,**kw)
def baranda(t,a,b,h=.97,vertical=True,pas='iron',centro=True):
 a,b=A(a,float),A(b,float);r=a+[0,0,h];s=b+[0,0,h]
 t.rod('Pasamanos',pas,r,s,.03,14,tier=3)
 if centro:t.rod('Peto','iron',a+[0,0,h*.48],b+[0,0,h*.48],.016,10,tier=3)
 if vertical:
  for p in np.linspace(a,b,int(math.ceil(np.linalg.norm(b-a)/1.07))+1):
   t.rod('Pie del pasamanos','iron',p-[0,0,.03],p+[0,0,h],.023,10,tier=3)
 # Prisma vertical paralelo a la pendiente. No prolongar la colisión más allá de un extremo.
 u=unit(np.cross(b-a,[0,0,1.]))*.033
 pts=[q for y in (a,b)for q in (y-u,y+u,y+u+[0,0,h+.025],y-u+[0,0,h+.025])]
 vv=np.array(pts)
 fs=CUBE if np.dot(np.cross(vv[1]-vv[0],vv[2]-vv[0]),b-a)>0 else [f[::-1]for f in CUBE]
 t.mesh('Barandilla física','iron',vv,fs,visible=False,solid=True)
def tabla(t,name,mat,c,size,bev=.016,yaw=0,**kw):
 w,d,h=A(size)*.5;b=min(w*.4,d*.4,h*.35,bev)
 verts=[];fs=[]
 for z,e in ((-h,b),(-h+b,0),(h-b,0),(h,b)):
  W=w-e;D=d-e
  for x,y in ((-W+b,-D),(W-b,-D),(W,-D+b),(W,D-b),(W-b,D),(-W+b,D),(-W,D-b),(-W,-D+b)):verts.append((x,y,z))
 fs=[list(reversed(range(8))),list(range(24,32))]
 for j in range(3):
  for i in range(8):
   v=j*8+i;u=j*8+(i+1)%8
   fs.append([v,u,u+8,v+8])
 t.mesh(name,mat,engine(engine(verts)@rot(yaw))+A(c),fs,**kw)
def cerca(t,x1,y1,x2,y2,z,H=.95,anch=.095,ancla=-.14):
 n=math.ceil(math.hypot(x1-x2,y1-y2)/1.8)
 for x,y in zip(np.linspace(x1,x2,n+1),np.linspace(y1,y2,n+1)):
  t.box('Poste','timber',(x,y,z+(H+ancla)/2),(anch,anch,H-ancla),solid=True)
 for h in (.33,H-.14):t.span('Travesaño','plank',(x1,y1,z+h),(x2,y2,z+h),.062,.093,tier=4)
 t.span('Cierre','plank',(x1,y1,z+H/2),(x2,y2,z+H/2),.068,H-.11,visible=False,solid=True)
