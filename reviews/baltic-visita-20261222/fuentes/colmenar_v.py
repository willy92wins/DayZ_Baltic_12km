from suelo_v import *
from valvulas_v import *
import random
rng=random.Random(8462)
CASAS=[(-2.87,.012,.65,.59,.773,'liquen',-.015),(-2.01,-.015,.65,.65,.650,'azul',.018),(-1.15,.016,.69,.60,.665,'solar',-.027),(1.15,-.014,.68,.65,.730,'paint',.021),(2.02,.024,.68,.595,.690,'liquen',-.031)]
# Apartar ambos grupos doce centímetros del eje, conservando las piqueras y el apoyo.
CASAS=[(x+np.sign(x)*.12,*resto) for x,*resto in CASAS]
def apoyo(xx):
 if xx<0:return min(cota('AL01',x,y) for x in (-3.465,-.821)for y in (-.442,.442))-.001
 return min(cota('AL01',x,y)for x in (.852,2.546)for y in (-.706,.706))-.002
def cuna(i):return apoyo(-1 if i<3 else 1)+(.5027 if i<3 else .7524)
def ajustar(m):
 # Se conservan los cinco nidos, la entrada ahuecada del nido y la lastra de granito.
 m.parts[:]=[p for p in m.parts if p['n']in ('Piso del nido','Fondo de piquera','Cierre lateral de piquera','Taco posterior del piso','Lastra de granito')]
 for p in m.parts:
  v=A(p['v']);i=np.argmin(abs(A([a[0]for a in CASAS])-v[:,0].mean()))
  v[:,0]+=-.12 if i<3 else .12
  v[:,2]+=cuna(i)-.545
  if p['n']=='Lastra de granito':v[:,2]+=.042
  p['v']=v.tolist()
