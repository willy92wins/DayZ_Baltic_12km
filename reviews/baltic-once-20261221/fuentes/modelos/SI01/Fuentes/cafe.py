from materiales import *
from math import sin,cos,pi,ceil
import json,numpy as np,random
V=np.array
cube=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
parts=[]
def mesh(name,mat,v,f,lod=4,solid=False,road=False,visible=True):
 parts.append((name,mat,np.array(v,dtype=float),f,lod,solid,road,visible))
def box(name,k,x,y,z,X,Y,Z,l=4,col=False,show=True):
 mesh(name,k,[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],cube,l,col,False,show)
def quad(name,k,*p,l=4,road=False):
 mesh(name,k,p,[list(range(len(p)))],l,False,road)
def rod(name,k,a,b,r,l=3,n=6,r2=None):
 a,b=V(a),V(b);d=b-a;d=d/np.linalg.norm(d)
 u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [0,1,0]);u=u/np.linalg.norm(u)
 v=np.cross(d,u);r2=r if r2 is None else r2
 vs=[p+rad*(cos(2*pi*i/n)*u+sin(2*pi*i/n)*v) for p,rad in [(a,r),(b,r2)] for i in range(n)]
 fs=[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]
 for i in range(1,n-1):fs.extend([[0,i+1,i],[n,n+i,n+i+1]])
 mesh(name,k,vs,fs,l)
def prism(name,k,points,offset,l=4,col=False):
 a=V(points);b=a+V(offset);n=len(a);fs=[]
 for i in range(1,n-1):fs.extend([[0,i+1,i],[n,n+i,n+i+1]])
 fs.extend([[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)])
 center=np.mean([*a,*b],axis=0);vs=np.vstack((a,b))
 for f in fs:
  q=vs[f]
  if np.dot(np.cross(q[1]-q[0],q[2]-q[0]),q.mean(0)-center)<0:f.reverse()
 mesh(name,k,vs,fs,l,col)
def texcoords(name,k,p):
 if name=='Manómetro':return (p[:,(0,2)]-[-1.843,1.542])/.134+.5
 if k=='vidrio':return [(.02,.18),(.183,.18),(.183,.94),(.02,.94)]
 if k in ('carta','reloj'):return [(0,0),(1,0),(1,1),(0,1)]
 n=np.abs(np.cross(p[1]-p[0],p[2]-p[0]));axes=((1,2),(0,2),(0,1))[int(np.argmax(n))]
 return p[:,axes]/MAT[k][2]

