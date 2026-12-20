"""Cáscara, suelos y huecos. Eje X hacia el ala de equipajes. Fachada sur hacia el andén."""
from fabrica import *
from sillar import moldura,marco_placa,cruz,jamba_ventana
PISO=.075
LARGO=18.50
SUR=-6.50
NORTE=6.50
ALA=-5.87
NAVE=6.20
MURO=.36
HALL=9.36
COTA=5.89
BAHIA=3.88
ESTE=1
def pared(f,x,X,z,H,ext='revoco',inte='vestibulo',w=MURO,seed=0.,edge='marfil',phys='bricks',dintel=False):
 if X-x<.001 or H-z<.001:return
 f.box(x,X,0,w,z,H,[edge if dintel else None,None,ext,edge,inte,edge],phys,True,seed)
def hueco(f,x,X,z,H,ext,inte,w,seed,base):
 if X-x<.001:return
 pared(f,x,X,-.35,z,ext,inte,w,seed)
 if z>0:f.box(x,X,-.018,w+.018,z-.028,z,'piedra')
 if base:f.box(x,X,-.015,w+.015,H,H+.044,'marfil')
def boveda(f,x,z,r,H,ext='revoco',inte='vestibulo',w=MURO,n=12,seed=0.):
 # Conservar exactamente las dovelas técnicas y las cotas. En el arco de paso
 # el acabado tiene seis juntas intermedias más que la colisión, sin caras duplicadas.
 m=f.m
 def hilada(n):
  vv=np.linspace(pi,0,n+1)
  pts=np.array([x+r*np.cos(vv),z+r*np.sin(vv)]).T
  return zip(pts,pts[1:])
 detalle=(m.lod==1 and r>3)
 for l,d in hilada(n):
  p=[l,d,[d[0],H],[l[0],H]]
  tex=None if detalle else [ext,inte,None,None,None,None]
  f.m.prism(f.p([[a,0,b]for a,b in p]),f.v*w,tex,'bricks',True,seed)
 nv=22 if detalle else n
 for i,(l,d)in enumerate(hilada(nv)):
  pts=[l,d,[d[0],H],[l[0],H]]
  if detalle:
   for profundidad,k,s in [(0,ext,-1),(w,inte,1)]:
    f.face([[a,profundidad,b]for a,b in pts],k,s,seed=seed)
  # Intradós continuo. Proyectar el mismo listón de cal sobre la curva entera.
  u=(i+.0)*pi*r/nv/3.8;v=(i+1.)*pi*r/nv/3.8
  p=coords([[l[0],0,l[1]],[d[0],0,d[1]],[d[0],w,d[1]],[l[0],w,l[1]]])
  m.face(f.p(p),'marfil',f.pt(x,w*.5,z)-f.p(p).mean(0),[[u,.179],[v,.179],[v,.237],[u,.237]])
def sillares(f,x,X,alto=.83):
 if X-x<.01:return
 f.box(x,X,-.091,.011,-.23,alto,'piedra')
 if f.m.lod<=2:f.box(x,X,-.125,-.002,alto,alto+.082,'marfil')
def franja(f,x,X,z,cap=False):
 # Cornisa escalonada, con la banda de sombra y la chapa de remate.
 f.box(x,X,-.24,.006,z-.26,z+.03,'marfil')
 if f.m.lod<=3:
  f.box(x,X,-.128,.01,z-.422,z-.261,'marfil')
  f.box(x-.04,X+.04,-.32,.105,z+.03,z+.129,'pino')
 if f.m.lod==1:f.box(x,X,-.175,.04,z-.482,z-.418,'marfil')
