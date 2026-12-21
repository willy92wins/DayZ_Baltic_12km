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
rng=random.Random(8781)
def pane(name,a,b,c,d,repair=False,breakage=.055):
 a,b,c,d=map(V,[a,b,c,d]);p=lambda s,t:a+(b-a)*s+(d-a)*t
 u=rng.random()
 if repair:k='chapa'
 else:k='vidrio'
 if u<breakage*.33:return
 if u<breakage and not repair:
  t=rng.uniform(.25,.68);s=rng.uniform(.35,.8)
  for pts in [[a,b,p(s,t)],[a,p(s,t),p(s*.55,t*.8)],[a,p(s*.55,t*.8),p(0,t+.09)],[d,p(.23,.89),c]]:
   quad('Rotura '+name,k,*pts)
 else:quad(name,k,a,b,c,d)
def build():
 parts.clear();rng.seed(8781)
 # Roadway domains conform to the full design profile including crossfall.
 spec=json.loads((SRC/'Cotas.json').read_text('utf-8-sig'))
 for j,face in enumerate(spec['caras']):
  p=V(spec['vertices'])[face][:,[0,2,1]]
  if np.cross(p[1]-p[0],p[2]-p[0])[2]<0:p=p[::-1]
  quad('Rampa', 'baldosa',*p,road=True)
 def floor(x,y,X,Y):quad('Solado','baldosa',(x,y,0),(X,y,0),(X,Y,0),(x,Y,0),road=True)
 floor(-11.5,-4.3,11.5,2.9)
 for y,Y,xa,xb in [(-5.5,-4.3,-5.2,-2.8),(2.9,5.5,2.85,5.15)]:
  floor(-11.5,y,xa,Y);floor(xb,y,11.5,Y)
 for side,door,w in [(-1,-4,2.4),(1,4,2.3)]:
  y=5.34*side;h=w/2
  for x,X in [(-11.47,door-h),(door+h,11.47)]:
   box('Zócalo','ladrillo',x,y-.14,-.38,X,y+.14,.99,4,True)
   lx=x+.32 if x>door else x
   rx=X-.32 if X<door else X
   box('Albarda','chapa',lx,y-.155,.99,rx,y+.155,1.055)
  for x,X in [(-11.47,door-h),(door+h,11.47)]:
   box('Hilada húmeda','humedad',x,y-.146,-.38,X,y+.146,.27,4)
  for x in [door-h-.31,door+h]:
   box('Jamba','ladrillo',x,y-.15,.97,x+.31,y+.15,2.63,4,True)
  for i in range(15):
   t0=i*pi/15;t1=(i+1)*pi/15
   pts=[(door+r*cos(t),y-.145,2.61+z*sin(t)) for r,z,t in [(h,.36,t0),(h+.29,.66,t0),(h+.29,.66,t1),(h,.36,t1)]]
   prism('Dovela','ladrillo',pts,(0,.29,0),4,True)
  for a,b in [(-11.36,door-h-.31),(door+h+.31,11.36)]:
   n=ceil((b-a)/.76)
   box('Paño / colisión','vidrio',a,y-.025,1.04,b,y+.025,4.0,4,True,False)
   for i in range(n):
    x=a+(b-a)*i/n;X=a+(b-a)*(i+1)/n
    box('Junquillo','hierro',x-.025,y-.034,1.04,x+.025,y+.034,4.05,3)
    for z,Z in [(1.055,2.38),(2.38,4.0)]:
     pane('Ventana',(x,y,z),(X,y,z),(X,y,Z),(x,y,Z))
   for z in [2.38,4.02]:box('Travesaño','hierro',a,y-.05,z-.035,b,y+.05,z+.035)
  # fanlight above arched entrance
  for i in range(10):
   u=-1+2*i/10;v=u+.2
   z=lambda a:2.61+.66*max(0,1-a*a)**.5
   x=door+u*(h+.29);X=door+v*(h+.29)
   quad('Montante en arco','vidrio',(x,y,z(u)),(X,y,z(v)),(X,y,4.0),(x,y,4.0))
   rod('Varilla','hierro',(x,y,z(u)),(x,y,4.0),.018,2,4)
  for sign in (-1,1):
   x=door+sign*(h+.065);Y=y-side*1.12
   lo,hi=sorted([y-side*.12,Y]);box('Hoja plegada','puerta',x-.043,lo,.03,x+.043,hi,2.50)
   for yy in [lo+.04,hi-.04]:
    box('Bastidor','hierro',x-.053,yy-.035,.02,x+.053,yy+.035,2.52,3)
   for zz in [.35,1.69,2.37]:
    box('Pletina','hierro',x-.057,lo,zz-.025,x+.057,hi,zz+.025,2)
    rod('Gozne','chapa',(x,y-side*.13,zz-.08),(x,y-side*.13,zz+.08),.04,2,8)
 # Three transverse naves, masonry east gable; each roof drains to valleys.
 for a,b,ridge in [(-11.35,-4.05,6.14),(-4.05,4.05,7.12),(4.05,11.35,6.14)]:
  mid=(a+b)/2
  for y in [-5.34,5.34]:
   quad('Frontón','vidrio',(a,y,4.02),(b,y,4.02),(mid,y,ridge))
   for i in range(1,10):
    x=a+(b-a)*i/10
    rod('Parteluz','hierro',(x,y,4.02),(x,y,ridge-(ridge-4.02)*abs(x-mid)/(mid-a)),.021,2,4)
  for start,end,za,zb in [(a,mid,4.02,ridge),(mid,b,ridge,4.02)]:
   for j in range(17):
    y=-5.35+j*10.7/16
    rod('Cabio','hierro',(start,y,za),(end,y,zb),.044,3,4)
    if j%4==0:
     rod('Cordón de cercha','hierro',(start,y,za-.25),(end,y,zb-.25),.047,4,4)
     for g in range(5):
      fr=g/5;to=(g+1)/5
      rod('Alma de cercha','hierro',(start+(end-start)*fr,y,za+(zb-za)*fr-.25),(start+(end-start)*to,y,za+(zb-za)*to),.025,2,4)
    if j==16:continue
    for g in range(3):
     s=g/3;t=(g+1)/3;u=start+(end-start)*s;v=start+(end-start)*t
     z=za+(zb-za)*s;Z=za+(zb-za)*t
     pane('Cubierta',(u,y,z),(v,y,Z),(v,y+10.7/16,Z),(u,y+10.7/16,z),repair=j in (4,5,12) and g==0,breakage=.018)
   for fr in (0,1/3,2/3,1):
    x=start+(end-start)*fr;z=za+(zb-za)*fr
    rod('Correa','hierro',(x,-5.38,z),(x,5.38,z),.038,4,5)
  for y in [-5.33,-2.67,0,2.67,5.33]:
   rod('Tirante','hierro',(a,y,4.01),(b,y,4.01),.038,4,5)
   for x in (a,mid,b):
    if x==b and b<11:continue
    if y==0 and x!=mid:continue
    Z=4.03 if x!=mid else ridge-.18
    rod('Montante principal','hierro',(x,y,0 if x!=mid else 4),(x,y,Z),.087 if x!=mid else .036,4,8)
  for y in [-5.20,-2.67,2.67,5.20]:
   for sx in (a+.105,b-.105):
    box('Cartela de apoyo','hierro',sx-.095,y-.077,3.83,sx+.095,y+.077,4.075,2)
    rod('Tornillo de anclaje','fundicion',(sx,y-.10,3.93),(sx,y+.10,3.93),.037,1,6)
 # Remove freestanding valley posts interfering with either entrance.
 parts[:]=[p for p in parts if not(p[0]=='Montante principal' and abs(p[2][:,1].mean())>5 and ((p[2][:,1].mean()<0 and abs(p[2][:,0].mean()+4)<1.22) or (p[2][:,1].mean()>0 and abs(p[2][:,0].mean()-4)<1.17)) and p[2][:,2].min()<2)]
 for x in [-11.34,11.34]:
  box('Cabecera','ladrillo',x-.14,-5.34,-.38,x+.14,5.34,4.03 if x>0 else 1.05,4,True)
  if x<0:
   box('Cristal testero','vidrio',x-.02,-5.34,1.05,x+.02,5.34,4,4,True,False)
   for i in range(14):
    y=-5.34+i*10.68/14;Y=y+10.68/14
    for z,Z in [(1.05,2.34),(2.34,4)]:pane('Testero',(x,y,z),(x,Y,z),(x,Y,Z),(x,y,Z))
    rod('Junquillo','hierro',(x,y,1.05),(x,y,4.01),.031,3,4)
   rod('Travesaño','hierro',(x,-5.34,2.34),(x,5.34,2.34),.043,3,4)
 for x in [-11.35,-4.05,4.05,11.35]:
  rod('Canalón','chapa',(x,-5.38,4.00),(x,5.38,4.00),.078,4,8)
  y=2.15 if abs(x)<6 else 4.7
  rod('Bajante','hierro',(x,y,4.04),(x,y,.035),.055,3,8)
  rod('Manguito','hierro',(x,y,.025),(x,y,.21),.069,2,8)
  for z in [1.32,2.95]:rod('Collar','fundicion',(x,y,z),(x,y,z+.035),.062,2,6)
 # Clerestory with ventilator ridge and decorative finials
 for x in [-.63,.63]:
  for j in range(12):
   y=-4.86+j*.81
   pane('Lucernario',(x,y,6.67),(x,y+.81,6.67),(x,y+.81,7.65),(x,y,7.65),breakage=0)
   rod('Montante de linterna','hierro',(x,y,6.67),(x,y,7.68),.032,3,4)
  quad('Sombrerete','chapa',(x,-4.87,7.65),(x,4.87,7.65),(0,4.87,7.93),(0,-4.87,7.93))
  rod('Cornisa','hierro',(x,-4.9,7.65),(x,4.9,7.65),.058,4)
 for y in (-4.86,0,4.86):
  rod('Pináculo','hierro',(0,y,7.91),(0,y,8.35),.055,3,8,.014)
  rod('Bulbo','hierro',(0,y,8.12),(0,y,8.22),.085,2,8,.025)
 # Hearth, casing, chimney cornice, fixed fitting
 box('Hogar','ladrillo',9,-1.23,-.27,11.20,1.23,1.61,4,True)
 box('Caldera','fundicion',8.95,-.61,.14,9.04,.61,1.38)
 box('Placa del tiro','fundicion',8.905,-.5,.30,8.946,.5,1.06,2)
 rod('Cierre del hogar','hierro',(8.875,.52,.65),(8.875,.52,.86),.028,2,7)
 for i in range(8):box('Rejilla','fundicion',8.872,-.44+i*.12,.34,8.917,-.41+i*.12,1.02,2)
 box('Chimenea','ladrillo',10.02,-.58,1.59,11.13,.58,8.39,4,True)
 for z,over in [(3.88,.08),(7.7,.04),(8.18,.08),(8.39,.12)]:
  box('Imposta','ladrillo',10.02-over,-.58-over,z,11.13+over,.58+over,z+.11)
 box('Boca negra','chapa',10.15,-.44,8.5,11,.44,8.51)
 for x,X in [(-10.2,-5.68),(-2.31,7.34)]:
  for y in [-3.23,1.55]:
   segs=[(x,X)] if y<0 else [(x,min(X,2.24)),(max(x,5.64),X)]
   for u,v in segs:
    if v-u<.8:continue
    box('Bancal','ladrillo',u,y,-.04,v,y+1.11,.48,4,True)
    box('Sustrato','tierra',u+.075,y+.075,.48,v-.075,y+1.035,.492)
    rod('Tubo térmico','fundicion',(u,y-.09,.35),(v,y-.09,.35),.058,3,8)
    for j in range(ceil((v-u)/1.8)):
     Xp=u+.54+j*1.70
     if Xp+.22>v:continue
     Yp=y+.50+rng.uniform(-.13,.14);r=rng.uniform(.78,1.22)
     root=V([Xp,Yp,.49]);knee=root+V([rng.uniform(-.16,.16),rng.uniform(-.13,.13),.50*r])
     fork=knee+V([rng.uniform(-.17,.17),rng.uniform(-.14,.14),.35*r])
     rod('Pie de cítrico','madera',root,knee,.059,3,7,.034)
     rod('Tronco inclinado','madera',knee,fork,.034,3,7,.025)
     spin=rng.uniform(0,6.28)
     for k in range(5):
      angle=spin+k*2.39+rng.uniform(-.3,.3);h=rng.uniform(.42,.82)*r
      dr=V([cos(angle),sin(angle),0]);width=rng.uniform(.26,.64)
      elbow=fork+dr*width*.6+V([0,0,h*.45]);tip=fork+dr*width+V([0,0,h])
      rod('Rama vieja','madera',fork,elbow,.029,2,6,.019)
      rod('Ramilla','madera',elbow,tip,.019,2,5,.008)
      for side in (-1,1):
       spur=tip+V([cos(angle+side*.85)*.25,sin(angle+side*.85)*.25,rng.uniform(-.05,.17)])
       rod('Brote','madera',tip,spur,.011,1,4,.004)
       for j in range(8):
        theta=angle+j*2.39+rng.uniform(-.42,.42)
        anchor=tip+(spur-tip)*(j/8)+V([rng.uniform(-.05,.05),rng.uniform(-.05,.05),rng.uniform(-.07,.07)])
        delta=V([cos(theta),sin(theta),rng.uniform(-.72,.46)])*rng.uniform(.13,.25)
        wing=V([-sin(theta),cos(theta),rng.uniform(-.3,.3)])*rng.uniform(.036,.054)
        hump=V([0,0,.025]);mid=anchor+delta*.47
        mesh('Follaje de cítricos','hoja',[anchor,mid+wing,mid+hump,mid-wing,anchor+delta],[[0,1,2],[0,2,3],[2,1,4],[3,2,4]],1 if j%3 else 2)
      if k%3==0:
       radius=rng.uniform(.032,.050);base=tip-V([0,0,.06])
       ring=[]
       for f,rr in [(-1.32,.08),(-.94,.58),(-.45,.94),(.17,.99),(.64,.82),(1.05,.40),(1.17,.10)]:
        for i in range(8):
         t=2*pi*i/8;ring.append(base+radius*V([rr*cos(t),rr*sin(t),f]))
       mesh('Limón','limon',ring,[[i+n*8,(i+1)%8+n*8,(i+1)%8+(n+1)*8,i+(n+1)*8] for n in range(6) for i in range(8)],2)
    for j in range(int((v-u)*10)):
     t=rng.random();ox=u+.13+t*(v-u-.26);oy=y+rng.uniform(.14,.96)
     for k in range(3):
      theta=rng.random()*6.28
      quad('Restos de cultivo','hoja',(ox,oy,.495),(ox+.013,oy+.01,.496),(ox+cos(theta)*.075,oy+sin(theta)*.075,.51+rng.random()*.07),l=1)
    for ex in [u+.04,v-.04]:
     rod('Codo del retorno','fundicion',(ex,y-.09,.35),(ex,y-.09,-.03),.060,2,8)
     rod('Abrazadera del tubo','hierro',(ex-.036,y-.09,.35),(ex+.036,y-.09,.35),.072,2,8)
 # Potting bench with terracotta turned rims
 box('Banco','madera',7.9,3.54,.88,10.64,4.42,.97,4,True)
 for x in [8,10.49]:
  for y in [3.62,4.29]:box('Pata','madera',x,y,0,x+.09,y+.09,.89)
 box('Repisa','madera',7.99,3.63,.25,10.52,4.37,.30,3)
 for i in range(11):
  # Stagger the grouping: empty nested pots at the west end, seedling trays at the east.
  x=8.17+(i%6)*.41+rng.uniform(-.06,.06);y=3.79+(i//6)*.36+rng.uniform(-.04,.04)
  if i==10:x,y=xstack,ystack
  r=rng.uniform(.079,.143);h=r*rng.uniform(1.48,2.1);zbase=.975
  if i==3:xstack,ystack,rstack,hstack=x,y,r,h
  if i==10:r=rstack*.88;zbase+=hstack*.43
  ring=[]
  for level,(z,rad) in enumerate([(0,r*.63),(h*.77,r*.94),(h*.8,r*1.05),(h,r*1.05),(h,r*.89),(h*.55,r*.70)]):
   for j in range(14):
    chip=.062 if i in (0,7) and level in (3,4) and j in (0,13) else 0
    ring.append((x+rad*cos(j*pi/7),y+rad*sin(j*pi/7),zbase+z-chip))
  mesh('Tiesto torneado','barro',ring,[[j+14*t,(j+1)%14+14*t,(j+1)%14+14*(t+1),j+14*(t+1)] for t in range(5) for j in range(14)],2)
  if i in (1,4,8):
   rod('Semillero de tierra','tierra',(x,y,zbase+h*.70),(x,y,zbase+h*.88),r*.81,2,12)
   for a in range(4):
    q=V([x,y,zbase+h*.86]);dr=V([cos(i+a*2),sin(i+a*2),.9])*.082;w=V([-sin(i+a*2),cos(i+a*2),0])*.023
    quad('Plantón','hoja',q,q+dr*.55+w,q+dr,q+dr*.55-w,l=2)
 # Hand tools and lids on the bench, brass seed dibber and worn trowel.
 for x,y,angle in [(8.36,3.98,.37),(9.32,3.94,1.10)]:
  axis=V([cos(angle),sin(angle),0]);across=V([-sin(angle),cos(angle),0]);tip=V([x,y,.995])
  rod('Mango de fresno','madera',tip,tip+axis*.18,.022,2,8,.028)
  rod('Espiga','chapa',tip+axis*.18,tip+axis*.255,.012,2,6)
  quad('Paleta','chapa',tip+axis*.255,tip+axis*.31+across*.045,tip+axis*.46,tip+axis*.31-across*.045,l=2)
 # Enamel name plate on masonry side of portal
 quad('Identidad Peterhof','placa',(-4.56,-5.499,3.08),(-3.44,-5.499,3.08),(-3.44,-5.499,3.50),(-4.56,-5.499,3.50))
 return parts
def texcoords(name,k,p):
 if k=='hoja' and len(p)==3:return [(0,.25),(.45,.7),(.95,.38)]
 if k=='placa':return [(0,0),(1,0),(1,1),(0,1)]
 n=np.abs(np.cross(p[1]-p[0],p[2]-p[0]));axes=((1,2),(0,2),(0,1))[int(np.argmax(n))]
 return p[:,axes]/MAT[k][2]