def build():
 parts.clear()
 spec=json.loads((SRC/'Cotas.json').read_text('utf-8-sig'))
 for face in spec['caras']:
  p=V(spec['vertices'])[face][:,[0,2,1]]
  if np.cross(p[1]-p[0],p[2]-p[0])[2]<0:p=p[::-1]
  quad('Umbral','baldosa',*p,road=True)
 xs=sorted(set([-8.39,8.39]+[p[0] for p in spec['vertices']]))
 for y,Y,omit in [(-5.3,-4.65,(.65,2.85)),(-4.65,4.65,None),(4.65,5.3,(-4.075,-2.525))]:
  for x,X in zip(xs,xs[1:]):
   if omit and omit[0]<(x+X)/2<omit[1]:continue
   quad('Baldosas','baldosa',(x,y,0),(X,y,0),(X,Y,0),(x,Y,0),road=True)
 # Public face. The three bays terminate at the entrance and side pier.
 fy=-4.15
 def wall(name,x,y,z,X,Y,Z,k='estuco'):box(name,k,x,y,z,X,Y,Z,4,True)
 for a,b,mode in [(-8.35,-4.38,'claro'),(-4.38,.65,'tablero'),(2.85,8.35,'abierto')]:
  wall('Antepecho de teselas',a,fy-.13,-.22,b,fy+.13,.59,'mosaico')
  box('Alféizar de piedra','terrazo',a,fy-.16,.59,b,fy+.15,.66)
  wall('Machón de canto',a,fy-.1,.65,a+.095,fy+.09,3.54,'hierro')
  wall('Machón de canto',b-.095,fy-.1,.65,b,fy+.09,3.54,'hierro')
  for z in [.67,2.79,3.51]:box('Tapeta aluminio','cromo',a,fy-.065,z,b,fy+.03,z+.04)
  if mode!='abierto':
   mid=(a+b)/2
   box('Parteluz','cromo',mid-.027,fy-.063,.66,mid+.027,fy+.045,3.52)
   for low,high in [(a+.09,mid-.03),(mid+.03,b-.09)]:
    quad('Paño frontal','vidrio',(low,fy,.67),(high,fy,.67),(high,fy,3.52),(low,fy,3.52))
   box('Protección del paño','vidrio',a+.09,fy-.015,.65,b-.09,fy+.015,3.52,4,True,False)
   if mode=='tablero':
    for i in range(3):
     yy=fy-.09-.01*(i%2);x=a+.1
     box('Tablero atornillado','madera',x,yy,.72+i*.39,b-.10,yy+.045,1.10+i*.39)
     for xx in (x+.09,mid,b-.19):
      rod('Arandela','cromo',(xx,yy-.009,.9+i*.39),(xx,yy,.9+i*.39),.015,1,8)
 for s in (-1,1):
  x=1.75+s*1.1;xx=x-.105 if s<0 else x
  wall('Pilar adelantado',xx,-5.22,-.13,xx+.105,-5.00,2.82,'hierro')
  rod('Puntal inclinado','cromo',(xx+.05,-5.11,.12),(xx+.05+s*.13,-5.13,2.89),.044,3,8)
  for z in (.19,2.75):box('Platina','chapa',xx-.035,-5.21,z,xx+.13,-5.01,z+.05,2)
  xx=.56 if s<0 else 2.85
  box('Hoja abierta','hierro',xx,-4.11,.04,xx+.08,-3.04,.16)
  for yy in (-4.11,-3.10):box('Hoja abierta','cromo',xx,yy,.12,xx+.08,yy+.07,2.57)
  box('Hoja abierta','cromo',xx,-4.11,2.51,xx+.08,-3.04,2.57)
  quad('Hoja acristalada','vidrio',(xx+.04,-4.04,.16),(xx+.04,-3.11,.16),(xx+.04,-3.11,2.51),(xx+.04,-4.04,2.51))
  for zz in (.86,1.13):rod('Anclaje de tirador','cromo',(xx+.05,-3.14,zz),(xx+.11,-3.14,zz),.013,2,8)
  rod('Tirador','cromo',(xx+.11,-3.14,.86),(xx+.11,-3.14,1.13),.016,2,8)
 box('Marquesina','hierro',-.48,-5.29,2.87,4.05,-4.03,3.02,4,True)
 for xx in [-.35,3.91]:rod('Tensor','cromo',(xx,-5.19,3.0),(xx,-4.07,3.55),.024,2,8)
 # Service wall, pierced by supply door and kitchen window.
 for a,b in [(-8.35,-4.075),(-2.525,8.35)]:
  wall('Zócalo de servicio',a,4.94,-.22,b,5.18,.68,'mosaico')
 for a,b in [(-8.35,-4.075),(-2.525,.37),(3.68,8.35)]:wall('Fábrica de patio',a,4.94,.68,b,5.18,3.58)
 wall('Dintel de reparto',-4.075,4.94,2.43,-2.525,5.18,3.58)
 wall('Franja de ventana',.37,4.94,.68,3.68,5.18,1.15)
 wall('Franja de ventana',.37,4.94,2.65,3.68,5.18,3.58)
 quad('Cristal cocina','vidrio',(.37,5.02,1.15),(3.68,5.02,1.15),(3.68,5.02,2.65),(.37,5.02,2.65))
 box('Protección cocina','vidrio',.37,5.0,1.15,3.68,5.03,2.65,4,True,False)
 for x in [.37,1.47,2.56,3.63]:box('Bastidor de patio','hierro',x,4.97,1.12,x+.05,5.09,2.66)
 for z in [1.12,2.62]:box('Vierteaguas','cromo',.30,4.91,z,3.75,5.23,z+.05)
 wall('Hoja de reparto retirada',-4.19,3.44,.02,-4.08,4.96,2.43,'hierro')
 for z in [.22,1.03,2.17]:box('Nervio de la hoja','chapa',-4.21,3.46,z,-4.055,4.92,z+.05,2)
 for xx in [-7.1,5.32]:
  box('Marco rejilla','hierro',xx,5.17,2.14,xx+.71,5.20,2.65)
  for i in range(7):box('Lama extracción','chapa',xx+.03,5.20,2.16+i*.067,xx+.68,5.26,2.19+i*.067,2)
 # Opaque west wall; glazed east return shows the gulf across the dining room.
 for x in [-8.35,8.12]:
  wall('Zócalo lateral',x,fy,-.23,x+.23,5.0,.62,'mosaico')
  if x<0:wall('Testero de cocina',x,fy,.62,x+.23,5,3.59)
  else:
   wall('Machón de rincón',x,3.0,.62,x+.23,5,3.59)
   for y in [-4.15,-1.79,.61,2.93]:wall('Montante del golfo',x,y,.62,x+.23,y+.07,3.59,'hierro')
   for lo,hi in [(-4.08,-1.79),(-1.72,.61),(.68,2.93)]:
    quad('Ventana al golfo','vidrio',(8.23,lo,.62),(8.23,hi,.62),(8.23,hi,3.57),(8.23,lo,3.57))
    box('Protección lateral','vidrio',8.21,lo,.62,8.24,hi,3.57,4,True,False)
   for z in [.62,2.81,3.55]:box('Carril ventana','cromo',8.14,fy,z,8.31,3,z+.045)
 # Folded eaves shorten over the serving end. Soffit and fascia follow same slope.
 for a,b,h,H,ya,yb in [(-8.69,.55,3.92,3.82,-4.55,-4.94),(.55,5.94,3.82,3.64,-4.94,-4.87),(5.94,8.67,3.64,3.83,-4.87,-4.48)]:
  pp=[(a,ya,h),(b,yb,H),(b,5.23,H),(a,5.23,h)]
  prism('Cubierta plegada','estuco',pp,(0,0,-.235),4,True)
  prism('Lámina bituminosa','cubierta',pp,(0,0,.043))
  for (y,Y) in [(ya-.01,yb-.01),(5.24,5.24)]:
   prism('Canto esmaltado','hierro',[(a,y,h+.046),(b,Y,H+.046),(b,Y,H-.16),(a,y,h-.16)],(0,.026,0))
 for x in [-8.17,7.88]:
  rod('Bajante','chapa',(x,5.24,.15),(x,5.24,3.70),.046,3,10)
  for z in [.42,1.82,3.22]:box('Abrazadera','hierro',x-.065,5.16,z,x+.065,5.3,z+.037,2)
 box('Sombrerete base','estuco',-6.64,2.74,3.77,-5.92,3.41,4.75,4,True)
 for i in range(5):box('Lama chimenea','chapa',-6.71,2.68,4.75+i*.095,-5.86,3.47,4.79+i*.095)
 box('Remate chimenea','hierro',-6.75,2.65,5.22,-5.82,3.50,5.30)
 # Confine soffits and close side and end gaps where the eave changes slope.

 # Remate continuo en la línea de las dos fachadas. El vuelo sigue los tres planos inclinados.
 for a,b,h,H in [(-8.35,.55,3.682,3.585),(.55,5.94,3.585,3.405),(5.94,8.35,3.405,3.573)]:
  for yy in (-4.265,5.127):
   prism('Cierre bajo cubierta','estuco',[(a,yy,3.35),(b,yy,3.35),(b,yy,H+.022),(a,yy,h+.022)],(0,.098,0))
  prism('Goterón de cubierta','hierro',[(a,5.217,h-.046),(b,5.217,H-.046),(b,5.217,H+.084),(a,5.217,h+.084)],(0,.052,0))
  prism('Junta de fachada','hierro',[(a,-4.29,h-.046),(b,-4.29,H-.046),(b,-4.29,H+.025),(a,-4.29,h+.025)],(0,.053,0))
 for x in (-8.17,7.88):
  rod('Codo del bajante','chapa',(x,5.239,.209),(x,5.252,.118),.044,2,10)
 for xx in (-5.27,-5.03):
  rod('Entrada de tubo','chapa',(xx,5.226,.19),(xx,5.136,.16),.014,2,8)
 box('Cierre de testero','estuco',-8.34,-4.15,3.56,-8.13,5.14,3.71)
 box('Cubrecanto de testero','hierro',-8.698,-4.52,3.67,-8.68,5.25,3.965)
 for a,b in [(-8.39,.65),(2.85,8.39)]:
  box('Canto de acera','terrazo',a,-5.30,-.13,b,-5.27,-.001)
 for a,b in [(-8.39,-4.075),(-2.525,8.39)]:
  box('Canto de reparto','terrazo',a,5.27,-.13,b,5.30,-.001)
 for xx in [-8.39,8.37]:
  box('Canto lateral','terrazo',xx,-5.3,-.13,xx+.02,5.3,-.001)
 # Old service box, conduit and drip scars on the sheltered depot wall.
 box('Caja de acometida','hierro',-5.31,5.177,1.14,-4.96,5.27,1.57,2)
 for xx in [-5.27,-5.03]:
  rod('Tubo eléctrico','chapa',(xx,5.226,.19),(xx,5.226,1.14),.014,2,8)
 box('Pestillo','cromo',-5.05,5.267,1.3,-5.022,5.285,1.42,1)
 for xx,xx2 in [(-8.365,-8.245),(8.245,8.365)]:
  box('Perfil de esquina','estuco',xx,4.90,.64,xx2,5.195,3.66)
  box('Retorno de teselas','mosaico',xx,4.90,-.21,xx2,5.195,.64)
 for lo,hi in [(-4.178,-4.075),(-2.525,-2.422)]:
  box('Cerco de reparto','hierro',lo,4.94,-.02,hi,5.219,2.50)
 box('Cabezal de reparto','hierro',-4.178,4.94,2.43,-2.422,5.222,2.52)
 box('Goterón de reparto','chapa',-4.24,5.125,2.52,-2.36,5.29,2.565)
 rng=random.Random(5101)
 for xx,w,zz in [(-7.74,.51,.69),(-4.88,.18,.81),(4.19,.41,.69),(5.71,.57,.74),(6.34,.14,.94)]:
  n=17;pts=[]
  for j in range(n):
   t=2*pi*j/n;rr=rng.uniform(.78,1.15)
   pts.append((xx+cos(t)*rr*w/2,5.182,zz+sin(t)*rr*w*.115))
  for j in range(n):quad('Pérdida de estuco','mortero',(xx,5.182,zz),pts[(j+1)%n],pts[j],l=2)
 fittings()
 return parts