def pilar(f,x,w,h,foot=True):
 if foot and f.m.lod<=2 and abs(abs(x)-1.94)<.001:
  # En la jamba se lee el vuelo sobre el zócalo incluso mirando de frente.
  a=x-w*.66;b=x+w*.66;t=.023
  ring=f.p([(a,-.007,-.19),(a,-.247+t,-.19),(a+t,-.247,-.19),
            (b-t,-.247,-.19),(b,-.247+t,-.19),(b,-.007,-.19)])
  tapa=ring+Z*1.07
  for i in range(5):
   q=coords([ring[i],ring[i+1],tapa[i+1],tapa[i]])
   f.m.face(q,'piedra',q.mean(0)-f.pt(x,-.116,.38))
  for j in [[0,1,2,5],[2,3,4,5]]:f.m.face(tapa[j],'piedra',Z)
 elif foot:f.box(x-w*.66,x+w*.66,-.247,-.007,-.19,.88,'piedra')
 f.box(x-w*.50,x+w*.50,-.175,.01,.88 if foot else h-3.52,h-.36,'marfil')
 if f.m.lod<=2:
  for a,b,W,d in [(h-.92,h-.78,1.10,.217),(h-.75,h-.57,1.20,.238),(h-.55,h-.37,1.30,.273)]:
   f.box(x-w*W/2,x+w*W/2,-d,.005,a,b,'marfil')
  if foot:f.box(x-w*.602,x+w*.602,-.213,-.01,.88,1.048,'marfil')
def corona_sala(f,x,z,r,n,back,sign):
 # Moldura de cal con dos chaflanes. La UV sigue el arco y envuelve ambas
 # aristas con una sola normal por encuentro. Misma luz libre en la jamba.
 if r>3:n=22
 proporcion=.63 if r>3 and sign>0 else 1.
 pasos=np.linspace(0,pi,n+1)
 for i,(a,b) in enumerate(zip(pasos,pasos[1:])):
  t=(a+b)*.5
  def pt(ang,w,h):return [x+cos(ang)*(r+w),back-sign*h,z+sin(ang)*(r+w)]
  def uv(ang,d):return [(r+.09)*ang/3.8,.167+d*.129]
  for w,W,h,H,d,D in [(-.01,.056,-.004,.082,0,.108),(.056,.123,.082,.082,.108,.175),(.123,.19,.082,-.004,.175,.284)]:
   w,W,h,H=w*proporcion,W*proporcion,h*proporcion,H*proporcion
   f.face([pt(a,w,h),pt(a,W,H),pt(b,W,H),pt(b,w,h)],'marfil',-sign,
          [uv(a,d),uv(a,D),uv(b,D),uv(b,d)])
def corona(f,x,z,r,n,back=0,sign=1,extra=True):
 # Piezas del arco de medio punto y la clave sobresaliente.
 if not extra and f.m.lod==1:return corona_sala(f,x,z,r,n,back,sign)
 a=back-sign*.148
 if f.m.lod==1 and sign==1 and extra:
  moldura(f,x,z,r,n)
 else:f.ribbon(x,z,r-.01,r+.19,a,back+sign*.007,'marfil',n,side=-sign)
 if extra and f.m.lod<=2:
  f.section([(x-.110,z+r-.086),(x+.110,z+r-.086),(x+.175,z+r+.356),(x-.175,z+r+.356)],back-sign*.235,back-sign*.004,'marfil')
def portal(f,x,x0,z,H,t,marco='pino',ancho=.106,prof=.08):
 for d in (-1,1):
  u=x+d*x0
  f.box(u-ancho*.5,u+ancho*.5,t-prof*.5,t+prof*.5,z,H,marco)
 f.box(x-x0-ancho*.5,x+x0+ancho*.5,t-prof*.54,t+prof*.54,H,H+ancho,marco)
def fisico_cristal(f,x,X,z,H,y):
 if f.m.lod!=1:return
 f.box(x,X,y,y+.036,z,H,None,'glass_house')
def vidrio(f,x,X,z,H,y,roto=False):
 # Fragmentos superiores. El resto del paño roto queda realmente abierto.
 if roto:
  if f.m.lod!=1:return
  # Dos bordes quebrados y desiguales. Los restos de luna se sujetan al
  # junquillo en toda su longitud, sin dientes periódicos ni islas flotantes.
  roturas=[
   ([(0,.53),(.13,.25),(.19,.28),(.35,.15),(.47,.19),(.73,.085),(.94,.11),(1,.075)],
    [(.72,.055),(.84,.076),(.90,.20),(1,.265)]),
   ([(0,.15),(.28,.11),(.46,.22),(.54,.18),(.74,.46),(.88,.365),(1,.56)],
    [(0,.22),(.14,.08),(.30,.051)]),
   ([(0,.33),(.16,.29),(.22,.18),(.37,.06),(.67,.04),(.89,.15),(1,.23)],
    [(0,.064),(.17,.13),(.36,.03)])]
  sup,inf=roturas[int(abs(x*11+z*2))%len(roturas)]
  for borde,signo,linea in ((H,-1,sup),(z,1,inf)):
   for (u,r),(v,s) in zip(linea,linea[1:]):
    a=x+(X-x)*u;b=x+(X-x)*v
    puntos=[[a,y,borde],[b,y,borde],[b,y,borde+signo*(H-z)*s],[a,y,borde+signo*(H-z)*r]]
    for side in (-1,1):f.face(puntos,'vidrio',side)
 else:
  for side in (-1,1):f.panel(x,X,z,H,y,'vidrio',side)
  fisico_cristal(f,x,X,z,H,y)
