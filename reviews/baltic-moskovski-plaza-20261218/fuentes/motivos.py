"""Relación entre la geometría, los desagües, las sombras de contacto y la impresión."""
from rasantes import *
from intemperie_zinc import F,ruido,fractal,ejes,escalon,rotura,tono,mezcla,escribir,entero,gradiente,sat,color,caida,modul,juntas,lluvia
import random,gc
# Paramentos de las alas en arquitectura.py y puntos bajos en encuentros.py, en metros.
IMBORNALES=[(-17.386,-6.49,0),(17.386,-6.42,0),(17.386,7.045,0),(-17.386,7.042,0),(-20.026,-2.14,90),(-23.56,2.52,90),(-5.71,-16.28,-7),(3.89,-14.92,-4)]
TAPAS=[(-21.67,-6.28,.315),(-15.53,-15.58,.343),(1.85,-10.51,.287),(3.83,7.2,.262)]
CARRO=(16.73,-7.76,-13.)
URNAS=[(-8.98,-9.66,11.),(6.99,-10.49,19.)]
# Mano y posición de la placa esmaltada, en el terreno a la izquierda de la bajada.
TABLA=(-6.81,-16.21,6.)
JARDIN_Z=.324
ABEDUL_Z=.108
K=ESC
x0,y0=-34.5,12.90
DIM=(4210,5920)
def pixel(x,y):return round((x-x0)*K),round((y0-y)*K)
def imagen_campo(geom):
 img=Image.new('L',DIM[::-1],0)
 d=ImageDraw.Draw(img)
 for pol in sh.get_parts(geom):
  if pol.is_empty or pol.geom_type!='Polygon':continue
  d.polygon([pixel(x,y)for x,y in pol.exterior.coords],1)
  for z in pol.interiors:d.polygon([pixel(x,y)for x,y in z.coords],0)
 return np.asarray(img)
def campo(geom,cap=1.62):
 """Distancia con signo, a ambos lados de los alcorques y de cada curva del perímetro."""
 q=imagen_campo(geom)
 val=np.empty_like(q,dtype=F)
 extra=math.ceil(cap*K)+2
 for j in range(0,len(q),420):
  bajo=max(0,j-extra);alto=min(len(q),j+420+extra)
  p=q[bajo:alto];sub=np.s_[j-bajo:min(j+420,len(q))-bajo]
  out=val[j:j+420]
  out[:]=ndi.distance_transform_edt(p)[sub];out-=ndi.distance_transform_edt(1-p)[sub]
 np.clip(val*(1./K),-cap,cap,out=val)
 return val
def pluma(camino,par):
 im=Image.new('L',DIM[::-1],0)
 pen=ImageDraw.Draw(im)
 for w,o,dif in par:
  for t in camino:
   pts=[pixel(*q)for q in borde(t,o)]
   pen.line(pts,fill=dif,width=max(1,round(w*K)),joint='curve')
 return np.asarray(im,dtype=F)/255
def rodadas():
 # Dos huellas desgastadas por cada acceso, con menor acumulación en el cruce.
 im=pluma([VIA,GIRO],[(.61,-.77,78),(.58,.745,78),(.28,.745,216),(.27,-.773,223)])
 return ndi.gaussian_filter(im,11.)
def alrededor(p,g=0):
 x,y=p[:2];ang=math.radians(p[2] if len(p)>=3 else g)
 return x,y,math.cos(ang),math.sin(ang)
