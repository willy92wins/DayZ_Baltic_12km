"""Materiales pequeños originales de la plaza. Banco, ferretería, albardillas y rótulos propios."""
from motivos import *
from intemperie_zinc import imprimir
from PIL import ImageFont
N='ornato'
BANDAS={
 'lamas':(0,272,4.35,.49),
 'esmalte':(272,448,3.55,.37),'herrumbre':(448,576,3.13,.37),'negro':(576,688,3.65,.29),
 'canto':(688,854,4.4,.51),'cantera':(854,1024,4.87,.52),
 'tierra':(1024,1416,3.68,1.67),'azul':(1416,1544,2.50,.24)}
ETIQUETAS={'ciudad':(7,1555,1153,1776),'embarque':(7,1796,1153,2037),'correos':(1173,1558,1580,1846),
 'placa':(1174,1864,1579,2037),'carton':(1593,1558,2038,1820),'licencia':(1594,1837,1832,2037),
 'opalina':(1849,1836,2037,2037)}
def lerp(a,b,f):return a+(b-a)*f
def lamas(s):
 r=np.random.default_rng(55193);X,Y=ejes(s);i=np.floor(Y/68)
 gr=r.standard_normal(s,dtype=F)
 veta=ruido(r,s,130,2.23);hilo=ruido(r,s,22,2.6)
 man=fractal(r,s,[(140,.48),(48,.36),(21,.27),(8,.18),(4,.16)])
 p=ruido(r,s,3.16)
 e=modul(Y,68.)/34.
 ola=ruido(r,s,95,13);fallo=escalon(.38,1.37,ola+.41*man+.15*veta+.19*p-.52*e+.14*gr)
 anillo=np.sin(.83*Y+2.17*np.sin(.018*X+.04*Y+i*3.)+veta*.40+ola*1.76)
 astilla=escalon(.37,.84,veta*.44+gr*.13+.228*hilo+.16*anillo+.67*ola+.4*man-.51*e)
 pintura=escalon(.26,.64,man+.33*ola+e*.49+.24*hilo+.14*gr+.22*p+.14*i-.47)
 madera=tono(color([129,97,69]),15.*veta+9.*hilo+6*gr+7*anillo+9.*man+9.*p)
 madera=mezcla(madera,tono(color([135,122,102]),7*gr+10*veta),astilla*.84)
 verde=tono(color([47,81,69]),gr*7+man*16+hilo*6+5*ola+9*i)
 c=mezcla(madera,verde,(i<3)*pintura*(1-astilla))
 c=tono(c,-12.*caida(e,.18)+9.*fallo-16.*astilla+rotura(s,123,6,.45)*-9.)
 altura=.12*gr+.125*veta+.064*anillo+.047*hilo-.22*astilla+.23*pintura+.073*p
 return c,altura,sat(.78+.05*man-.031*pintura),sat(.42+.09*pintura)*19.
def hierro(s,j):
 r=np.random.default_rng(71840+j)
 X,Y=ejes(s);g=r.standard_normal(s,dtype=F);a=ruido(r,s,2.7)
 man=fractal(r,s,[(114,.49),(42,.33),(17,.28),(5,.21),(2.6,.18)])
 h=fractal(r,s,[(45,.55),(21,.36),(7,.33),(3,.22)])
 pie=escalon(.75,.0,Y/s[0]);ox=escalon(1.025,1.36,h+.38*man+.122*g+pie*.18+(.837 if j==1 else 0))
 cor=escalon(.56,1.14,man-.3*h+.27*a+.17*g)
 fundo=([38.,64.,59.],[71.,58.,45.],[39.,42.,40.],[29.,62.,88.])[j]
 c=tono(color(fundo),a*4.5+g*3.88+8*man+13*h+cor*13)
 c=mezcla(c,tono(color([110.,65.,36.]),12*man+15*h+11*g+8*a),ox)
 c=tono(c,-11*escalon(.87,1.22,h+.27*man+.14*g)*(1.-ox)+cor*7)
 alt=.086*g+.065*a+.09*man+.21*h-.32*ox+.049*cor
 return c,alt,sat(.52+.20*ox+.094*man+.12*cor),np.clip(31+6*man-18*ox,2.,48.)
def piedra(s,j):
 r=np.random.default_rng(117513+j)
 g=r.standard_normal(s,dtype=F);a=ruido(r,s,2.14)
 x,y=ejes(s)
 p=fractal(r,s,[(297,.41),(97,.41),(21,.38),(7,.20),(2.32,.27)])
 sal=escalon(.856,1.718,g*.3+.55*a+p*.56)
 bordo=caida(modul(y,s[0]),24)
 mm=escalon(.63,1.32,-p*.86+.16*g+.18*a+bordo*.23)
 d=rotura(s,90012+j,8,.65)
 c=tono(color(([129,119,107.],[127,127,120.])[j]),p*15.+a*9.3+g*9.+sal*21.-d*44.-9.*bordo+4.4*np.sin(y*.043))
 c=mezcla(c,tono(color([64,70,43]),a*11+g*16),mm*.61)
 return c,.24*p+.121*g+.11*a-.44*d+sal*.126,sat(.855+p*.05),4.2+1.6*p