def fanal(f,x,z,r,n,side=0):
 # Ventana de luneta con el barrotillo calado y cristales enteros y perdidos.
 l=f.m.lod
 if l>3:
  f.circle(x,z,r,.165,'opaco',n,b=pi)
  return
 y=.166
 if l==1:
  f.ribbon(x,z,r-.104,r+.002,y-.060,y+.048,'pino',n)
  f.ribbon(x,z,r-.104,r+.002,y+.049,y-.060,'pino',n,edge=False,side=1)
  for s in (-.72,-.36,0,.36,.72):
   h=sqrt(1-s*s)*r
   f.box(x+s*r-.024,x+s*r+.024,y-.041,y+.038,z,z+h-.042,'pino')
  for s in (.32,.65):
   a=sqrt(1-s*s)*r-.047
   f.box(x-a,x+a,y-.033,y+.034,z+s*r-.022,z+s*r+.022,'pino')
  f.box(x-r,x+r,y-.06,y+.06,z-.055,z+.055,'pino')
 for sign in (-1,1):f.circle(x,z,r-.045,y+.01,'vidrio',n,side=sign,b=pi)
 if l==1:f.box(x-r*.78,x+r*.78,y+.004,y+.027,z,z+r*.74,None,'glass_house')
def arco_fachada(m,trasera=False):
 l=m.lod
 f=Frame(m,[0,NORTE,0],-U)if trasera else Frame(m,[0,SUR,0])
 m.group='Nave · norte' if trasera else 'Nave · andén'
 r=1.425;zs=5.248
 n=(12,9,7,5,4)[l-1]
 sig=.35 if trasera else .0
 prev=-NAVE
 for i in (-1,0,1):
  x=BAHIA*i
  low=1.06 if trasera else (1.34 if i else PISO)
  pared(f,prev,x-r,-.32,HALL,seed=sig)
  if low>PISO:
   pared(f,x-r,x+r,-.32,low,seed=sig)
   if l<=3:f.box(x-r-.1,x+r+.1,-.135,.425,low-.14,low,'marfil')
  boveda(f,x,zs,r,HALL,n=n,seed=sig)
  if l<=3:
   corona(f,x,zs,r,n)
   portal(f,x,r-.036,low,zs-.08,.151,'pino',.087,.122)
   for d in (-1,1):
    a=x+r*d
    f.box(a-.1+d*.104,a+.1+d*.104,-.125,.037,low,zs,'marfil')
    if l==1:f.box(a-.137+d*.124,a+.137+d*.124,-.180,.02,zs-.186,zs+.011,'marfil')
   if l==1:corona(f,x,zs,r,n,MURO,-1,False)
  fanal(f,x,zs,r,n)
  if i or trasera:
   if l<=2:
    for s in (-.50,0.,.50):
     f.box(x+s*r-.034,x+s*r+.034,.116,.197,low,zs,'pino')
    for s in (2.47,3.737):f.box(x-r,x+r,.124,.198,s-.044,s+.044,'pino')
   if l==1:
    for j in range(4):
     for k,(a,b) in enumerate([(low,2.47),(2.47,3.737),(3.737,zs)]):
      vidrio(f,x-r+j*r*.5,x-r+(j+1)*r*.5,a,b,.177,
             (trasera,i,j,k) in [(True,1,1,2),(False,-1,3,1),(True,0,2,2)])
    f.box(x-r,x+r,.15,.18,low,low+.52,None,'guard')
   elif l<4:vidrio(f,x-r,x+r,low,zs,.177)
   else:f.panel(x-r,x+r,low,zs,.175,'opaco')
  else:
   if l<=3:
    f.box(x-r,x+r,.08,.28,3.28,3.458,'pino', 'wood',True)
    if l<=2:
     for o in (-.89,-.455,0,.455,.89):f.box(o-.026,o+.026,.151,.208,3.44,zs-.04,'pino')
     f.box(-r,r,.125,.23,4.405,4.451,'pino')
    vidrio(f,-r,r,3.458,zs,.19)
    for d in (-1,1):
     f.box(d*(r-.04),d*(r+.10),-.006,.322,.03,3.30,'pino','wood',True)
   if l<=2:
    marco_placa(f)
    f.panel(-1.32,1.32,3.574,3.869,.017,'nombre',uv=rectuv('nombre'))
    f.panel(-1.32,1.32,3.574,3.869,.31,'and',1,uv=rectuv('and')[[1,0,3,2]])
  prev=x+r
 pared(f,prev,NAVE,-.32,HALL,seed=sig)
 if trasera:sillares(f,-NAVE,NAVE)
 else:
  for x,X in [(-NAVE,-r),(r,NAVE)]:sillares(f,x,X)
 for x in (-5.893,-1.94,1.94,5.893):pilar(f,x,.47,HALL if abs(x)>2 else 7.674,True)
 franja(f,-NAVE-.02,NAVE+.02,HALL)
 if l<=3:
  f.box(-NAVE,NAVE,-.137,.01,7.144,7.302,'marfil')
  f.box(-NAVE,NAVE,-.165,.04,8.48,8.61,'marfil')
  if l==1:
    for x in np.linspace(-5.84,5.84,25 if not trasera else 15):
     p=f.p([[x-.121,-.202,8.753],[x-.121,.006,8.753],[x-.121,.006,8.957],[x-.121,-.125,8.957]])
     f.m.prism(p,.242*f.u,['marfil','marfil','marfil',None,None,'marfil'])
 # Placa de friso, también hacia el paseo. Textura de autor sin logos.
 f.box(-5.275,5.275,-.073,-.005,7.43,8.352,'marfil')
 f.panel(-5.15,5.15,7.495,8.30,-.079,'estacion',uv=rectuv('estacion'))
