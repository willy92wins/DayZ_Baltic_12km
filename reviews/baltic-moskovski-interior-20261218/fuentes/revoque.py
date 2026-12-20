"""Ocho paños a escala. Humedad localizada bajo alféizares y en encuentros, costra de cal y cenefa pintada."""
from materia import *
def pared_portante(n):
 s=(1024,2048)
 r=np.random.default_rng(41127+n*453);u,v=ejes(s)
 x=((u+.5)/2048-.5)*13.
 z=(1-(v+.5)/1024)*9.77-.22
 gal=n>3
 if n in (2,3,4,7):x=x+.175
 if n in (5,6):x=x-12.35
 y0=-5.51 if gal else -6.14
 agua=fractal(r,s,[(103,.67),(32,.42),(14,.22),(6,.169),(3,.091)])
 gota=lluvia(r,s)
 granos=r.standard_normal(s,dtype=F)
 costra=fractal(r,s,[(46,.42),(27,.297),(12,.279),(6,.245),(3,.196),(2,.107)])
 grano=ruido(r,s,2)
 cal=tono(color([190,177,150]),granos*7.13+grano*8.01+agua*5)
 # Dimensiones de los huecos en la obra. Las manchas se descuelgan de sus extremos.
 if n in (0,1):huecos=[(i*3.88,1.425,1.06 if n else 1.34 if i else .075,5.248)for i in [-1,0,1]]
 elif n in (5,6):huecos=[(-12.35+i*1.398,.701,1.217,3.973)for i in [-3,-1,1,3]]
 elif n==7:huecos=[(i,.701,1.217,3.973)for i in [-4.28,-1.295,1.69]]+[(4.80,1.25,.075,3.214)]
 elif n in (3,4):huecos=[(-1.59,3.19,.075,2.4),(3.969,1.257,.075,3.22)]
 else:huecos=[(.265,.711,.075,2.7)]
 if n in (0,1):a,b=-5.80,5.84
 elif n in (5,6):a,b=-18.14,-6.2
 else:a,b=y0,6.14
 cenefa=5.52 if gal else 7.07 if n in (0,1,2)else 8.15
 def velo(x0,z0,w,h):
  return np.exp(-((x-x0)/w)**2-((z-z0)/h)**2)
 contacto=np.minimum(np.minimum(abs(x-a),abs(x-b)),np.minimum(abs(z-.191),abs(z-cenefa)))
 bajo=escalon(1.47,.231,z+.065*costra+.134*agua)
 rincon=escalon(.78,.011,np.minimum(abs(x-a),abs(x-b))+.045*costra)
 mancha=rincon*.425+.67*bajo
 esquina=np.zeros(s,'f')
 for k,w,antepecho,h in huecos:
  dx=abs(x-k)
  umbral=antepecho<.3
  for side in (-1,1):
   ix=k+w*side
   if umbral:esquina+=velo(ix,.395,.235,.545)
   else:
    mancha+=velo(ix,antepecho-.166,.214,.39)*r.uniform(.56,1.18)
    pendiente=r.uniform(.09,.62)
    mancha+=velo(ix,antepecho-.332,.064,.723)*pendiente*sat(gota+.63)
   if (n<2 or n in (3,4)):esquina+=velo(ix,h,.373,.322)*r.uniform(.48,1.02)
  borde=np.hypot(np.maximum(dx-w,0),np.maximum(antepecho-z,np.maximum(z-h,0)))
  contacto=np.minimum(contacto,borde)
  if not umbral:
   mancha+=escalon(w+.09,w-.033,dx)*escalon(.282,.026,abs(z-antepecho))*.41
   contacto=np.minimum(contacto,np.maximum(dx-w-.123,abs(z-antepecho+.106)))
 if n==2:
  for k,o,p,q in [(.263,.075,.766,2.771),(-2.575,1.215,.863,3.306),(-1.118,1.249,.368,2.24)]:
   contacto=np.minimum(contacto,np.hypot(np.maximum(abs(x-k)-p,0),np.maximum(o-z,np.maximum(z-q,0))))
  for z0 in [2.28,1.65,1.26]:
   mancha+=.45*velo(-3.068,z0,.746,.459)
  mancha+=velo(4.603,2.06,1.323,1.441)*.32
 if n in (0,1,2):
  for xx in (-5.638,-1.94,1.94,5.638):
   # La pared este sólo lleva ménsulas altas. La luz alcanza el yeso inferior.
   d=np.abs(np.abs(x-xx)-.164)
   if n==2:
    if abs(xx)<2.1:contacto=np.minimum(contacto,np.maximum.reduce(np.broadcast_arrays(d,4.84-z,z-6.854)))
   else:contacto=np.minimum(contacto,np.maximum(d,z-6.9))
   mancha+=velo(xx,6.54,.532,.891)*r.uniform(.31,.79)
 # Goteras de largo recorrido en lugares distintos de cada sala.
 focos=(
 [(-5.71,5.09,.49,1.8),(2.05,3.72,.34,1.85),(-3.87,.55,1.442,.666)],
 [(-1.95,6.41,.63,2.),(4.52,.62,.94,1.73),(5.567,3.76,.49,1.18)],
 [(4.88,5.81,1.27,1.31),(-5.35,6.43,.816,1.92),(.42,6.831,1.196,.84)],
 [(1.34,6.85,1.077,1.365),(-5.462,4.24,.864,2.64),(4.756,4.83,.77,1.321)],
 [(-4.81,4.47,.426,1.232),(1.975,4.534,1.106,1.611),(2.148,.496,.517,.71)],
 [(-15.27,4.827,.842,1.278),(-12.22,1.281,.494,.744),(-7.835,.5,.882,1.293)],
 [(-7.516,4.823,1.311,1.468),(-12.482,3.95,.58,1.858),(-17.23,1.752,.476,.79)],
 [(3.424,4.51,.693,1.487),(-4.93,.77,1.177,1.14),(.116,5.18,1.09,.936)])
 lodo=np.zeros(s,'f')
 for xa,za,dx,dz in focos[n]:
  lodo+=velo(xa,za,dx,dz)
  mancha+=velo(xa,za+.57*dz,dx*.92,dz*1.09)*.89
 mancha+=.34*lodo+.457*esquina
 # Una línea de esmalte y una franja clara marcan el encuentro de las dos manos de pintura.
 y=z+.0035*gota+.006*costra+.0018*granos+.0016*agua
 zocalo=escalon(1.724,1.715,y)
 filete=escalon(.024,.012,abs(y-1.752))
 separa=escalon(.018,.008,abs(y-1.702))
 grieta=rotura(s,736+21*n,12,1.12)
 encalado=mezcla(color([179,151,108]),color([199,176,132]),sat(.34*agua+.52))
 verde=mezcla(color([60,103,87]),color([94,129,104]),sat(.3*agua-.05*gota+.285))
 c=mezcla(encalado,verde,zocalo)
 c=mezcla(c,color([62,73,55]),filete*.92)
 c=mezcla(c,color([186,166,124]),separa*.72)
 c=tono(c,agua*6.54+granos*3.82+grano*2.66+costra*3.57)
 humedad=sat(mancha*(.47+.173*gota+.239*agua)+.041*gota+.032*agua)
 c=mezcla(c,tono(color([109,87,59]),agua*8+12*costra+4*granos),humedad*.59)
 p=.59*costra+.151*gota+.14*granos+.105*agua+.334*grieta+.592*mancha+.38*esquina+.321*lodo
 p+=zocalo*(.226+.23*bajo)
 # Contorno vivo de las escamas, hueco de mortero solo en roturas profundas.
 viva=escalon(1.104,1.191,p)
 suelta=escalon(1.141,1.253,p)
 roto=escalon(1.329,1.427,p+.093*ruido(r,s,19))
 hueco=escalon(1.684,1.836,p+.459*lodo+.101*esquina-.244*zocalo-.133*bajo)
 hueco*=escalon(.25,.68,lodo+esquina)
 capa=escalon(.80,1.595,p)
 c=mezcla(c,cal,capa*.25)
 c=mezcla(c,cal,suelta*.987)
 c=mezcla(c,tono(color([139,122,98]),grano*10+granos*14+agua*8),roto)
 ladr,alt=ladrillos(u+.64*grano,v+.37*grano,39.47,8.3,granos*.212+grano*.223)
 c=mezcla(c,ladr,hueco)
 craq=ndi.gaussian_filter(grieta,.49)
 penumbra=.219*np.exp(-np.maximum(contacto,0)*16.4)+.116*rincon+.163*escalon(.78,.196,z)
 c*=np.clip(1.-penumbra-.39*craq-.197*grieta-.295*viva*(1.-suelta)-.091*humedad-.052*escalon(.25,1.71,-agua),.21,1.)[...,None]
 # El grano de cal apenas levanta en el paño intacto. Solo la pintura hinchada
 # y las faltas de enlucido tienen el relieve fuerte junto a la luz de las ventanas.
 piel=(.577+.304*capa-.112*zocalo)*(granos*.073+grano*.088+costra*.079)
 h=piel+agua*.216+gota*.047-grieta*.774+viva*.329-suelta*.808-roto*.33+hueco*(alt-2.6)
 rug=np.clip(.842-.201*zocalo+agua*.037+.149*suelta+.031*granos,.50,.982)
 sp=2.1+2.17*sat(grano)+humedad*2.7+zocalo*6.82
 print('paño',n,entero(c).mean((0,1)).round(2),round(float(hueco.mean()),4),flush=True)
 return entero(c),h,rug,sp
def revoque(dest):
 s=(4096,4096)
 c=np.empty((*s,3),dtype='uint8')
 h,r,g=(np.empty(s,dtype=F)for _ in range(3))
 for i in range(8):
  q=np.s_[i//2*1024:i//2*1024+1024,i%2*2048:i%2*2048+2048]
  c[q],h[q],r[q],g[q]=pared_portante(i)
  gc.collect()
 escribir(dest,'vestibulo',c,h,r,g,1.03)
if __name__=='__main__':revoque(T/sys.argv[1]/'texturas')
