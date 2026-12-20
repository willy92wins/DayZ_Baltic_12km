"""Recepción de madera, lado de clasificación y retorno de los operarios."""
from capitania import foco
from mobiliario import *
def tabla(f,x,w,y,d,z,h,n):
 # Fibra longitudinal en tabla, sección de testa en sus extremos (+X y -X).
 trama='pino' if (n*17)%7>=2 else 'tablilla'
 if f.m.lod==1:
  f.box(x,x+w,y,y+d,z,z+h,[trama,trama,trama,'corte',trama,'corte'],seed=210+n)
 else:f.box(x,x+w,y,y+d,z,z+h,trama,seed=210+n)
def paquete(m):
 f=m.sitio('Paquete de pino escuadrado',11.608,-9.484,-3.3)
 # Descansa sobre tres madres independientes para no dejar en el aire el extremo que sobrepasa el hormigón.
 for x in (-2.135,-.034,2.079):
  h=min(m.asentado(f,x,y,.058)for y in (-.653,0,.653))
  f.box(x-.088,x+.088,-.659,.669,h,.146,'tablilla','wood',True)
 f.box(-2.992,2.991,-.588,.588,.146,1.036,None,'wood',True)
 r=np.random.default_rng(283)
 g=m.lod
 for j in range(9 if g==1 else 3 if g==2 else 1):
  z=.146+j*(.099 if g==1 else .297)
  n=6 if g==1 else 3 if g==2 else 1
  for i in range(n):
   y=-.588+i*1.176/n
   tabla(f,-3+r.uniform(-.041,.051),6+r.uniform(-.026,.018),y,1.176/n-.006,z,.891/(9 if g==1 else 3 if g==2 else 1),6*j+i)
 for x in (-2.195,.089,2.201):
  for s in (-1,1):
   f.box(x-.028,x+.028,.59*s-.009,.59*s+.009,.135,1.043,'negro')
  f.box(x-.028,x+.028,-.597,.597,1.035,1.046,'negro')
  if g<=2:
   f.box(x-.057,x+.059,-.612,-.598,.646,.705,'herrumbre')
   f.box(x-.027,x+.036,-.616,-.612,.661,.691,'cal')
 if g<=3:
  f.box(-1.171,-.517,-.604,-.579,.523,.736,'lamas')
  f.panel(-1.164,-.524,.529,.73,-.609,'madera')
  # Placa sujeta a dos tacos clavados sobre las testas de longitud desigual.
  t=f.sub(x=3.077,a=pi*.5)
  for e in (-.343,.333):
   t.box(e-.042,e+.042,.009,.146,.309,.553,'tablilla')
   if g==1:
    for z in (.343,.51):t.tube((e,-.014,z),(e,.031,z),.014,'negro',6)
  t.box(-.436,.436,-.003,.016,.285,.58,'lamas')
  t.panel(-.422,.422,.298,.566,-.006,'madera')
 if g<=2:
  for i,(x,y,a,l)in enumerate([(-.32,.006,.034,3.52),(-.116,-.284,-.014,3.32),(.366,.329,.096,3.824)]):
   tabla(f.sub(x,y,1.046,a),-l/2,l,-.087,.174,0.,.052,62+i)
  tabla(f.sub(.237,-.097,1.098,-.204),-1.11,2.22,-.077,.154,0.,.047,70)
def banco(m):
 f=m.sitio('Mesa de cubicación',-12.324,-8.51,.7)
 g=m.lod
 for x in (-.884,.884):
  for y in (-.311,.312):
   z=m.asentado(f,x,y,.076)
   f.box(x-.049,x+.049,y-.049,y+.049,z,.944,'lamas','wood',True)
  f.box(x-.045,x+.045,-.331,.334,.16,.238,'tablilla')
 f.beam((-.894,.31,.16),(.887,.31,.835),.068,.086,'lamas')
 for y in (-.332,.332):
  f.box(-1.037,1.037,y-.032,y+.032,.748,.901,'lamas')
 f.box(-1.087,1.087,-.442,.441,.897,.969,None,'wood',True)
 if g<=2:
  for i in range(4):tabla(f,-1.092,2.187,-.442+.221*i,.218,.901,.068,i+6)
 else:f.box(-1.087,1.087,-.442,.441,.901,.969,'tablilla')
 r=f.sub(-.054,.358,0,-.015)
 for x in (-.832,.832):r.box(x-.034,x+.034,-.039,.042,.965,2.041,'lamas','wood',True)
 r.box(-.921,.921,-.086,-.035,1.366,2.029,'lamas','wood',True)
 r.panel(-.901,.901,1.38,2.011,-.091,'mesa')
 r.box(-.963,.974,-.241,.096,2.041,2.096,'esmalte',shadow=True)
 if g<=2:
  # Vara de medir y mordazas del calibre. Tarjeta de control bajo el pisapapeles.
  f.box(-.953,.063,-.183,-.122,.971,1.008,'ocre')
  for x in (-.914,-.273):
   f.box(x-.02,x+.021,-.384,-.073,.969,1.013,'negro')
   f.tube((x,-.151,1.012),(x,-.151,1.027),.015,'herrumbre',6)
  v=f.sub(.545,-.029,.969,-.271)
  v.box(-.135,.135,-.172,.177,0,.02,'esmalte')
  m.face(v.p([[-.109,-.13,.023],[.119,-.13,.023],[.119,.14,.023],[-.109,.14,.023]]),'papeleta',UP)
  v.box(-.082,.071,.104,.137,.021,.036,'negro')
  if g==1:
   for j in range(20):
    x=-.893+.046*j
    f.box(x-.003,x+.003,-.18,-.147 if j%5==0 else -.162,1.008,1.011,'goma')
   f.tube((.217,.114,.977),(.288,-.106,.977),.007,'ocre',6)
   f.tube((.288,-.106,.977),(.293,-.128,.977),.007,'tablilla',6,.001)
   for x in (-.866,.866):
    for h in (1.411,1.99):r.tube((x,-.113,h),(x,-.086,h),.017,'negro',6)
 # Palastro de protección. El brazo termina antes de la senda.
 f=m.sitio('Tope de clasificación',-14.494,-10.452,-5.7)
 for x in (0.,1.649):
  h=m.asentado(f,x,0,.164)
  f.box(x-.127,x+.127,-.127,.127,h,.133,'canto','concrete',True)
  f.tube((x,0,.131),(x,0,.843),.069,'negro',8)
  f.box(x-.059,x+.059,-.059,.059,.133,.843,None,'metalplate',True)
  if m.lod<=2:f.tube((x,0,.626),(x,0,.816),.071,'ocre',8)
 f.box(-.11,1.748,-.124,-.031,.561,.719,'herrumbre','metalplate',True)
 if g<=3:
  for i in range(7):
   x=-.077+i*.251
   f.face([(x,-.127,.571),(x+.129,-.127,.571),(x+.203,-.127,.708),(x+.074,-.127,.708)],'ocre')
