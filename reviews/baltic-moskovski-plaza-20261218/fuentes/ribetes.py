"""Juntas vivas, limos y hojas pequeñas retenidas contra los bordes de la plaza."""
from motivos import *
MANCHAS=[(-14.86,-6.29,-4,4),(-13.29,-6.27,0,3),(-12.512,-7.03,0,5),(-10.166,-6.27,5,2),
  (9.384,-7.04,9,3),(12.51,-6.24,-3,6),(15.64,-6.29,-7,4),(18.74,-6.15,81,5),
  (-3.97,-13.294,9,2),(4.692,-10.166,1,2),(-7.82,-12.512,91,5),(8.604,-10.948,16,5),
  (-12.513,-10.17,-74,3),(-10.94,-12.512,2,4),(14.858,-14.076,-22,4),(6.256,-13.296,1,4),
  (-18.98,-.10,89,6),(-18.78,-3.34,87,6),(-19.16,7.83,71,3),(-19.42,6.52,-21,4),
  (-22.44,-17.83,-55,4),(-24.16,-18.80,11,3),(-26.01,-20.61,12,2),
  (18.71,1.41,82,4),(18.62,5.48,92,7),(-8.57,6.65,7,5),(-14.87,6.76,4,4),
  (17.21,6.76,9,6),(1.72,6.72,0,3),(10.61,6.77,1,4)]
def alinear(x,y):
 # Ejes del despiece de piedra_calle.py, incluidos la acera oblicua y el quiosco.
 if (x<-22.9 and y<-5.86) or (x<-18.8 and -7.8<y<3.12):
  eje0=A([.878,-.48]);eje1=A([.48,.878]);org=A([-25.8,-1.62])
  paso=(.391,.391 if y<-5.86 and x<-22.9 else .782)
 elif x>18.48 and y>-5.9:
  eje0=A([0,1.]);eje1=A([1.,0]);org=A([18.50,0]);paso=(.391,.782)
 else:
  eje0=A([1.,0]);eje1=A([0,1.]);org=A([0.,-7.82])
  paso=(.391 if y>5.86 and x>-18.44 else .782,.782)
 p=A([x,y]);su=(p-org)@eje0;sv=(p-org)@eje1
 h,w=paso
 dx=round(su/h)*h-su;dy=round(sv/w)*w-sv
 for dc,e in sorted([(dx,eje0),(dy,eje1)],key=lambda a:abs(a[0])):
  if abs(dc)<.24:
   q=p+dc*e/(e@e)
   yield q[0],q[1],math.atan2(e[0],-e[1])
@lru_cache(1)
def mechones():
 # Abrazar la costura, evitando la calzada, las bandas de canto y la huella de paso.
 rng=np.random.default_rng(85530)
 g=planta();losa=g['losa'];fuera=g['rodada'].buffer(.325)
 prev=[]
 for x,y,giro,n in MANCHAS:
  for _ in range(n):
   a=math.radians(giro)
   dx=rng.uniform(-.305,.305);dy=rng.uniform(-.052,.052)
   for u,v,az in alinear(x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a)):
    pt=sh.Point(u,v)
    if not losa.contains(pt)or fuera.contains(pt):continue
    if losa.boundary.distance(pt)<(.214 if v<5.70 and u<18.12 else .066):continue
    if v<-16. and u<-20 and g['ronda'].distance(pt)<.44:continue
    if abs(u)<4.4 and -13.27<v<-8.9:continue
    if any((u-a0)**2+(v-b0)**2<.048**2 for a0,b0,*_ in prev):continue
    k=int(rng.choice([0,2,1,1,3,7,12,13,14,15]))
    altura=rng.uniform(.076,.171) * (1 if v>-7 or u<-18 else .8)
    prev.append((u,v,az,altura,k,rng.uniform(.67,1.19),rng.uniform(-.205,.205)))
    break
 return prev
def menudos():
 # El relieve y el color se pintan en metros reales antes del desempaquetado del atlas.
 rng=random.Random(310117)
 raices=Image.new('L',DIM[::-1]);hojas=Image.new('L',DIM[::-1])
 d=ImageDraw.Draw(raices);b=ImageDraw.Draw(hojas)
 for x,y,az,h,k,_,_ in mechones():
  v=h*.57
  d.line([pixel(x+cos(az)*v*a,y+sin(az)*v*a) for a in (-1,1)],rng.randint(182,241),width=rng.randint(3,5))
 def mancha(x,y,r):
  d.ellipse([pixel(x-r,y+r),pixel(x+r,y-r)],rng.randint(89,184))
 # Restos del otoño en reparos de las dos fachadas y en la salida de los imbornales.
 def hoja(x,y):
  a=rng.uniform(-pi,pi);t=rng.uniform(.024,.068)
  m=rng.uniform(.26,.55);u=A([cos(a),sin(a)])*t;v=A([-sin(a),cos(a)])*t*m
  pos=A([x,y])
  puntos=[[1,0],[.28,1],[-.65,.8],[-1.,0],[-.62,-.68],[.14,-1]]
  b.polygon([pixel(*(pos+f*u+g*v))for f,g in puntos],rng.randint(37,254))
 for x,y,g,ax,ay,n in [
  (-10.95,-11.16,0,1.56,1.56,170),(11.27,-12.97,-7,3.55,1.8,94)]:
  fi=math.radians(g)
  for _ in range(n):
   ang=rng.choice([.4,.95,1.55,1.94,3.12,4.21])+rng.gauss(0,.177)
   extra=rng.expovariate(3.1)
   u=(ax+extra)*cos(ang);v=(ay+extra)*sin(ang)
   px=x+u*cos(fi)-v*sin(fi);py=y+u*sin(fi)+v*cos(fi)
   if rng.random()<.14:mancha(px,py,rng.uniform(.02,.115))
   hoja(px,py)
 for x,y,w,h,n in [
  (-24.38,4.41,.2,1.3,36),(-23.92,1.43,.34,.19,24),(-27.53,-19.8,1.25,.25,47),
  (-18.91,-2.61,.14,1.82,44),(16.98,-7.71,1.13,.37,40),(6.31,7.33,2.4,.39,61),
  (-11.21,6.89,3.44,.35,76),(-6.31,-16.31,.45,.66,56),(-2.51,-17.61,.28,.96,31),
  (-7.16,-12.82,.38,.76,21),(-12.2,-6.29,1.52,.23,50),(5.09,-14.11,.26,.23,27)]:
  for _ in range(n):
   px=rng.gauss(x,w);py=rng.gauss(y,h)
   if rng.random()<.14:mancha(px,py,rng.uniform(.02,.06))
   hoja(px,py)
 for x,y,g in IMBORNALES:
  for _ in range(8):hoja(rng.gauss(x,.21),rng.gauss(y,.17))
 return np.asarray(raices),np.asarray(hojas)
