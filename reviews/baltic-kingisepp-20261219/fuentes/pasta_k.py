"""Recetas de piedra, revestimiento, acero pintado y madera. Campos periódicos propios."""
from kingisepp import Z,E
from paleta_k import *
from materia import color,mezcla as mix,tono as tin,escalon as sm,ruido,fractal,lluvia,rotura,gradiente,entero,sat,juntas,ejes
from PIL import Image,ImageDraw,ImageFont
import scipy.ndimage as ndi
import math,sys,io,time
TAU=math.tau
def png(a,d,n):
 d.mkdir(parents=True,exist_ok=True)
 p=d/(n+'.png')
 v=entero(a)if a.dtype!=np.uint8 else a
 if not p.exists():
  with p.open('xb') as f:Image.fromarray(v).save(f,format='PNG',compress_level=2)
 else:
  with Image.open(p)as im:assert np.array_equal(np.array(im),v)
def emitir(n,c,h,r,g,d,amp=1.15):
 s=c.shape[:2]
 assert h.shape==s and s==DIM[n][::-1],(n,s,h.shape)
 nm=entero(gradiente(h,amp))
 r=np.broadcast_to(r,s)
 smdi=entero(np.dstack((np.full(s,255,dtype='uint8'),np.broadcast_to(g,s),255.-(1.-r)*34)))
 png(c,d,n+'_co');png(nm,d,n+'_nohq');png(smdi,d,n+'_smdi')
 nm[:,:,1]=255-nm[:,:,1]
 png(nm,d,n+'_n');png(r*255,d,n+'_r')
 print('Escrito',n,np.round(c.mean((0,1)),2),flush=True)