def mueble(t,i):
 x,y,W,D,H,base,a=CASAS[i];cost,sint=cos(a),sin(a);Z=cuna(i)+.079
 def p(X,Y,h):return A([x+X*cost-Y*sint,y+X*sint+Y*cost,Z+h])
 yaw=-math.degrees(a)
 def clavo(q,d,r=.0055,mat='iron'):t.rod('Tachuela',mat,p(*q),p(*d),r,8,tier=1)
 def liston(n,mat,c,dim,**kw):
  t.box(n,mat,p(*c),dim,yaw,**kw)
 def labra(n,mat,c,dim,e=.006,**kw):tabla(t,n,mat,p(*c),dim,e,yaw,**kw)
 def paño(j,z,h,lado,mat):
  # Cada tabla comparte veta a lo largo y mantiene una sola junta en el canto.
  eje=lado%2;w,d=(W,D)if not eje else(D,W);s=1 if lado in (1,2)else -1
  L=w*.5-(.013 if (j+eje)%2 else -.002)
  y1=d/2+.003+rng.uniform(-.002,.002);fondo=d/2-.022
  bis=rng.uniform(.003,.007)
  vs=[(-L,fondo,z),(L,fondo,z),(L,fondo,z+h),(-L,fondo,z+h),
      (-L+.004,y1,z+bis),(L-.004,y1,z+bis),(L-.004,y1,z+h-bis),(-L+.004,y1,z+h-bis)]
  # Redondear el canto superior y prolongar el inferior hasta las esquinas de la caja.
  pts=A([p(s*v,u,k)if eje else p(u,s*v,k)for u,v,k in vs])
  fs=[]
  for ff in CUBE:
   u,v,w=pts[list(ff[:3])]
   fs.append(ff if np.dot(np.cross(v-u,w-u),u-pts.mean(0))>0 else ff[::-1])
  start=rng.uniform(.047,.557)
  if mat=='liquen':
   r=rng.randrange(12)
   coords=[(start+.555*u,(r+.12+.735*(k-z)/h)/13.84)for u,v,k in vs]
  else:
   r=rng.randrange(1,17)
   coords=[((r+.11+.72*(k-z)/h)/18,start+.58*u)for u,v,k in vs]
  if mat=='azul':mat=(pathwin('dz/structures_sakhal/data/wood/wood_planks_blue_co.paa'),pathwin('blt_once_al01/data/blue.rvmat'),1.)
  t.mesh('Duela de colmena',mat,pts,fs,tier=3,uv={j:[coords[k]for k in ff]for j,ff in enumerate(fs)})
 # El cajón interior sostiene la colisión, las caras exteriores entran a media madera.
 liston('Cuerpo del nido','oak',(0,0,H/2),(W-.024,D-.024,H),solid=True,tier=3)
 J=(5,4,4,5,4)[i];alto=H/J
 for j in range(J):
  z=j*alto+.002
  mat=base
  if j==0 or (i+j*3)%7==1:mat='liquen'
  if i==0 and j==2:mat='paint'
  if i==4 and j==0:mat='azul'
  for l in range(4):paño(j,z,alto-.003,l,mat)
  for s in (-1,1):
   for r in (-1,1):
    for k in (0,1):
     v=z+(.188+.502*k)*alto
     if (k+j)%2==0:
      liston('Cola de ensamble','old',(s*(W/2-.013),r*(D/2+.002),v),(.043,.013,.031),tier=2)
     else:liston('Testa de ensamble','plank',(s*(W/2+.004),r*(D/2-.013),v),(.011,.043,.039),tier=2)
    if r<0:clavo((s*(W/2-.046),r*D/2,z+.045),(s*(W/2-.046),r*(D/2+.010),z+.045))
 for j in [1,J-1]:
  h=(j+.45)*alto
  for s in (-1,1):
   labra('Asidero de alza','old',(s*(W/2+.027),0,h),(.052,.302,.058),.012,tier=2)
   for q in (-.10,.10):clavo((s*(W/2+.05),q,h),(s*(W/2+.059),q,h),.007)
  labra('Listón de agarre','timber',(0,-D/2-.023,h),(.283,.044,.038),.008,tier=2)
  liston('Rebaje oscuro','black',(0,-D/2-.005,h-.031),(.202,.004,.03),tier=2)
 if i in (0,2,3):
  for s in (-1,1):
   for f in (-1,1):
    liston('Cantonera de transporte','iron',(s*(W/2-.012),f*(D/2+.012),H-.076),(.046,.009,.147),tier=2)
    liston('Cantonera doblada','iron',(s*(W/2+.012),f*(D/2-.012),H-.076),(.009,.046,.147),tier=2)
 # Tabla de vuelo y reductor metálico con tres ranuras visibles.
 labra('Tabla de vuelo','timber',(0,-D/2-.073,-.049),(.337,.17,.018),.005,tier=3)
 for s in (-1,1):labra('Patín de piquera','paint'if i%2 else 'redwood',(s*.151,-D/2-.073,-.030),(.023,.16,.031),.005,tier=2)
 liston('Piquera oscura','black',(0,-D/2+.028,-.022),(.221,.015,.042),tier=3)
 for q in (-.113,-.069,-.019,.034,.084,.113):liston('Peine de piquera','steel',(q,-D/2-.007,-.014),(.006,.007,.029),tier=1)
 for q in (-1,1):
  liston('Carrera del pie','plank',(q*(W*.38),0,-.061),(.047,D+.017,.035),tier=2)
 # Cada tapa lleva un faldón de madera y un vuelo de cinc plegado, con distintos peraltes.
 rise=[.085,.034,.062,.105,.047][i];L=W/2+.043;E=D/2+.042
 labra('Borde superior','timber',(0,0,H+.019),(W+.06,D+.056,.048),.005,tier=3)
 for j,side in enumerate((-1,1)):
  l,r=sorted((0,side*L))
  def altura(u):return H+.043+rise*(1-abs(u)/L)
  for n,m,d,q,solid in [('Pendiente','old',-.031,0,True),('Bandeja de cinc','steel' if i in (0,1,3)else'iron',0,.013,False)]:
   pts=[p(u,v,altura(u)+h if m!='old' or h==0 else H+.01) for h in (d,q)for u,v in ((l,-E),(r,-E),(r,E),(l,E))]
   t.mesh(n,m,pts,CUBE,solid=solid,tier=3,shift=(i*.47,j*.21))
  liston('Dobladillo de cinc','iron',(L*side,0,H+.027),(.014,E*2,.056),tier=3)
  for v in (-E,E):
   t.span('Faldón de chapa','iron',p(l,v,altura(l)-.007),p(r,v,altura(r)-.007),.019,.048,tier=3)
   clavo((side*L*.78,v,altura(L*.78)),(side*L*.78,v*1.04,altura(L*.78)))
 t.rod('Lomo de cubierta','iron',p(0,-E-.011,H+.05+rise),p(0,E+.011,H+.05+rise),.012,12,tier=3)
 if i==4:
  labra('Placa de reparación','iron',(.183,-D/2-.012,.258),(.144,.012,.159),.005,tier=2)
  for dx in (.134,.239):
   for z in (.195,.31):clavo((dx,-D/2-.014,z),(dx,-D/2-.024,z),.008,'steel')