def ventana(f,x,bloqueada=False,id=0):
 l=f.m.lod
 r=.701;low=1.217;head=3.973
 if l>=4:
  f.panel(x-r,x+r,low,head,.059,'persiana',uv=rectuv('persiana'));return
 f.box(x-r-.135,x+r+.135,-.168,.41,low-.135,low,'marfil')
 # El intradós se prolonga desde el guardapolvo hasta el revestimiento interior.
 # Una sola cara por vano, también en las tres ventanas del muro de la plaza.
 a=x-r-.191;b=x+r+.191
 f.box(a,b,-.15,.048,head,head+.191,[None,'marfil','marfil','marfil','marfil','marfil'])
 f.m.face(f.p([[a,-.15,head],[b,-.15,head],[b,MURO,head],[a,MURO,head]]),'marfil',-Z)
 if l<=2:
  f.box(x-r-.237,x+r+.237,-.226,.012,head+.19,head+.262,'pino')
  for d in (-1,1):
   a=x+(r+.073)*d
   if l==1:jamba_ventana(f,a,low,head)
   else:f.box(a-.083,a+.083,-.102,.017,low,head,'marfil')
 if bloqueada:
  tex='tablones' if id in (1,6,9)else 'persiana'
  st=rectuv(tex).copy()
  if id%2:st=st[[1,0,3,2]]
  if id%3==2:
   delta=(st[0,1]-st[3,1])*.122
   st[:2,1]-=delta
  f.panel(x-r,x+r,low,head,.22,tex,uv=st)
  f.box(x-r,x+r,.23,.365,low,head,None,'wood',True)
  if l==1 and id in (1,6,9):
   cruz(f,x,low,head,id)
  return
 else:
  if l==1:
   for j in (-1,1):
    for k,(a,b) in enumerate([(low,2.28),(2.28,3.23),(3.23,head)]):
     vidrio(f,x+(j-1)*r*.5,x+(j+1)*r*.5,a,b,.222,(id,j,k)in [(1,-1,2),(5,1,1),(9,1,0)])
  else:vidrio(f,x-r,x+r,low,head,.221)
 if l<=2:
  # La hoja a 222 mm queda dentro del galce por las dos caras, también en LOD 2.
  portal(f,x,r-.036,low,head-.082,.182,'pino',.095,.138)
  f.box(x-.033,x+.033,.146,.263,low,head,'pino')
  for z in (low,2.28,3.23):f.box(x-r,x+r,.132,.257,z-.039,z+.039,'pino')
