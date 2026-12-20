"""Pequeñas escenas domésticas. Los huecos en la linde se dejan abiertos por diseño."""
from villas_b import *
# Un término por vivienda en orden de calle. Mayúscula para el costado derecho, minúscula para el otro.
# R cerca, P banco, L leña corta, T mesa, G gallinero, A acopio, D perro, B barril y C cajas.
PATIOS={
 '0089':'Rp t Lb','0086':'gR P a lB','0085':'pC rb D l','0000':'pR A cl',
 '0100':'br L p','0103':'-','0096':'P d rl','2124':'bA Rc p',
 '0092':'pr a G lB','0095':'aR D g','2339':'lb C rP','0318':'cR t l',
 '0104':'L bp','0001':'pR lc','0004':'B D pr','0126':'cr B lP','0105':'tR L d',
 '0109':'Gr p T','0489':'c B rp','0129':'p aB','0088':'Rp t D','0110':'cl R g',
 '0164':'a rP D','0185':'D Lr g','0342':'bP l','0186':'p tR L','2648':'G L bR',
 '0197':'Cr L d','0317':'lr C a','0266':'A pr L','0098':'d Lr','0142':'P bl',
 '0910':'l rD','1033':'ar p','1883':'P L','1085':'aB rL','1684':'L d',
 '0295':'bc Rl','2405':'gR a','2525':'D gr','2623':'lp a','1078':'lR D',
 '0273':'G tR','0708':'a rP'}
assert set(PATIOS)=={k[1:]for k in BARRIO}
CENTROS={Path(n).stem:n for n in N if n.startswith('dz/structures/')}
def modelos(codigo,seed):
 azar=np.random.default_rng(seed)
 nombre=lambda key:'misc_'+key
 def una(q):return str(azar.choice(q))
 if codigo=='P':return [(nombre(una(['bench1','bench2','bench3'])),0.,0.,0.)]
 if codigo=='T':return [('misc_table_camp',0,0,0),('misc_bench3',.08,1.16,178),('misc_bench3',-.13,-1.13,4)]
 if codigo=='G':return [('misc_chickencoop',.0,.0,8.)]
 if codigo=='D':return [('misc_doghouse',0.,0.,-13.)]
 if codigo=='C':return [('misc_boxwooden',0.,0.,-7.),('misc_barrelempty',1.31,.04,79.)]
 if codigo=='B':return [('misc_barrelempty',0,0,float(una([10.,29.,69.])))]
 if codigo=='A':return [('misc_woodreserve',0.,0.,0.),('misc_woodblock',1.41,.84,19.)]
 if codigo=='L':return [('misc_woodpile1',0.,0.,1.),('misc_woodblock',1.04,-.54,-32.)]
 if codigo=='R':
  if seed%3==0:return [('wall_wood2_5',0,-2.62,90),('wall_wood2_5_d',.07,2.58,91)]
  if seed%3==1:return [('wall_woodvil_4',0,-2.09,90),('wall_woodvil_4_2',.04,2.1,91)]
  return [('wall_woodvil_4_2',0,-4.21,92),('wall_woodvil_4',.07,0.,90),('wall_woodvil_4',.11,4.21,89.)]
 raise ValueError(codigo)
def calcular_obj(nombre,xz,a):
 n=CENTROS[nombre];f=forma(n);fence=nombre.startswith('wall_')
 v=np.vstack((f.v['G'],f.v['V']))
 centro=.5*(f.aabb()[0,::2]+f.aabb()[1,::2])
 pies=f.v['V'];pies=pies[pies[:,1]<(.14 if fence else pies[:,1].min()+.076)]
 pts=np.array(sh.convex_hull(sh.multipoints(pies[:,::2])).envelope.exterior.coords)[:-1]
 px=np.vstack([pts,centro]);en=px-centro
 yy=cot(xz+en@giro(a),H)
 # Enseres con pendientes suaves. Los postes hincados de las cercas se mantienen verticales.
 co=np.linalg.lstsq(np.c_[en,np.ones(len(en))],yy,rcond=None)[0]
 if fence:
  if np.ptp(yy)>.26:return
  orient=mat(a);h=co[2]-.026
 else:
  if dist(co[:2])>.112:return
  orient=mat(a,float(np.rad2deg(np.arctan(co[1]))),float(np.rad2deg(np.arctan(co[0]))))
  pie=pies.copy();pie[:,::2]-=centro
  rot=pie@orient
  deber=cot(xz+rot[:,::2],H)-rot[:,1]
  h=float(deber.max()-.012)
  if nombre=='misc_chickencoop':h=co[2]-.024
  elif h-co[2]>.042 or h-co[2]<-.055:return
 o=np.array([xz[0],h,xz[1]])-np.array([centro[0],0.,centro[1]])@orient
 m=f.matrix(o,orient)
 g=sh.convex_hull(sh.multipoints(np.vstack([f.mundo(m,x)[:,::2]for x in ('G','V')]))).simplify(.01)
 return g,dict(path=n,sha=f.sha,matrix=m,uso=nombre)
def postura(d,cod,seed):
 t=d['tipo'];theta=FRENTE[t[1:]]+d['angulo'];ori=giro(theta)
 v=(casa(d).exterior.coords-np.array(d['p']))@ori.T
 p0,q0=v.min(0);p1,q1=v.max(0);cx,cz=.5*(v.min(0)+v.max(0))
 azar=np.random.default_rng(seed);code=cod.upper()
 for lado in ([1,-1]if cod.isupper()else[-1,1]):
  extremo=p0 if lado<0 else p1
  for k in range(7):
   if code=='P':
    p=extremo-lado*azar.uniform(1.,3.55)
    z=q1+azar.uniform(1.34,2.21);ang=azar.uniform(-10,10)
   elif code=='R':
    p=extremo+lado*azar.uniform(2.4,5.6)
    z=cz+azar.uniform(-1.6,3.8);ang=azar.uniform(-4.2,4.2)
   elif code in ('G','T'):
    p=extremo+lado*azar.uniform(2.63,5.8)
    z=cz+azar.uniform(-4.3,1.6);ang=azar.uniform(-45.,45.)
   elif code in ('L','A'):
    p=extremo+lado*azar.uniform(1.4,2.21)
    z=cz+azar.uniform(-2.2,2.36);ang=azar.uniform(-6.,6.)
   else:
    p=extremo+lado*azar.uniform(1.62,3.62)
    z=q1+azar.uniform(-3.52,.62);ang=azar.uniform(-55.,55.)
   yield origen(d)+np.array([p,z])@ori,theta+ang,lado,k