def turn(name,k,cx,cy,profile,n=16,l=2):
 # Open porcelain and spun metal forms, concentric profile.
 if profile[-1][1]<profile[0][1]:profile=profile[::-1]
 vs=[(cx+r*cos(i*2*pi/n),cy+r*sin(i*2*pi/n),z) for r,z in profile for i in range(n)]
 faces=[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(len(profile)-1) for i in range(n)]
 mesh(name,k,vs,faces,l)
def cup(x,y,z,tipped=False):
 start=len(parts)
 turn('Taza de loza','porcelana',x,y,[(.027,z),(.042,z+.012),(.053,z+.071),(.052,z+.077),(.047,z+.078),(.045,z+.073),(.036,z+.022)],14,1)
 mesh('Fondo de taza','porcelana',[(x+.036*cos(j*pi/7),y+.036*sin(j*pi/7),z+.022)for j in range(14)],[[0,j,j+1]for j in range(1,13)],1)
 phi=sin(x*21.7+y*153.6)*2.65
 verts=[]
 for i in range(9):
  a=-pi/2+i*pi/8
  c=V([.044+.031*cos(a),0,.045+.023*sin(a)])
  for j in range(6):
   t=2*pi*j/6
   dx,dy,dz=c+V([.005*cos(a)*cos(t),.005*sin(t),.005*sin(a)*cos(t)])
   verts.append((x+dx*cos(phi)-dy*sin(phi),y+dx*sin(phi)+dy*cos(phi),z+dz))
 mesh('Asa','porcelana',verts,[[6*i+j,6*i+(j+1)%6,6*(i+1)+(j+1)%6,6*(i+1)+j] for i in range(8) for j in range(6)],1)
 if tipped:
  for obj in parts[start:]:
   vs=obj[2];orig=vs.copy()
   vs[:,1]=y-(orig[:,2]-z);vs[:,2]=z+.053+(orig[:,1]-y)
  dz=z-min(obj[2][:,2].min()for obj in parts[start:])
  for obj in parts[start:]:obj[2][:,2]+=dz