def lateral(m,side,back):
 l=m.lod;este=side>0
 mid=(NAVE+LARGO)/2*side
 f=Frame(m,[mid,NORTE,0],-U) if back else Frame(m,[mid,ALA,0])
 m.group=('Equipajes' if este else 'Galería')+(' · fachada norte'if back else ' · fachada sur')
 dx=(LARGO-NAVE)/2
 left=-dx
 seed=(.05 if back else .54)+(.15 if este else 0)
 for j,x in enumerate((-4.194,-1.398,1.398,4.194)):
  a=x-.701;b=x+.701
  pared(f,left,a,-.32,COTA,seed=seed)
  pared(f,a,b,-.32,1.217,seed=seed)
  pared(f,a,b,3.973,COTA,seed=seed)
  ventana(f,x,este,j+4*int(back))
  left=b
 pared(f,left,dx,-.32,COTA,seed=seed)
 sillares(f,-dx,dx)
 pilar(f,(dx-.25)*side*(-1 if back else 1),.47,COTA)
 franja(f,-dx-.06,dx+.06,COTA)
def testero(m,este=False):
 l=m.lod;w=1 if este else -1
 f=Frame(m,[w*LARGO,0,0],V*w)
 m.group='Equipajes · cierre este'if este else 'Plaza · acceso oeste'
 start,end=(ALA,NORTE) if este else (-NORTE,-ALA)
 seed=.21 if este else .77
 if este:
  xs=(-3.75,0.,3.75)
  left=start
  for i,x in enumerate(xs):
   a,b=x-.701,x+.701
   pared(f,left,a,-.32,COTA,seed=seed);pared(f,a,b,-.32,1.217,seed=seed);pared(f,a,b,3.973,COTA,seed=seed)
   ventana(f,x,True,8+i);left=b
  pared(f,left,end,-.32,COTA,seed=seed)
  sillares(f,start,end)
 else:
  x=-4.80;r=1.25
  a=x-r;b=x+r
  pared(f,start,a,-.30,COTA,seed=seed)
  pared(f,a,b,3.214,COTA,seed=seed,dintel=True)
  sillares(f,start,a);sillares(f,b,end)
  left=b
  for j,center in enumerate((-1.69,1.295,4.28)):
   u,v=center-.701,center+.701
   pared(f,left,u,-.32,COTA,seed=seed);pared(f,u,v,-.32,1.217,seed=seed);pared(f,u,v,3.973,COTA,seed=seed)
   ventana(f,center,False,j+8)
   left=v
  pared(f,left,end,-.32,COTA,seed=seed)
  if l<=3:
   for d in (-1,1):
    aa=x+r*d
    f.box(aa+.225*d,aa+.016*d,-.165,.005,.84,3.283,'marfil')
    f.box(aa+.235*d,aa+.006*d,-.194,-.04,-.13,.84,'piedra')
    f.box(aa-.053*d,aa+.07*d,-.037,.395,.035,3.228,'pino','wood',True)
   f.box(a-.225,b+.225,-.16,.045,3.199,3.98,'marfil')
   f.box(a-.30,b+.30,-.256,.08,3.98,4.113,'pino')
   f.panel(a-.137,b+.137,3.34,3.863,-.162,'nombre',uv=rectuv('nombre'))
   f.panel(a+.07,b-.07,3.355,3.77,.369,'salida',1,uv=rectuv('salida')[[1,0,3,2]])
 franja(f,start-.21,end+.21,COTA)
 pilar(f,start+(.212 if este else .085),.42 if este else .201,COTA)
 pilar(f,end-.21,.42,COTA)
