"""Cotas de implantación. Las coordenadas de las plantas locales siguen los ejes X Z del modelo."""
from formas20 import *
from plano20 import fijos,nodos
from plata20 import firme,tierra
def alisar(v):
 x=np.clip(v,0,1);return x*x*(3-2*x)
def interpolar(a,b,t):return a+(b-a)*t
def bulto(x,z,b,r):
 u,v,y,w=b;return alisar(1-np.hypot(np.maximum(u-x,np.maximum(x-y,0)),np.maximum(v-z,np.maximum(z-w,0)))/r)
class Lugar:
 def __init__(self,k,x,z,a,h,r,region='K'):
  self.n=k;self.p=np.array([x,z]);self.a=a;self.y=h;self.r=r;self.R=giro(a);self.reg=region
 def w(self,q):return self.p+np.asarray(q)@self.R
 def inv(self,q):return (np.asarray(q)-self.p)@self.R.T
 def forma(self,p):
  r=self.R;return aff.affine_transform(p,[r[0,0],r[1,0],r[0,1],r[1,1],*self.p])
 def rect(self,b):return self.forma(sh.box(*b))
 def camino(self,q):return sh.LineString(self.w(q))
 def red(self,r=105):
  return {k:g for k,g in trozos(self.reg,375 if self.reg=='K'else 220).items()if not g.is_empty and g.distance(sh.Point(self.p))<r}