def humus(s):
 r=np.random.default_rng(60006)
 x,y=ejes(s);g=r.standard_normal(s,dtype=F);a=ruido(r,s,3.)
 m=fractal(r,s,[(67,.55),(23,.47),(8,.31),(4,.2),(2.6,.14)])
 hojas=Image.new('L',s[::-1]);l=ImageDraw.Draw(hojas)
 for i in range(791):
  cx=r.uniform(0,s[1]);cy=r.uniform(0,s[0]);rad=r.uniform(3.,11.3)
  ang=r.uniform(0,6.284)
  pl=[(cx+rad*(u*cos(ang)-v*sin(ang)),cy+rad*(u*sin(ang)+v*cos(ang)))for u,v in ((-1,0),(-.32,.37),(.26,.38),(1,0),(.31,-.42),(-.31,-.35))]
  l.polygon(pl,int(r.integers(30,232)))
 fl=np.asarray(hojas,dtype=F)/255.
 pied=escalon(.73,1.442,m*.36+.28*g+.44*a)
 c=tono(color([76,65,46]),a*12+g*11+16*m+pied*18)
 c=mezcla(c,tono(color([76,85,40]),12*g+11*a+13*m),escalon(.29,1.16,-.7*m+.14*a+.18*g))
 c=mezcla(c,tono(color([154,113,58]),17*g+14*a+12*m),fl)
 return c,.3*g+.37*a+.46*m+.42*fl+pied*.28,sat(.88+.04*a),np.maximum(1.,4.+1.2*g)
def etiquetas(s):
 r=np.random.default_rng(411)
 azul=(29,57,76);oro=(204,177,106);lig=(224,216,190);osc=(44,47,40)
 im=Image.new('RGB',s[::-1],azul);d=ImageDraw.Draw(im)
 def rot(x,y,t,k,ink=lig,f='arialbd'):
  d.text((x,y-1544),t,font=ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',k),anchor='mm',fill=ink)
 for t,(x,y,X,Y) in ETIQUETAS.items():
  fill={'carton':(177,152,108),'placa':(212,202,172),'licencia':(115,61,44),'opalina':(197,193,166)}.get(t,azul)
  d.rectangle((x-5,y-1549,X+5,Y-1539),fill)
  if t=='opalina':continue
  for delta,wid in [(5,4),(14,2)]:
   d.rounded_rectangle((x+delta,y-1544+delta,X-delta,Y-1544-delta),15,outline=osc if t in ('placa','carton')else lig,width=wid)
  for b in (x+24,X-24):
   for j in (y-1521,Y-1567):
    d.ellipse((b-6,j-6,b+6,j+6),fill=(43,42,37))
    d.ellipse((b-4,j-4,b+4,j+4),fill=(127,113,88))
 def flecha(x,y):
  d.polygon([(x+i,y-1544+j)for i,j in [(0,0),(81,-64),(101,-45),(65,-17),(186,-17),(186,17),(65,17),(101,45),(81,64)]],lig)
 flecha(76,1665);rot(673,1669,'ВЫХОД В ГОРОД',89)
 flecha(73,1915);rot(620,1918,'ПЛАТФОРМА',91)
 d.rounded_rectangle((991,296,1114,448),12,fill=lig)
 rot(1051,1916,'1',118,azul)
 rot(1377,1760,'ПОЧТА',85)
 d.ellipse((1326,75,1395,142),outline=oro,width=10)
 d.arc((1327,77,1393,140),0,241,fill=azul,width=4)
 d.polygon([(1387,95),(1452,71),(1443,125),(1394,115)],oro)
 d.polygon([(1269,111),(1333,105),(1342,123),(1283,133)],oro)
 rot(1376,1911,'ВЫЕМКА ПИСЕМ',34,osc)
 rot(1376,1981,'8⁰⁰    16⁰⁰',49,osc)
 rot(1814,1617,'БАГАЖ',47,(83,54,44))
 rot(1815,1685,'МОСКОВСКИЙ',34,osc)
 rot(1816,1752,'№ 003781',42,osc,'consolab')
 rot(1713,1896,'МВ',45)
 rot(1713,1961,'1435',51,lig,'consolab')
 c=np.asarray(im,dtype=F)
 X,Y=ejes(s);g=r.standard_normal(s,dtype=F);a=ruido(r,s,2.4)
 man=fractal(r,s,[(114,.49),(57,.31),(17,.38),(6,.23),(3,.19)])
 mo=np.zeros(s,dtype=F);sa=np.zeros(s,dtype=F)
 for k,(x,y,b,d)in ETIQUETAS.items():
  e=np.minimum(np.minimum(abs(X-x),abs(X-b)),np.minimum(abs(Y-y+1544),abs(Y-d+1544)))
  paso=(X>=x-5)&(X<=b+5)&(Y>=y-1549)&(Y<=d-1539)
  if k=='opalina':sa[paso]=1
  else:mo[paso]=caida(e,.16*(d-y))[paso]
 corr=escalon(1.05,1.39,man+.136*a+.25*g+.59*mo)
 # Conservar la lectura del esmalte blanco, sobre todo de las palabras de orientación.
 letras=escalon(108.,179.,c[:,:,0])
 corr*=1.-.91*letras
 veta=rotura(s,213,27,.56)
 c=tono(c,8*man+6*g+5*a-17*mo-35*veta)
 c=mezcla(c,tono(color([117,78,51]),15*man+12*g),corr*(1.-sa))
 return c,.043*g+.079*a+.12*man-.43*corr-.18*veta,sat(.47+.11*mo+.1*corr+.05*man),np.clip(26.-13*corr+8*a,2.,47.)
def decorar(dest):
 dest.mkdir(exist_ok=True,parents=True)
 imprimir(dest,N,2048,2048,[(0,272,lamas),(272,448,lambda s:hierro(s,0)),(448,576,lambda s:hierro(s,1)),(576,688,lambda s:hierro(s,2)),
 (688,854,lambda s:piedra(s,0)),(854,1024,lambda s:piedra(s,1)),(1024,1416,humus),(1416,1544,lambda s:hierro(s,3)),(1544,2048,etiquetas)])
if __name__=='__main__':decorar(Z/sys.argv[1]/'texturas')
