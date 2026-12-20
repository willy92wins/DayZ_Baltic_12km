"""Vegetación menuda de junta, flores asilvestradas y tallos secos. Atlas de recorte binario."""
from motivos import *
from scipy import ndimage as ndi
def nacen(id):
 r=random.Random(9217+103*id)
 h=256
 out=Image.new('RGBA',(h,h),(57,62,32,0));d=ImageDraw.Draw(out)
 def rgb(c,coef):
  return tuple(max(5,min(247,round(a*coef))) for a in c)+(255,)
 def petalo(x,y,a,lon,ancho,t):
  e=np.array([cos(a),sin(a)]);w=e[::-1]*[-1,1]
  inicio=np.array([x,y])
  p=[tuple(inicio+e*lon*u+w*ancho*v)for u,v in [(0,0),(.18,.37),(.45,.46),(.79,.33),(1.,0),(.76,-.28),(.37,-.43)]]
  d.polygon(p,t)
 def tallo(o,b,ink,w=2):
  d.line([tuple(o),tuple(b)],ink,width=w)
 for j in range(84 if id<4 else 52):
  seco=(id in (3,7,10,14))or r.random()<.14
  ink=rgb([108,94,58] if seco else [71,78,43],r.uniform(.54,1.32))
  x=r.uniform(65,194);y=r.uniform(240,253)
  f=r.uniform(-53,51)
  end=np.clip(x+f*1.72,13,242)
  l=1.21 if id<4 else .60 if id in (4,5,6,7,8,9,10,11) else .31
  hi=r.uniform(51,163)*l
  ca=r.uniform(.9,4.35)
  p=[(x+f*t+(end-x-f)*t*t,y-hi*t+hi*.33*t*t+r.uniform(-.6,.6))for t in np.linspace(0,1,7)]
  p=p+[(a+ca*(1-i/7),b+1)for i,(a,b)in reversed(list(enumerate(p)))]
  d.polygon(p,ink)
 for j in range(12 if id<4 else 9):
  x=r.uniform(77,186);p=np.array([x,r.uniform(237,254)])
  t=np.array([r.uniform(30,226),r.uniform(26,144)])
  a=r.uniform(-.18,.18)
  ca=np.array([(p[0]+t[0])*.5+r.uniform(-12,12),(p[1]+t[1])*.5])
  seco=id in (3,7,10,14)
  k=[118,98,57] if seco else ([66,81,39] if id%2 else [77,86,51])
  c=rgb(k,r.uniform(.81,1.13))
  for u,v in ((p,ca),(ca,t)):tallo(u,v,c,2 if id<12 else 3)
  for n in range(r.randint(4,8)):
   q=r.random()*.8
   xy=p*(1-q)**2+ca*(2*q*(1-q))+t*q*q
   ang=(0 if n%2 else math.pi)+(-1 if n%2 else 1)*r.uniform(.19,1.5)
   ll=r.uniform(16,54)*(1-q*.34);a1=r.uniform(3.2,8.0) if id<4 else r.uniform(8.7,21.)
   if id>=12:a1=r.uniform(10,25);ll*=1.27
   petalo(*xy,ang,ll,a1,rgb(k,r.uniform(.64,1.24)))
   if a1>8:tallo(xy,xy+np.array([cos(ang),sin(ang)])*ll*.86,rgb(k,1.34),1)
  if id<4 or id in (7,10,13,14):
   size=r.uniform(12,21)
   for n in range(6):
    xy=t-np.array([.04*size*n,size*.15*n])
    petalo(*xy,math.pi*(-.31 if n%2 else -.73),r.uniform(5,11),3.1,rgb([139,118,73],r.uniform(.75,1.28)))
  elif id<12:
   for _ in range(3 if id in (4,6,9) else 1):
    xy=t+np.array([r.uniform(-13,13),r.uniform(-8,7)])
    tallo(t,xy,c)
    ll=r.uniform(3.7,9.3)
    col=[186,174,139] if id in (4,6,8) else [192,144,57] if id in (5,9) else [141,99,102]
    for a in np.linspace(0,2*pi,7,endpoint=False):
     petalo(*xy,a,ll,3.8,rgb(col,r.uniform(.80,1.06)))
    d.ellipse([tuple(xy-2),tuple(xy+2)],rgb([172,108,31],1.))
 out=np.array(out)
 xx,yy=ejes(out.shape[:2])
 out[:,:,:3]=entero(out[:,:,:3]*(1.02-.57*(yy/256.)**1.8)[...,None]+np.random.default_rng(id+791).normal(0.,6.,(256,256,1)))
 out[:,:5,3]=0;out[:,-5:,3]=0;out[:4,:,3]=0;out[-3:,:,3]=0
 # En los mips de corte, teñir el perímetro con las propias hojas, evitando el halo de paja.
 exterior=out[:,:,3]==0
 indices=ndi.distance_transform_edt(exterior,return_distances=False,return_indices=True)
 halo=out[tuple(indices)][:,:,:3]
 out[:,:,:3][exterior]=entero(halo[exterior]*.73)
 return out
def crear(root):
 dest=root/'texturas';dest.mkdir(exist_ok=True,parents=True)
 a=np.vstack([np.hstack([nacen(i*4+j)for j in range(4)])for i in range(4)])
 Image.fromarray(a).save(dest/'brotes_ca.png',compress_level=2)
 print('recorte',np.mean(a[:,:,3]>0),flush=True)
if __name__=='__main__':crear(Z/sys.argv[1])