class Placa:
 def __init__(self,k,seed):
  self.k=k
  n,a,b,self.an,self.al=BANDA[k]
  self.s=(b-a,DIM[n][0]);self.r=np.random.default_rng(seed)
  self.x,self.y=ejes(self.s)
  self.h,self.w=self.s
  self.t=self.y/(self.h-1)
  self.u=self.x/self.w
  self.pol=self.r.standard_normal(self.s,dtype='f')
  self.poro=self.no(.8,2.4,.4,6,.18,12)+self.pol*.28
  self.tiz=self.no(.50,153,.43,77,.38,23,.32,9,.32,3)
  self.gran=self.no(.78,390,.44,146,.24,41)
  self.rec=lluvia(self.r,self.s)
 def no(self,*args):return fractal(self.r,self.s,list(zip(args[1::2],args[::2])))
 def ruido(self,a,b):return ruido(self.r,self.s,a,b)
 def rasgado(self,n,d=1.):return rotura(self.s,int(self.r.integers(1<<24)),n,d)
 def oxidar(self,c,q):
  return mix(c,tin(color([115,59,32]),9*self.rec+15*self.gran+16*self.tiz+8*self.pol),q)
 def inferior(self,a,b):return sm(a,b,self.t+.028*self.gran+.019*self.tiz+.015*self.poro)
 def manchas(self,c):
  a=self.inferior(.65,.97)
  c=mix(c,tin(color([91,83,60]),13*self.tiz+9*self.poro),sat(a*(.54+.15*self.rec+.13*self.tiz)))
  c=mix(c,tin(color([59,62,38]),18*self.tiz),sat(self.inferior(.88,1.08)*(.59+.45*self.poro+.14*self.rec)))
  s=sat(.20*(self.tiz-1.08)+self.inferior(.71,.92)*.26)
  c=mix(c,tin(color([196,187,154]),12*self.poro+9*self.pol),s*.72)
  return c
 def pared(self,t):
  w,h=self.w,self.h;po=self.poro;r=self.rec;g=self.gran;ti=self.tiz
  dw=1.05*self.ruido(28,66)+po*.42+.5*g
  dh=.66*self.ruido(78,17)+.29*po+.72*g
  dx,dy,i,j=juntas(self.x+dw,self.y+dh,w/60,h/61,1)
  d=np.minimum(dx,dy)+.36*ti+.2*po
  mote=sm(1.0,2.3,ti+.47*po+.29*g)
  mixh=sm(.68,2.69,d-4*mote)
  bloque=np.sin(j*23.49+np.sin(i*37.31+j*54)*3.9+i*19.3)
  ca=np.sin(.41+i*71.37+j*19.3)
  b=color([182,153,107] if t=='ocre'else[137,77,52])
  pieza=tin(b,12*bloque+9*ca+2.7*r+7.5*ti+6.6*po+6.2*self.pol)
  pieza[:,:,0]+=8.7*np.sin(i*41+j*33+np.cos(i+j*3))
  pieza[:,:,2]+=3.8*ca+3.1*po-3.4*bloque
  pieza=tin(pieza,5.1*sm(2.,6.,d)+6*bloque*sm(1,12.,dy)-4)
  tendel=tin(color([149,136,113]if t=='ocre'else[141,126,104]),14*po+9*ti+10*self.pol)
  c=mix(tendel,pieza,mixh)
  c=tin(c,-18*sm(2.4,.3,d)+6*g)
  z=mixh*(1.07+.21*bloque+.24*sm(2,7,d))+.22*po+.17*ti+.075*self.pol
  if t=='cal':
   # Revoco de cal, sombra de la pintura a la cola y parches que llegan a ladrillo.
   d=ti*.5+.35*g+.28*po+.63*(sm(.65,1,self.t)+sm(.28,.03,self.t))+.26*r
   liq=sm(1.45,1.76,d)
   al=sm(1.10,1.46,d)
   azul=mix(color([197,188,153]),color([105,137,123]),sm(.685,.69,self.t+.0018*po))
   rev=tin(azul,5.8*po+3.4*r+6.1*self.pol+4.6*ti+7.9*g)
   rev=mix(rev,tin(color([130,122,103]),12*ti+9*po),al)
   c=mix(rev,c,liq)
   z=(2.5+.23*po+.11*ti+.11*self.pol)*(1-liq)+(z-.5)*liq-.62*al
  else:
   if t=='ocre':
    q=sat(.1-.15*ti+.12*g+.055*po)
    c=mix(c,tin(color([210,198,168]),7*po),q)
   else:
    c=mix(c,tin(color([58,39,26]),7*po),.24*sm(.85,1.8,bloque*.65+ti+po*.32))
  l=self.rasgado(26,.68)
  ch=sat((.6*r+.44*ti+.32*g+.21*po-.17)*(.22+.78*sm(.4,.0,self.t)))
  c=mix(c,c*.47,ch*.78)
  c=self.manchas(tin(c,-10*sm(.18,.01,self.t)-6*sm(.1,.0,self.t)))
  c=tin(c,-l*58+3.3*self.pol)
  return c,z-l*.86,sat(.85-.035*g+.038*po),sat(.034+.009*ti)*255
 def tabla(self,ac,b):
  t=self.t;k=self.k;po=self.poro;g=self.gran;ti=self.tiz;rec=self.rec
  edge=sm(.08,.0,np.minimum(t,1.-t)+.017*po)
  c=tin(color(b),po*7+self.pol*5.2+ti*8+g*6)
  z=.18*po+.09*self.pol+.06*ti
  r=.70+.058*ti;sp=16.+4*ti
  if ac in ('cemento','mortero'):
   u,v,i,j=juntas(self.x+self.ruido(10,32)*.65,self.y+po*.6,self.w/6,self.h/2 if ac=='cemento'else self.h*2,1)
   seam=sm(3.,.46,np.minimum(u,v)+po*.4) if ac=='cemento'else .0
   marcas=self.rasgado(10,.62)
   c=tin(c,-45*seam+23*sm(1.0,1.9,po)-marcas*60-13*edge+3.3*rec)
   c=self.manchas(c)
   z+=-1.4*seam+.32*po-.7*marcas
   r+=.15;sp*=.59
  elif ac in ('vetas','tabla'):
   vert=ac=='tabla';u,v=(self.y,self.x)if vert else(self.x,self.y)
   grain=self.ruido(2.5,102)if vert else self.ruido(123,2.1)
   wave=self.ruido(6,89)if vert else self.ruido(135,9)
   a=np.sin(.77*v+.81*wave+1.01*g+.17*po)
   cerco=0.
   for _ in range(max(2,round(self.h/52))):
    x=self.r.uniform(0.,self.w);y=self.r.uniform(0.,self.h)
    du,dv=(self.y-y,self.x-x)if vert else(self.x-x,self.y-y)
    rr=np.hypot(du*.45,dv+.55*po+.5*wave)
    cerco+=sm(16.,4.,rr)*(.48+.19*np.sin(rr*1.35)+.63*sm(6.,1.,rr))
   veta=6.9*a+10*grain+4.5*wave
   z+=.12*a+.17*grain+.21*wave-.29*cerco
   if vert:
    f=(v+.43*wave)/(self.w/29)
    f0=f%1.
    junta=sm(.055,.014,np.minimum(f0,1.-f0)+.004*po)
    tiza=sm(.96,1.55,ti*.7+.4*grain+.39*po+.28*wave+.2*g+junta*.73)
    c=mix(tin(c,veta*.28+10.9*np.cos(np.floor(f)*31.2)),tin(color([136,114,83]),veta+po*8),tiza)
    z-=1.4*junta+.54*tiza
    c=tin(c,-junta*40-59*cerco*tiza)
   else:c=tin(c,veta-70*cerco)
   r+=.09;sp*=.72
  elif ac=='baldosa':
   nx,ny=(30,7)if k=='baldosaK'else (28,5)
   u,v,i,j=juntas(self.x+.19*po,self.y+.22*po,self.w/nx,self.h/ny)
   d=np.minimum(u,v);tint=np.cos(17.39*i+j*31.22+np.sin(i-4*j)*13.36)
   silic=sm(2.9,.63,d-5*sm(1.31,2.31,ti+.31*po))
   fis=self.rasgado(13,.59)
   c=mix(tin(color(b),tint*10+4.1*ti+3.8*g+3*self.pol-30*fis+9*sm(6,2,d)),tin(color([108,102,83]),po*14),silic)
   c=tin(c,-.38*rec-19*self.inferior(.84,1.11))
   z=.044*po+.045*ti+.17*tint-silic*1.04-.4*fis+.26*sm(1.2,6,d)
   r=.33+.07*ti+.25*silic;sp=57+10*ti-33*silic
  elif ac=='tela':
   a=(self.x+.6*po)/(self.w/18)
   c=mix(tin(color([191,169,123]),8*po+5*g+6*self.pol),tin(color([141,60,37]),10*po+7*ti),sm(.48,.52,a%1))
   z+=.146*np.sin(self.y*3.1)+.15*np.sin(self.x*3.1)+.5*np.cos(TAU*a)
   c=tin(c,np.cos(TAU*a)*10-10*t-6*rec);r+=.13;sp*=.42
  elif ac!='tinta':
   ray=self.ruido(121,1.57)
   pel=sm(.83,1.26,.51*ti+po*.43+.34*g+.44*edge+.25*ray+.21*rec)
   if ac=='oxidado':pel=.41+pel*.58
   if ac=='inox':pel*=.19
   c=self.oxidar(tin(c,ray*4.4-16*edge),pel)
   z-=.63*pel
   c=tin(c,18*sm(.59,.87,ray*po*.23+pel*.6)*sm(.97,.44,pel))
   r=.48+.31*pel+.056*ti;sp=(75 if ac=='inox' else 42)+6*ti-29*pel
  return c,z,sat(r),np.clip(sp,3,121)