K=Lugar('K',4908.,8850.,90.,23.747,78)
A=Lugar('A',4642.27,8876.86,115.87,7.615,44)
V=Lugar('V',4901.,8727.,-31.,14.96,53)
I=Lugar('I',4921.,8771.,-37.,18.112,18)
T=Lugar('T',4842.,8855.5,-110.,22.9,22)
M=Lugar('M',10548.5,9060.3,-30.225,2.01,59,'M')
G=Lugar('G',1281.74,3194.8,-19.,2.128,44,'G')
S=Lugar('S',10834.5,10361.,-45.,2.458,57,'S')
OES=Lugar('W',*CENT['W'],-81.24,10.796,72,'W')
EST=Lugar('E',*CENT['E'],178.8,10.58,64,'E')
SIT={s.n:s for s in (K,A,V,I,T,M,G,S,OES,EST)}
SITIOS={'W':'Aduana de Narva','E':'Terminal de Ivangórod','K':'Recinto de Koporye','A':'Apeadero de Koporye','V':'Casas de Koporye','I':'Entrada de Koporye','T':'Memorial de Koporye','M':'Control de Mgá','G':'Ahumadero de Gdov','S':'Carpintería de Shlisselburg'}
def foso(x,z,prev):
 # Corte ancho en la roca del alto, con dos extremos desiguales que se pierden en la arboleda.
 b=np.abs(x)
 t=z+alisar((b-2.8)/25)*np.where(x>0,3.8*np.sin(x*.17+.96)+1.4,3.65*np.sin(x*.182-.5)-.55)
 y=np.interp(z,[-60,-48,-42,-36,-30,-24,-18,-12,-6,0,6,12,18,24,30,43],[-1.11,-.722,-.523,-.299,-.112,.018,.021,-.34,-2.66,-3.61,-2.54,-.068,.277,.493,.564,.67])
 # Delante del arco solo la calzada y las dos plataformas son regulares.
 espacio=alisar((b-np.where(z<0,np.where(x<0,14.4,8.),6.3))/10)
 y2=.285*np.tanh(t*.18)-.15+.09*np.sin(.39*x)+.07*np.cos(.36*t)
 y-=.084*np.sin(.43*x)*np.exp(-(z/9.)**2)
 y2-=3.17*np.exp(-np.power(np.abs((t+.32*np.sin(x*.45))/(7.9+1.5*np.cos(x*.17))),2.48))
 y2-=.27*alisar((-x-3)/10)
 y=interpolar(y,y2,espacio*alisar((33-np.abs(z))/8))
 e=1-alisar((b-15)/np.where(x<0,23.,19.5))
 e*=1-alisar((np.abs(z)-17.)/14)
 huella=np.maximum.reduce([bulto(x,z,[-3.,-48.,3.,-26.],10.),bulto(x,z,[-16.4,-26.,9.2,-13.6],12.2),bulto(x,z,[-10.,-9.,9.,24.],13.3),bulto(x,z,[-26.,13.,26.,19.],10.),e])
 huella*=alisar((z+54.)/6.)
 salida=interpolar(prev,y+K.y,huella)
 # Dorso del muro orientado al sur. Repartir el desnivel en la ladera sin prolongar el plano del patio.
 xr=[-24,-18,-12,-6,0,6,12,18,24,30,36,42,48]
 hiladas={
  -6:[-.58,-.34,-.36,-.385,-.39,-.52,-.72,-1.39,-1.95,-2.16,-2.30,-2.81,-3.18],
   0:[-3.59,-3.56,-3.55,-3.57,-3.61,-3.63,-3.46,-3.12,-2.61,-2.24,-2.55,-3.10,-3.61],
   6:[-1.6,-1.88,-1.92,-2.58,-2.54,-2.52,-2.18,-1.91,-1.85,-1.65,-2.18,-2.91,-3.55],
   12:[-.14,-.11,-.06,-.02,-.068,-.1,-.17,-.37,-.69,-1.31,-2.21,-3.16,-3.92],
   18:[.62,.45,.24,.231,.277,.258,.055,-.25,-.68,-1.19,-2.24,-3.26,-4.04],
   24:[1.1,.95,.672,.51,.493,.493,.021,-.51,-.98,-1.65,-2.51,-3.57,-4.43],
   30:[1.4,1.12,.73,.331,.056,-.283,-.626,-1.27,-1.96,-2.73,-3.79,-4.55,-5.24],
   36:[1.64,.98,.44,-.103,-.646,-1.062,-1.589,-2.33,-3.,-3.85,-4.85,-5.47,-5.99],
   42:[1.33,.68,.12,-.71,-1.378,-2.061,-2.84,-3.35,-4.22,-4.93,-5.68,-6.11,-6.62],
   48:[1.,.04,-.61,-1.46,-2.244,-2.91,-3.97,-4.71,-5.13,-5.93,-6.42,-6.93,-7.21]}
 for row,line in hiladas.items():
  q=np.isclose(z,row)
  u=alisar((x[q]+(3. if row<12 else 27))/15.)*alisar((53.-x[q])/13.)
  u*=alisar((row+12.)/12.)*alisar((54.-row)/14.)
  salida[q]=interpolar(salida[q],K.y+np.interp(x[q],xr,line),u)
 return salida