def sombra_apoyos():
 a=Image.new('L',DIM[::-1],0);d=ImageDraw.Draw(a)
 def caja(p,w,t,peso,ofs=0):
  x,y,c,s=alrededor(p)
  d.polygon([pixel(x+u*c-(v+ofs)*s,y+u*s+(v+ofs)*c)for u,v in ((-w,-t),(w,-t),(w,t),(-w,t))],int(peso))
 def circulo(x,y,r,w):
  d.ellipse([pixel(x-r,y+r),pixel(x+r,y-r)],int(w))
 for x,y,g,i in ESPERA:
  caja((x,y,g),1.01,.31,93)
  c,s=math.cos(math.radians(g)),math.sin(math.radians(g))
  for j in (-1,1):caja((x+j*.773*c,y+j*.773*s,g),.087,.34,238)
 for x,y,*_ in LUZ:circulo(x,y,.254,255)
 for x,y,*_ in URNAS:circulo(x,y,.225,224)
 for x,y,g in IMBORNALES:caja((x,y,g),.303,.192,126)
 caja(CARRO,.963,.443,102)
 for i in (-1,1):
  x,y,c,s=alrededor(CARRO)
  for j in (-1,1):circulo(x+i*.681*c-j*.39*s,y+i*.681*s+j*.39*c,.091,229)
 caja(BUZON,.29,.227,207)
 caja(TABLA,.74,.082,98)
 for x,y,rx,ry,ang in [ABEDUL,JARDIN]:
  d.polygon([pixel(*p) for p in oval(x,y,rx+.038,ry+.038,ang).exterior.coords],218)
 for a1,a2,b1,b2 in [(-18.55,18.55,-5.94,6.53),(-6.27,6.27,-6.55,-5.81),(-8.99,8.99,-7.83,-5.84),(-19.55,-18.48,3.21,6.31)]:
  d.rectangle([pixel(a1,b2),pixel(a2,b1)],221)
 v=np.asarray(a,dtype=F)/255
 return .32*ndi.gaussian_filter(v,1.4)+.34*ndi.gaussian_filter(v,6.15)+.43*ndi.gaussian_filter(v,17.4)
def lineal(a,b,p):return a+(b-a)*p
def relieve_registros(x,y,c,h,spec,rug,piedra,ruido):
 # Fundición y corona de hormigón en planta. Las rejillas reciben barras de sección real en el LOD cercano.
 xy=(float(x.min()),float(x.max()),float(y.min()),float(y.max()))
 def region(a,b,t):
  i,j=pixel(a,b);n=round(t*K)
  return (slice(max(0,j-pixel(xy[0],xy[3])[1]-n),max(0,j-pixel(xy[0],xy[3])[1]+n+1)),slice(max(0,i-n),i+n+1))
 for a,b,r in TAPAS:
  if b>xy[3]+.64 or b<xy[2]-.64:continue
  z=region(a,b,.62)
  u=x[z]-a;v=y[z]-b
  mag=np.hypot(u,v)
  veta=ruido[z];cor=piedra[z]
  fund=escalon(r+.07,r+.056,mag+veta*.004)
  rel=mag/r
  diente=np.minimum(modul((v+u)*.707,.064),modul((u-v)*.707,.064))
  liso=escalon(.009,.021,diente)
  borde=np.minimum(abs(rel-1.),abs(rel-.86))
  raya=escalon(.030,.012,borde)
  costilla=(rel<.8)*(rel>.28)*(1.-liso)
  anillo=escalon(.79,.81,rel)*escalon(.844,.826,rel)+escalon(.030,.012,abs(rel-.28))
  base=tono(color([63,57,51]),veta*12+cor*14+13*costilla-41*raya+17*anillo)
  tapa=mezcla(base,tono(color([111,104,89]),13*veta+10*cor),escalon(.992,1.057,rel))
  c[z]=mezcla(c[z],tapa,fund)
  h[z]=lineal(h[z],.32*costilla-.76*raya+.42*anillo+.075*veta+.04*cor+.38,fund)
  spec[z]=lineal(spec[z],14+veta*2.2+costilla*8,fund);rug[z]=lineal(rug[z],.68+veta*.035,fund)
 for a,b,g in IMBORNALES:
  if b>xy[3]+.55 or b<xy[2]-.55:continue
  z=region(a,b,.52);u=x[z]-a;v=y[z]-b
  t=math.radians(g)
  u,v=np.abs(u*cos(t)+v*sin(t)),np.abs(-u*sin(t)+v*cos(t))
  m=escalon(.012,-.002,np.maximum(u-.286,v-.168))
  grid=escalon(.011,.002,modul(u-.0255,.051))
  ar=escalon(-.006,.002,np.maximum(u-.254,v-.139))
  apoyo=escalon(.018,.006,v)
  hi=np.maximum.reduce((ar,grid,apoyo))
  metal=tono(color([27,25,22]),ruido[z]*7+hi*(41+piedra[z]*9))
  c[z]=mezcla(c[z],metal,m)
  h[z]=lineal(h[z],-.65+hi*.89+.04*ruido[z],m)
  spec[z]=lineal(spec[z],6+hi*14,m)