def slab(name,k,x,y,z,w,d,h,cut=.05,l=2,col=False):
 a=w/2;b=d/2;c=min(cut,a*.68,b*.68)
 outline=[(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
 prism(name,k,[(x+dx,y+dy,z) for dx,dy in outline],(0,0,h),l,col)
def fittings():
 # Interior booth, lower working bar and service route around either end.
 for a,b in [(-8.14,-4.18),(-2.39,.51)]:
  wallpts=[(a,3.38,0),(b,3.38,0),(b,3.51,0),(a,3.51,0)]
  prism('Alicatado cocina','azulejo',wallpts,(0,0,3.57),4,True)
 box('Dintel de cocina','azulejo',-4.18,3.38,2.38,-2.39,3.51,3.57,4,True)
 box('Pie de barra','goma',-2.85,.88,0,.81,1.58,.12,3)
 slab('Frente de mostrador','azulejo',-1.0,1.24,.105,3.92,.88,.84,.105,4,True)
 slab('Encimera terrazo','terrazo',-1,1.24,.94,4.05,1.01,.087,.11,4)
 for z in [.21,.81]:box('Tapajuntas','cromo',-2.83,.788,z,.82,.8,z+.013,2)
 # Espresso machine with rolled side armor, working bay, groups and pressure gauge.
 slab('Bandeja de goteo','cromo',-1.69,1.17,1.027,1.24,.63,.079,.065,3)
 for i in range(20):box('Canal de bandeja','goma',-2.22+i*.056,.891,1.105,-2.20+i*.056,1.17,1.11,1)
 for xx in [-2.26,-1.16]:
  slab('Costado de cafetera','cromo',xx,1.22,1.075,.114,.54,.52,.042,2)

 # El borde plegado lleva tres transiciones y un retorno inferior. El panel del manómetro mira a sala.
 def envolvente():
  vs=[];fs=[]
  for z,m in [(1.44,.021),(1.446,.008),(1.458,0),(1.622,0),(1.64,.008),(1.65,.027)]:
   for i,(cx,cy)in enumerate([(-1.186,1.434),(-2.234,1.434),(-2.234,.986),(-1.186,.986)]):
    for j in range(4):
     a=i*pi/2+j*pi/6
     vs.append((cx+(.076-m)*cos(a),cy+(.076-m)*sin(a),z))
  for i in range(5):
   for j in range(16):
    a=16*i+j;b=16*i+(j+1)%16
    fs.append([a,b,b+16,a+16])
  for i in range(1,15):fs.extend([[0,i+1,i],[80,80+i,81+i]])
  mesh('Cabezal de cafetera','cromo',vs,fs,3)
 envolvente()
 for xx in (-2.309,-1.111):
  for i in range(5):
   box('Ventilación lateral','goma',xx-.005,1.135+.06*i,1.49,xx+.005,1.151+.06*i,1.57,1)
  box('Moldura de bancada','goma',xx-.009,1.012,1.113,xx+.009,1.423,1.142,1)
 for z in (1.468,1.617):
  box('Canto de chapa','hierro',-2.235,.904,z,-1.193,.916,z+.006,2)

 box('Faldón posterior','cromo',-2.23,1.42,1.09,-1.18,1.50,1.46,2)
 for xx in [-1.97,-1.49]:
  turn('Grupo de café','cromo',xx,1.066,[(.067,1.44),(.064,1.372),(.08,1.353),(.054,1.321)],12,2)
  rod('Brazo de portafiltro','goma',(xx,1.045,1.337),(xx+.079,.856,1.302),.018,2,8,.026)
  rod('Boquilla','cromo',(xx,1.06,1.334),(xx,1.06,1.288),.013,1,8)
  cup(xx,1.035,1.109)
 for xx in [-2.21,-1.20]:
  rod('Lanceta vapor','cromo',(xx,1.043,1.44),(xx+.04,.93,1.203),.013,2,8)
  for y,Y,r,R in [(.931,.918,.036,.048),(.918,.872,.048,.048),(.872,.865,.048,.041)]:
   rod('Mando vapor','goma',(xx,y,1.53),(xx,Y,1.53),r,2,16,R)

 rod('Aro del manómetro','hierro',(-1.843,.92,1.542),(-1.843,.897,1.542),.071,2,24)
 rod('Bisel del manómetro','cromo',(-1.843,.898,1.542),(-1.843,.89,1.542),.066,1,24,.062)
 t=[(-1.843+.058*cos(i*pi/12),.889,1.542+.058*sin(i*pi/12))for i in range(24)]
 mesh('Manómetro','reloj',t,[[0,i,i+1]for i in range(1,23)],1)
 for xx in (-1.97,-1.49):
  rod('Collar de grupo','hierro',(xx,1.066,1.426),(xx,1.066,1.406),.074,1,12)
 for xx in (-2.21,-1.20):
  rod('Rótula de vapor','hierro',(xx,1.043,1.452),(xx,1.043,1.413),.024,1,8)

 for xx in [-2.235,-1.22]:
  for z in [1.476,1.614]:rod('Tornillo de carcasa','cromo',(xx,.905,z),(xx,.896,z),.012,1,8)
 for xx in [-1.688,-1.607,-1.53]:
  rod('Botón de dosis','goma',(xx,.907,1.548),(xx,.893,1.548),.021,1,10)
 for xx in [-2.16,-1.26]:
  rod('Soporte de galería','cromo',(xx,1.45,1.65),(xx,1.45,1.70),.009,1,6)
 rod('Galería de tazas','cromo',(-2.16,1.45,1.70),(-1.26,1.45,1.70),.009,1,8)
 # Mineral scale beneath a group, coffee ring and irregular spill on the counter.
 for xx,yy,z,r,k in [(-1.97,1.035,1.110,.048,'cafe'),(-1.49,1.035,1.110,.048,'cal'),(.48,1.05,1.028,.051,'cafe'),(.60,1.13,1.028,.051,'cafe')]:
  for j in range(21):
   if j in (2,3,16):continue
   a=j*2*pi/21;b=(j+1)*2*pi/21
   c=lambda t,rr:(xx+rr*cos(t),yy+rr*sin(t),z)
   quad('Cerco de taza',k,c(a,r*.87),c(a,r),c(b,r),c(b,r*.87),l=1)
 for i in range(12):
  xx=.52+.16*cos(i*2.7);yy=1.09+.11*sin(i*1.72);r=.005+.007*(i%3)
  quad('Gotas de café','cafe',(xx-r,yy,1.028),(xx,yy-r*.73,1.028),(xx+r,yy,1.028),(xx,yy+r*.73,1.028),l=1)
 for xx,y,z in [(-1.97,1.015,1.337),(-1.49,1.015,1.335),(-2.17,.933,1.239)]:
  rod('Incrustación de cal','cal',(xx-.021,y,z),(xx+.018,y+.004,z-.007),.004,1,6)
 # Split and chipped glaze along the counter's bottom edge, with exposed tile bed.
 for xx,w,z in [(-2.27,.14,.19),(-2.12,.10,.155),(-1.25,.079,.26),(.49,.14,.22)]:
  pts=[(xx,.798,z),(xx+w*.25,.798,z-.032),(xx+w*.73,.798,z-.018),(xx+w,.798,z+.016),(xx+w*.82,.798,z+.050),(xx+w*.30,.798,z+.034)]
  for i in range(1,len(pts)-1):quad('Salto de esmalte','mortero',pts[0],pts[i],pts[i+1],l=1)
 for j in range(2):
  for i in range(4-j):cup(-2.03+i*.185,1.125+j*.164+.021*cos(i),1.65)
 # Key register with trapezoidal body, rows of ivory keys and indicator window.
 q=[(-.36,1.02,1.026),(.22,1.02,1.026),(.22,1.02,1.185),(-.36,1.02,1.185)]
 prism('Cajón de caja','hierro',q,(0,.46,0),3)
 prism('Caja registradora','hierro',[(-.34,1.055,1.182),(-.34,1.43,1.182),(-.34,1.43,1.53),(-.34,1.055,1.29)],(.53,0,0),2)
 for i in range(6):
  for j in range(4):
   x=-.29+i*.072;y=1.09+j*.072;z=1.316+j*.046
   slab('Tecla escalonada','porcelana' if i<5 else 'asiento',x,y,z,.047,.045,.014,.006,1)
 box('Frente de cajón','hierro',-.337,1.006,1.046,.197,1.026,1.165,1)
 box('Asa de caja','cromo',-.147,.96,1.095,.007,.978,1.117,1)
 for xx in (-.135,-.004):box('Patilla de asa','cromo',xx,.968,1.096,xx+.013,1.013,1.115,1)
 rod('Cerradura de caja','cromo',(.153,1.015,1.09),(.153,.998,1.09),.024,1,12)
 box('Visor caja','goma',-.28,1.349,1.479,.115,1.384,1.51,1)
 cup(.53,1.22,1.027,True)
 for j in range(6):turn('Platillo apilado','porcelana',-.81,1.18,[(.077,1.027+j*.011),(.112,1.039+j*.011),(.112,1.044+j*.011),(.072,1.04+j*.011)],16,1)
 mesh('Centro de platillo','porcelana',[(-.81+.072*cos(j*pi/8),1.18+.072*sin(j*pi/8),1.095)for j in range(16)],[[0,j,j+1]for j in range(1,15)],1)
 for z in [1.50,2.04]:
  box('Estante de vidrio','cromo',-2.27,3.04,z,.31,3.38,z+.037,2)
  for xx in [-2.15,.22]:rod('Escuadra','chapa',(xx,3.07,z),(xx,3.4,z-.21),.016,1,6)
  for i in (0,1,3,4,7,9):cup(-2.1+i*.188,3.22+.031*sin(i*i+z),z+.037)
 # Kitchen worktop, sink basins, taps and cupboard hardware.
 for xx in [-7.58,-6.67,-5.76]:
  slab('Armario de cocina','azulejo',xx,4.46,.05,.90,.70,.80,.018,3,True)
  box('Frente de armario','hierro',xx-.39,4.08,.12,xx+.39,4.11,.76,2)
  box('Pie retranqueado','goma',xx-.425,4.16,0,xx+.425,4.79,.06,2)
  for zz in (.56,.70):rod('Pie de asa','cromo',(xx+.28,4.053,zz),(xx+.28,4.09,zz),.011,1,6)
  rod('Asa de armario','cromo',(xx+.28,4.053,.56),(xx+.28,4.053,.70),.011,1,6)
 for x,X,y,Y in [(-8.04,-5.26,4.04,4.15),(-8.04,-5.26,4.74,4.88),(-8.04,-7.91,4.15,4.74),(-7.12,-6.91,4.15,4.74),(-6.14,-5.26,4.15,4.74)]:
  box('Fregadero','cromo',x,y,.84,X,Y,.91,2)
 for xx in [-7.54,-6.54]:
  slab('Seno de fregadero','cromo',xx,4.45,.815,.8,.58,.04,.08,2)
 rod('Grifo','cromo',(-7.11,4.81,.91),(-7.11,4.81,1.25),.025,2,10)
 rod('Grifo','cromo',(-7.11,4.81,1.25),(-7.11,4.57,1.25),.025,2,10)
 # Tables with pedestal and molded seats. Three stacked inverted tabletops by wall.
 def table(x,y,z=0,inverted=False):
  if inverted:
   slab('Tablero vuelto','terrazo',x,y,z,1.12,.79,.055,.09,2)
   turn('Pie apilado','cromo',x,y,[(.13,z+.055),(.045,z+.11),(.044,z+.67),(.24,z+.686),(.26,z+.718)],12,2)
  else:
   turn('Pedestal de mesa','cromo',x,y,[(.32,z),(.32,z+.025),(.12,z+.075),(.055,z+.13),(.044,z+.64),(.18,z+.688)],16,3)
   slab('Mesa con cantos','terrazo',x,y,z+.686,1.22,.84,.052,.098,4,False)
   box('Mesa / colisión','madera',x-.49,y-.31,z+.1,x+.49,y+.31,z+.738,4,True,False)
 def chair(x,y,sgn):
  slab('Asiento contrachapado','asiento',x,y,.425,.43,.42,.045,.06,2)
  for s in [-1,1]:
   for t in [-1,1]:
    rod('Contera de silla','goma',(x+s*.21,y+t*.22,0.),(x+s*.21,y+t*.22,.035),.021,1,8)
    rod('Pata silla','cromo',(x+s*.21,y+t*.22,.013),(x+s*.145,y+t*.15,.433),.015,2,8)
   rod('Respaldo tubular','cromo',(x+s*.15,y+sgn*.14,.38),(x+s*.176,y+sgn*.23,.817),.017,2,8)
  slab('Respaldo curvo','asiento',x,y+sgn*.23,.649,.426,.051,.172,.028,2)
 for x,y in [(-5.65,-2.02),(4.51,-1.17)]:
  table(x,y)
  chair(x-.1,y-.74,-1);chair(x+.1,y+.75,1)
 for i in range(3):
  x=3.0+i*1.25;table(x,4.39);table(x,4.39,.738,True)
 # Sheer curtains parked at selected mullions; undulating hem clear of floor.
 for yy,w in [(-3.98,.65),(-.08,.62),(2.31,.53)]:
  N=20
  pts=[(8.025+.055*cos(i*1.41),yy+w*i/N,z+(.04*sin(i*.81) if z<1 else 0)) for z in [.69,3.48] for i in range(N+1)]
  mesh('Paño de cortina','lino',pts,[[i,i+1,i+N+2,i+N+1] for i in range(N)],2)
 rod('Riel cortina','cromo',(8.04,-4.05,3.5),(8.04,2.99,3.5),.016,2,8)
 for x,y in [(-4.4,-1.6),(4.2,-1.3),(-1,1.8)]:
  rod('Cable lámpara','goma',(x,y,3.69),(x,y,2.99),.008,2,6)
  turn('Plafón opalino','porcelana',x,y,[(.04,2.99),(.26,2.967),(.33,2.922),(.33,2.851),(.25,2.819),(.001,2.807)],20,2)
 quad('Carta del café','carta',(-5.74,3.372,1.12),(-5.12,3.372,1.12),(-5.12,3.372,1.91),(-5.74,3.372,1.91))
 sign()
def sign():
 glyphs={'K':[[(0,0),(0,1)],[(.65,1),(0,.48),(.70,0)]],'O':[[(.12,.02),(0,.18),(0,.78),(.16,.97),(.52,.98),(.68,.81),(.68,.17),(.55,.02),(.12,.02)]],'H':[[(0,0),(0,1)],[(.65,0),(.65,1)],[(0,.49),(.65,.49)]],'I':[[(.34,0),(.34,1)]]}
 for i,ch in enumerate('KOH IK'):
  if ch==' ':continue
  x=-.30+i*.65;z=3.85;y=-4.82
  rod('Pata del rótulo','chapa',(x+.17,y,3.0),(x+.17,y,z+.02),.023,3,8)
  for path in glyphs[ch]:
   for a,b in zip(path,path[1:]):
    rod('Letras independientes','hierro',(x+a[0]*.63,y,z+a[1]*.70),(x+b[0]*.63,y,z+b[1]*.70),.037,4,8)
 # Fallen V on top of canopy, trailing flexible support wire.
 for a,b in [((1.66,-4.65,3.076),(1.85,-5.11,3.063)),((1.85,-5.11,3.063),(2.11,-4.73,3.074))]:
  rod('V caída','hierro',a,b,.037,2,8)
 for a,b in [((1.66,-4.65,3.076),(1.56,-4.52,3.07)),((1.56,-4.52,3.07),(1.62,-4.38,3.29)),((1.62,-4.38,3.29),(1.78,-4.30,3.65))]:rod('Cable suelto','goma',a,b,.009,1,6)


SMOOTH={'Aro del manómetro','Bisel del manómetro','Bajante','Taza de loza','Asa','Grupo de café','Mando vapor','Brazo de portafiltro','Plafón opalino','Platillo apilado','Pedestal de mesa'}
def smooth_normals(vertices,faces):
 adj=[[] for _ in vertices]
 for face in faces:
  a,b,c=vertices[face[:3]];normal=np.cross(b-a,c-a);normal/=np.linalg.norm(normal)
  for i in face:adj[i].append(normal)
 return [np.sum(v,axis=0)/max(np.linalg.norm(np.sum(v,axis=0)),1e-8) for v in adj]