def explanada(l,x,z,old):
 if l in (OES,EST):
  # Dos ensanches en los terraplenes. La berma exterior se pierde a distinta distancia.
  if l==OES:
   b=np.maximum.reduce([bulto(x,z,[-8.2,-4.,8.,5.3],18.),bulto(x,z,[-7.74,-20.,9.2,-6.],19.),bulto(x,z,[-10.,-26.,2.8,14.4],12.)])
   alto=l.y+.011+np.clip((-z-3.)/5.,0,1)*.056
   alto-=.023*np.maximum(0,z-6.1)+.019*np.maximum(0,-z-21.3)
   alto-=.042*np.maximum(0,x-10.-1.6*np.sin((z+4.)*.215))
   m=alisar(np.maximum(0.,x-8.)/24)
   alto=interpolar(alto,1.97+.1*np.sin(z*.31+x*.25),m)
   return interpolar(old,alto,b)
  b=np.maximum.reduce([bulto(x,z,[-7.8,-5.2,7.8,6.4],19.),bulto(x,z,[8.,-5.,17.,6.2],16.),bulto(x,z,[-13.65,-4.1,-7.,5.77],15.)])
  alto=l.y+.016+.124*alisar((x-6.)/6.)
  alto-=.043*np.maximum(0,z-7.3+1.05*np.sin(x*.31))+.02*np.maximum(-x-9.,0)
  return interpolar(old,interpolar(alto,1.98+.15*np.sin(x*.28),alisar((z-7.2)/23)),b)
 if l==K:return foso(x,z,old)
 if l==A:
  # Conservar el balasto y el pie de la vía. El andén se apoya en una zapata escalonada.
  y=l.y+np.interp(z,[-10,-6.,-3.,0.,4.,9.],[-.56,-.52,-.30,-.113,.092,.225])
  return interpolar(old,y,bulto(x,z,[-8.,-3.,8.,5.],11.)*alisar((z+6.6)/3.2))
 if l==V:
  a=interpolar(old,14.89,bulto(x,z,[-17.,-3.1,-7.4,9.8],7.))
  return interpolar(a,l.y+.012,bulto(x,z,[-5.,-6.7,5.,5.],8.3))
 if l==T:return interpolar(old,l.y+.014,bulto(x,z,[-4.8,-4.8,4.8,4.8],5.4))
 if l==I:return interpolar(old,l.y+.017,bulto(x,z,[-5.,-4.1,5.,4.1],5.3))
 if l==M:return old
 if l==G:return interpolar(old,l.y+.006,bulto(x,z,[-4.8,-6.8,5.8,5.3],7.8))
 if l==S:
  # El suelo baja hacia el carro sin rellenar la lámina ni variar los nodos de costa.
  y=l.y+np.interp(z,[-24.,-16.,-11.,-8.,-5.,0.,8.],[-1.23,-.723,-.42,-.237,-.079,-.048,-.032])-.006*x
  return interpolar(old,y,bulto(x,z,[-5.,-7.5,5.,6.],7.2))
 raise ValueError(l.n)
@lru_cache(1)
def alturas():
 h=H.copy();libro={}
 estanco=fijos()[0]|fijos()[1]
 for n,l in SIT.items():
  ix,p=nodos(*l.p,l.r);x,z=l.inv(p).T
  y=explanada(l,x,z,h[ix])
  redes=l.red()
  if redes:
   d=np.min([sh.distance(v,sh.points(p))-dict(tren=6.,pistas=2.1,carreteras=4.,principales=5.,caminos=1.6,senderos=1.15,playa=1.8)[k]for k,v in redes.items()],axis=0)
   y=interpolar(h[ix],y,alisar(d/4.7))
  y[estanco[ix]]=H[ix][estanco[ix]]
  if l in (OES,EST):
   zf=firme(l,p)|estanco[ix];y=tierra(l,p,H[ix],y,zf)
   # Flanco real de la primera estructura metálica. Su LOD de tránsito rebasa el límite del asfalto.
   if l==OES:
    ala=(p[:,0]==2316.)&(p[:,1]==6918.)
    assert ala.sum()==1
    y[ala]=H[ix][ala]
  mod=(np.abs(y-h[ix])>.0015)
  assert np.all(H[ix][mod]==h[ix][mod])
  df=(y-h[ix])[mod]
  h[ix]=np.where(mod,y,h[ix]);libro[n]=dict(nodos=len(df),min=float(df.min(initial=0)),max=float(df.max(initial=0)))
 assert np.array_equal(h[estanco],H[estanco])
 return h,libro
def suelo(l,q):return cot(l.w(q),alturas()[0])
if __name__=='__main__':
 h,d=alturas()
 for n,l in SIT.items():print(n,d[n])
 for z in (-48,-40,-30,-26,-18,-13,-8,0,8,11,15,17,24):
  print(z,np.round(suelo(K,[[x,z]for x in (-16,-10,-4,0,4,10,16)])-K.y,2))