def fuelle(t,x,y,z):
 # Ahumador de chapa estañada. La protección de alambre abraza el cuerpo sin penetrar las palas.
 torno(t,'Ahumador','aged',x,y,z,[(.071,0),(.084,.007),(.084,.018),(.076,.022),(.076,.184),(.085,.188),(.085,.205),(.080,.215),(.066,.234),(.051,.253),(.034,.267),(.029,.271),(.023,.266),(.024,.243),(.064,.191),(.066,.024)],28,cerrar=True)
 for h in (.045,.156):
  aro(t,'Aro de protección','steel',(x,y,z+h),(0,0,1),.093,.0048,28,6,1)
  t.rod('Anclaje de paleta','iron',(x-.113,y,z+h),(x-.073,y,z+h),.011,12,tier=2)
 for a in np.arange(14)*tau/14:
  u=x+.093*cos(a);v=y+.093*sin(a)
  t.rod('Jaula de ahumador','steel',(u,v,z+.038),(u,v,z+.168),.0024,6,tier=1)
 boca=[(x,y,z+.257),(x,y,z+.272)]+[(x+.085*(1-cos(a)),y,z+.272+.085*sin(a))for a in np.linspace(.10,1.08,9)]
 e=A(boca[-1])+A([.041,0,.022])
 codo(t,'Tobera','iron',boca+[e],.027,18,.003)
 aro(t,'Labio de la boquilla','steel',e,(.041,0,.022),.0255,.0033,18,6,1)
 # Bisagra común de las dos paletas. Cámara de cuero plegada en tres pliegues.
 for l in (0,1):
  a=x-.110-l*.035;b=x-.110-l*.087
  t.span('Paleta del fuelle','oak',(a,y,z+.019),(b,y,z+.212),.013,.126,tier=2)
  for sign in (-1,1):
   t.rod('Remache','aged',(b,y+sign*.044,z+.20),(b+(1-2*l)*.01,y+sign*.044,z+.20),.005,9,tier=1)
 t.rod('Eje del fuelle','steel',(x-.127,y-.066,z+.023),(x-.127,y+.066,z+.023),.013,12,tier=2)
 pts=[];fs=[]
 for j in range(7):
  for h,dir in ((.035,-1),(.198,-1),(.198,1),(.035,1)):
   d=.110+.006+(.035+(h-.019)/.193*.052-.012)*j/6
   pts.append((x-d,y+dir*(.057-.019*(j%2)),z+h+(.012 if h<.10 else -.016)*(j%2)))
  if j:
   for s in range(4):
    a=4*(j-1)+s;b=4*(j-1)+(s+1)%4;fs.append([a,a+4,b+4,b])
 t.mesh('Cámara plegada','coal',pts,fs,tier=2,twosided=True)
def cubo(t):
 # Dos cajas de campo junto a la mesa. Los travesaños sobresalen 23 mm sobre la tabla de la tapa.
 x,y=3.046,-.104;giro=-3
 base=min(cota('AL01',x+a,y+b) for a in (-.263,.263)for b in (-.46,.46))-.001
 caja='dz/gear/camping/wooden_case.p3d'
 apoyo=t.prop(caja,x,y,base,giro,tier=3)
 t.prop(caja,x+.009,y+.011,apoyo,1,tier=3)
 h=apoyo+.2317
 t.prop('bucket',3.053,-.122,h,-56,tier=3)
 t.datos.append(dict(base_caja=base,apoyo_cubo=h))
def detalle(t):
 MAT.update(liquen=('wood/woodboard_03',1.8),solar=('wood/wood_planks_yellow1',1.8))
 z=apoyo(-2.01)
 for q in (-.258,.258):t.prop('long_bench',-2.133,q,z,tier=3)
 z=apoyo(1.58)
 t.prop('dz/structures/residential/misc/misc_woodtable_indoor.p3d',1.705,0,z,90,tier=3)
 for i in range(len(CASAS)):mueble(t,i)
 fuelle(t,-3.432,.239,cuna(0))
 cubo(t)
 # Caja de transporte al pie del banco. Cuatro cuadros extraíbles apoyados en la traviesa.
 x,y=-4.112,.487;z=cota('AL01',x,y)-.003
 tabla(t,'Fondo de alzas','plank',(x,y,z+.023),(.573,.459,.046),.008,solid=True)
 for s in (-1,1):
  tabla(t,'Testero','old',(x+s*.274,y,z+.181),(.026,.459,.289),.005,solid=True)
  tabla(t,'Costado','timber',(x,y+s*.213,z+.181),(.521,.033,.289),.005,solid=True)
 for j in range(4):
  v=y-.145+.087*j
  for s in (-1,1):t.box('Bastidor de cuadro','oak',(x+s*.219,v,z+.186),(.022,.028,.28),tier=2)
  for i in range(4):t.rod('Alambre de cuadro','iron',(x-.219,v,z+.081+.06*i),(x+.219,v,z+.081+.06*i),.0017,5,tier=1)
  tabla(t,'Asa de cuadro','plank',(x,v,z+.343),(.609,.046,.035),.005,tier=2)
 t.datos.append(dict(cunas=[cuna(i)for i in range(5)],colmenas=CASAS))