def crujias(m):
 l=m.lod
 # Muro medianero de equipajes y frente exterior por encima de las cubiertas laterales.
 f=Frame(m,[NAVE,0.,0.],V)
 m.group='Nave · archivo clausurado'
 pared(f,SUR+MURO,NORTE-MURO,-.26,HALL)
 # Remate del retranqueo en la fachada principal.
 f.box(SUR,ALA,-.038,.37,-.31,HALL,'marfil','bricks',True)
 franja(f,SUR-.243,NORTE+.243,HALL)
 # El gran arco toma el eje de la diagonal y comparte pared con un paso secundario.
 m.group='Nave · arco de la galería'
 f=Frame(m,[-NAVE,0.,0.],-V)
 r=3.19;x=1.59;z=2.40;w=.393
 left=-NORTE+MURO;right=-SUR-MURO
 pared(f,left,-5.226,-.34,COTA,'vestibulo','vestibulo',w)
 pared(f,-5.226,-2.712,3.22,COTA,'vestibulo','vestibulo',w,dintel=True)
 pared(f,-2.712,x-r,-.34,COTA,'vestibulo','vestibulo',w)
 pared(f,x+r,right,-.34,COTA,'vestibulo','vestibulo',w)
 f.box(-ALA,-SUR,-.044,.399,-.31,COTA,'marfil','bricks',True)
 n=(16,12,8,6,4)[l-1]
 boveda(f,x,z,r,COTA,'vestibulo','vestibulo',w,n)
 pared(f,left,right,COTA,HALL,'revoco','vestibulo',w)
 f.box(-ALA,-SUR,-.045,.379,COTA,HALL,'marfil','bricks',True)
 franja(f,-NORTE-.246,-SUR+.246,HALL)
 if l<=2:
  for side in (-1,1):
   v=0 if side==1 else w
   corona(f,x,z,r,n,v,side,False)
   for ix in (-1,1):
    u=x+ix*(r+.11)
    f.box(u-.128,u+.128,v-side*.155,v+side*.008,PISO,z,'marfil')
    f.box(u-.162,u+.162,v-side*.177,v+side*.012,.05,.207,'piedra')
   f.box(-5.379,-2.59,v-side*.14,v+side*.012,3.215,3.379,'marfil')
def suelo(m):
 l=m.lod
 m.group='Vestíbulo · terrazo'
 s=-6.5;n=6.50
 # Piso único en las estancias comunicadas. Unión a testa en los umbrales.
 for x,X,lo,hi in [(-LARGO,-NAVE,ALA,n),(-NAVE,NAVE,s,n)]:
  q=[[x,lo,PISO],[X,lo,PISO],[X,hi,PISO],[x,hi,PISO]]
  if l>=4:m.face(q,'dameros',Z)
  m.roadface(q)
  m.box([x,lo,-.34],[X,hi,PISO-.041],None,'concrete',True)
 def losa(x,X,y,Y,z,h,tex,con_suelo=True,exterior='concrete_ext'):
  # Plano con canto protegido. y → z, Y → h.
  p=coords([[x,y,z],[X,y,z],[X,Y,h],[x,Y,h]])
  m.face(p,tex,Z)
  if con_suelo:
   m.roadface(p,exterior)
   m.prism(p-Z*.042,-Z*.36,None,'concrete')
   for k in range(4):
    a=p[k];b=p[(k+1)%4]
    m.face([a,b,b-Z*.31,a-Z*.31],'piedra',cross(b-a,Z))
 m.group='Plaza · rampa de piedra'
 q=coords([[-20.76,3.2,-.027],[-18.50,3.2,PISO],[-18.50,6.38,PISO],[-20.76,6.38,-.027]])
 m.face(q,'losa',Z);m.roadface(q,'stone_ext')
 m.prism(q-Z*.042,-Z*.36,None,'concrete')
 for i in range(4):
  a=q[i];b=q[(i+1)%4]
  m.face([a,b,b-Z*.29,a-Z*.29],'piedra',cross(b-a,Z))
 m.group='Andén · solera bajo marquesina'
 losa(-8.99,8.99,-8.948,-7.315,-.041,PISO,'losa')
 losa(-8.99,8.99,-7.315,-6.50,PISO,PISO,'losa')
 for side in (-1,1):
  a,b=sorted([side*NAVE,side*8.99])
  losa(a,b,-6.50,ALA,PISO,PISO,'losa')
def base(m):
 suelo(m)
 arco_fachada(m);arco_fachada(m,True)
 for side in (-1,1):
  for back in (False,True):lateral(m,side,back)
 testero(m);testero(m,True)
 crujias(m)