def bobina(m):
 f=m.sitio('Bobina de cable',-16.021,-3.82,96)
 l=m.lod
 n=20 if l==1 else 12 if l==2 else 8
 c=min(m.asentado(f,x,y,.016)for x in (-.34,.34)for y in (-.34,.34))
 perfil(f,0,0,[(c,.484),(.075,.484),(.075,.277),(.643,.277),(.643,.481),(.739,.481)],['pino','corte','goma','corte','pino'],n)
 f.box(-.327,.327,-.348,.348,c,.727,None,'wood',True)
 if l<=2:
  for i in range(13 if l==1 else 5):
   z=.076+.043*i if l==1 else .076+.108*i
   perfil(f,0,0,[(z,.294),(z+.016,.31),(z+.042 if l==1 else z+.098,.296)],'goma',n,False)
  perfil(f,0,0,[(.735,.139),(.753,.141),(.763,.066)],['herrumbre','negro'],12)
  f.tube((0,0,.761),(0,0,.765),.05,'goma',10)
  for t in (0.,pi/2,pi,pi*1.5):
   u=f.sub(a=t)
   u.tube((.204,0,.736),(.204,0,.758),.023,'negro',6)
  # Extremo del cable suelto, sin cruzar el acceso.
  pts=[(-.3,0,.275),(-.323,-.262,.232),(-.43,-.427,.118)]
  for x,y in [(-.68,-.404),(-.947,-.326),(-1.267,-.264),(-1.417,-.322)]:
   pts.append((x,y,m.asentado(f,x,y,0)+.023))
  arco_tubo(f,pts,.024,'goma',6)
  f.tube(pts[-1],(-1.476,-.356,pts[-1][2]),.017,'herrumbre',5)
def retorno(m):
 f=m.sitio('Suministros de los operarios',-2.582,7.791,183)
 for x in (-.71,.711):
  z=min(m.asentado(f,x,y,.043)for y in (-.448,.448))
  f.box(x-.078,x+.078,-.455,.46,z,.111,'tablilla','wood',True)
 caja_embalada(f.sub(z=.11),1.955,.86,.682,'numeros',True,'tablilla','pino')
 if m.lod<=2:
  # Cubierta que se ha soltado por una esquina. Listón y cuñas usados.
  for x in (-.715,.627):f.box(x-.045,x+.045,-.382,.382,.791,.829,'tablilla')
  for i in range(5):tabla(f,-.982,1.976,-.451+.177*i,.168,.829,.039,84+i)
  tabla(f.sub(.13,.01,.867,.246),-.562,1.124,-.041,.082,0,.066,89)
  for i in (0,1):
   h=f.sub(-.449+i*.277,.199,.868,.23+i*.18)
   h.section([(-.115,.0),(.115,.0),(.115,.118)],-.07,.07,'pino')
def astillas(m):
 if m.lod>2:return
 rng=np.random.default_rng(1263)
 for i,(x,y)in enumerate([(11.21,-10.51),(13.79,-10.37),(14.698,-9.991),(9.328,-10.512),(-10.52,-8.46),(-11.56,-9.243)]):
  f=m.sitio('Despuntes %d'%i,x,y)
  for j in range(8 if m.lod==1 else 3):
   u,v=rng.normal(0,[.297,.214])
   a=rng.uniform(-1,1)*2.1;w=rng.uniform(.081,.35);d=rng.uniform(.016,.047)
   p=f.sub(u,v,0,a)
   xj,yj,_=p.o
   if patio().distance(sh.Point(red(m.k,[xj,yj])))<.436:continue
   z=min(m.asentado(p,x1,0,.006)for x1 in (-.5*w,.5*w))
   p.section([(-w*.5,z),(w*.48,z+.001),(w*.41,z+rng.uniform(.014,.039)),(-w*.21,z+.014)],-d*.5,d*.5,'pino' if i%2 else'tablilla')
def patio_carga(m):
 paquete(m);banco(m);bobina(m);retorno(m)
 foco(m,-10.175,-9.63,-72,4.923)
 f=m.sitio('Peligro de cargas',14.264,-8.056,16)
 letrero(f,1.169,.701,1.767,'riesgo','negro',1,'herrumbre')
 astillas(m)
