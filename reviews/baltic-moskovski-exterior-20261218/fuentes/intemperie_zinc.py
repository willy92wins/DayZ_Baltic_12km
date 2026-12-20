"""Acabado del zinc, nervios, vierteaguas, basamento y explanada. Longitudes en metros."""
from materia import *
COSTILLAS=(-8.42,-7.113,-5.875,-3.88,-1.94,0.,1.94,3.88,5.875,7.113,8.42)
PANELES=((-8.60,-5.20,4096,0,532),(-8.60,-5.20,4096,532,1064))
def imprimir(dest,n,w,h,panos):
 s=(h,w);c=np.zeros(s+(3,),np.uint8)
 alt,ru,bri=(np.zeros(s,dtype=F)for _ in range(3));mask=np.zeros(h,np.uint8)
 for a,b,fn in panos:
  cc,hh,rr,bb=fn((b-a,w))
  assert np.isfinite(cc).all() and np.isfinite(hh).all()
  c[a:b],alt[a:b],ru[a:b],bri[a:b]=entero(cc),hh,rr,bb
  mask[a:b]+=1
 assert np.all(mask==1)
 escribir(dest,n,c,alt,ru,bri,1.19)
def caida(t,k):
 return np.exp(-abs(t)*(1./k))
def modul(x,ancho):
 return abs((x+ancho*.5)%ancho-ancho*.5)
def chapa(s,parte):
 r=np.random.default_rng(12845+parte)
 X,Y=ejes(s);w=s[1];h=s[0]
 por=r.standard_normal(s,dtype=F);gota=lluvia(r,s)
 g=ruido(r,s,2.4)
 capa=fractal(r,s,[(85,.50),(37,.45),(11,.301),(5,.255),(2,.142)])+.069*por
 bajos=fractal(r,s,[(375,.76),(167,.37),(72,.22),(26,.15)])
 x=(X+.5)/w;v=(Y+.5)/h
 cota=v*0+x*0
 seccion=0.;parche=0.;rayas=0.;luz=0.;borde=0.;apoyo=0.;bisel=0.;huella=0.
 if parte in (0,1):
  x=(x-.5)*17.26;y=-5.70-2.835*v
  # Cada pliegue nace en un cabrio o en el eje del paño.
  pl=np.array(sorted(set(COSTILLAS)|set((a+b)*.5 for a,b in pairwise(COSTILLAS))))
  tramo=np.searchsorted(pl,x)
  col=np.minimum.reduce([abs(x-t) for t in pl])
  tinte=np.sin(tramo*41.7)*6.45
  nerv=escalon(.019,.011,col)
  cabrios=np.minimum.reduce([abs(x-u) for u in COSTILLAS])
  apoyo=caida(cabrios,.091)*.43+caida(y+8.28,.074)*.51
  gotero=caida(y+8.366,.091)+caida(y+8.173,.029)
  corte=modul(y+.66,1.251)
  borde=nerv+escalon(.011,.005,corte)+gotero*.73
  rem=escalon(.012,.006,np.hypot(abs(col-.027),modul(y+8.258,.368)))
  bisel=rem*1.78+nerv*(1.71 if parte==0 else -.57)-.69*caida(corte,.0064)
  parche=escalon(6.182,6.195,x)*escalon(-7.09,-7.106,y)
  sold=caida(x-6.191,.019)*parche+caida(y+7.109,.018)*parche
  bisel+=.3*parche+.74*sold
  rayas=ruido(r,s,1.93,102)*.079
  huella=(.49*borde+.186*apoyo+.59*rem+.68*sold+.18*gota+.14*bajos)
  if parte==0:
   # Óxido arrastrado del casquillo del minutero y golpe de la chapa, sin sombra pintada del objeto.
   huella+=caida(x-.83,.155)*caida(y+8.004,.26)*1.02+caida(x-1.11,.07)*caida(y+8.377,.053)
  else:
   apoyo+=caida(y+6.54,.21)*.17
   huella+=caida(x-7.77,.5)*caida(y+8.23,.29)*.82
  luz=tinte+rem*20.-caida(col-.015,.015)*12-caida(corte,.008)*21.-apoyo*(3 if parte==0 else 47)
  if parte==1:luz-=13.
 elif parte==2:
  x=(x-.5)*17.26
  perfil=np.minimum.reduce([abs(v-u)for u in (.161,.269,.749,.85)])
  d=np.minimum.reduce([abs(x-u)for u in COSTILLAS])
  emp=np.minimum.reduce([abs(x-u)for u in (-8.26,-5.87,-2.36,1.98,5.882,7.11,8.42)])
  collar=escalon(.083,.075,emp)
  tornillo=escalon(1.,.51,np.hypot((emp-.044)/.016,np.minimum(abs(v-.36),abs(v-.658))/.067))
  bisel=1.6*caida(perfil,.023)+1.4*collar+1.49*tornillo
  huella=caida(d,.109)*.763+.491*collar+.714*tornillo+.28*gota+.51*caida(v-.803,.041)
  luz=21*caida(perfil,.012)-24*caida(perfil-.039,.026)-12.3*collar+12*tornillo-15*caida(v-.91,.087)
  parche=escalon(7.107,7.121,x)
 elif parte==3:
  # Cubierta, junta alzada y engatillado a matajunta.
  panel=x*18.
  canal=modul(panel,1.)
  u=np.floor(panel)+.5
  tr=modul(v+.32*np.mod(u,2)*.5,.324)
  seccion=escalon(.037,.013,canal)
  bisel=2.26*seccion+.76*caida(tr,.005)
  parche=escalon(.850,1.,np.sin(u*19.89))*.45
  huella=.48*caida(tr,.009)+.45*seccion+.60*caida(v-.93,.059)+.18*gota-.2*bajos
  luz=6.91*np.sin(u*5.31)-26*caida(canal-.047,.018)+9*seccion-9*caida(tr+.002,.005)+6*np.sin(panel*6.28318530718)
 elif parte in (4,5):
  # Perfilería verde pintada y perfiles de hierro dulce casi negro.
  banda=caida(v-.054,.041)+caida(v-.949,.062)
  huella=.262*gota+ruido(r,s,96,11)*.19+.45*banda+.31*caida(v-.80,.090)
  luz=-9*banda-10*caida(v-.87,.02)
  rayas=ruido(r,s,60,1.5)*.136
 a1,a2=([74,100,92],[110,119,98]) if parte in (0,3)else ([47,73,68],[85,89,73])
 if parte==5:a1,a2=[34,43,42],[70,72,61]
 c=mezcla(color(a1),color(a2),sat(.51+.29*bajos+.189*gota+.12*capa))
 c=mezcla(c,color([96,86,67]),parche*.62)
 c=tono(c,por*6.35+g*3.59+4.1*capa+rayas*28.+luz)
 oxidacion=.749*capa+.244*bajos+huella+.064*por
 calva=escalon(1.021,1.212,oxidacion)
 sal=escalon(1.228,1.34,oxidacion)
 ox=escalon(1.36,1.57,oxidacion)
 cobre=tono(color([137,81,44]),capa*7.+g*11.+por*14.12+bajos*11.15)
 c=mezcla(c,tono(color([118,124,111]),por*15.+capa*6.7),calva)
 c=mezcla(c,tono(color([65,44,36]),g*8+9*por),sal)
 c=mezcla(c,cobre,ox)
 h=.054*por+.078*g+.091*capa+.145*bajos+.04*gota-.289*calva+(por*.11+capa*.099)*ox+bisel+rayas
 ru=np.clip(.584+.099*gota+.047*capa+.093*bajos+.28*calva,.32,.94)
 return c,h,ru,(30.+12*sat(-bajos)+11.*calva-31*sal)
def rampa(s):
 r=np.random.default_rng(671)
 X,Y=ejes(s)
 x=((X+.5)/s[1]-.5)*18.34;y=-5.741-(Y+.5)/s[0]*3.377
 por=r.standard_normal(s,dtype=F)
 u=ruido(r,s,3.)
 a=fractal(r,s,[(254,.63),(91,.42),(27,.31),(8,.183),(4,.116)])
 pol=fractal(r,s,[(45,.39),(14,.49),(6,.31),(2,.25)])
 z=(y+8.951)/.545;i=np.floor(z)
 b=x/1.211+np.mod(i,2)*.5;j=np.floor(b)
 t=pol*.0024+.00071*por
 d=np.minimum(modul(z,1.)*.545,modul(b,1.)*1.211)
 colorido=8.91*np.sin(78.433*i+717.362*j+np.sin(i+j)*6.319)
 filo=d+t-.0055*escalon(.414,1.249,pol)
 junta=escalon(.012,.002,filo)
 cham=escalon(.027,.005,filo)
 des=caida(x+.05,.91)
 salpic=caida(y+8.428,.184)
 muros=caida(y+np.where(abs(x)<6.225,6.50,5.87),.339)*(1-escalon(1.55,1.3,abs(x)))
 hum=sat(muros+.83*salpic+.401*a+.19*pol-.41*des+.15)
 grieta=ndi.gaussian_filter(rotura(s,772,7,.99),.541)
 c=tono(color([131,126,113]),a*11.+por*9.78+u*5.4+colorido+8*des+3.06*pol)
 c=mezcla(c,color([66,63,49]),sat(.54*hum+.09*junta))
 c=mezcla(c,tono(color([64,58,51]),por*12+16*a),junta)
 hierba=escalon(.49,1.069,.49*pol+hum*.81+.156*u+.1*por)*escalon(.045,.002,d)
 c=mezcla(c,tono(color([72,76,45]),por*13.+u*12.),hierba)
 c=tono(c,-grieta*59.-39*muros-16.*cham)
 h=.107*por+.09*u+.247*a+.11*pol-1.115*junta-.71*cham+.83*hierba-.616*grieta+.041*colorido
 return c,h,sat(.824+.067*a-.16*hum-.11*des),4.21+6.69*hum+2.8*des
def sillares(s):
 X,Y=ejes(s);r=np.random.default_rng(3286+s[0])
 por=r.standard_normal(s,dtype=F)
 x=(X+.5)/s[1]*14.4;z=1.11-1.33*(Y+.5)/s[0]
 a=fractal(r,s,[(92,.71),(38,.42),(19,.23),(6,.19),(3,.183)])
 gr=ruido(r,s,2.4);gota=lluvia(r,s)
 lado=abs((x+.36)%.90-.45)
 fila=np.floor(z/.413);idx=np.floor((x+.36)/.90)+fila*31.57
 d=np.minimum(modul(z-.015,.413),.45-lado)
 d+=por*.0019+gr*.0026-.006*sat(a+gr)
 sello=escalon(.018,.004,d)
 gota_h=sat(1.27-z*1.84+.19*a+.20*gota)
 veta=ruido(r,s,47,2)
 val=10.63*np.cos(idx*72.13)
 c=tono(color([109,96,85]),a*11.12+por*13.72+gr*5.92+val+veta*4.74+gota*5.63)
 c=mezcla(c,color([60,60,43]),gota_h*.56)
 c=mezcla(c,tono(color([51,49,43]),por*9.74+gr*11),sello)
 m=escalon(.94,1.53,.81*gota_h+.512*a+.27*gr+.26*gota+.13*por+.49*sello)
 c=mezcla(c,tono(color([64,71,42]),por*13.01+13.3*gr),m*.76)
 return c,.106*por+.106*gr-.922*sello-.56*escalon(.027,.005,d)+.039*val+veta*.03+gota*.038+.51*m,sat(.837+.088*gr-.16*gota_h),3.7+6.6*gota_h
def piedra(s):
 r=np.random.default_rng(865);X,Y=ejes(s)
 a=fractal(r,s,[(126,.69),(35,.48),(12,.228),(4,.145)])
 p=r.standard_normal(s,dtype=F)
 g=ruido(r,s,2.8)
 rain=lluvia(r,s)
 roto=escalon(1.0,1.364,.871*a+.496*rain+.35*g+.28*p)
 cut=ndi.gaussian_filter(rotura(s,87,9,.702),.719)
 c=tono(color([176,162,139]),p*6.7+a*10.54+g*5+rain*6.-cut*58.-roto*42.)
 return c,p*.078+a*.167+.04*rain+.067*g-.676*roto-.54*cut,sat(.806+.043*p+.09*a),3.+sat(rain)*2.56
def exterior(dest):
 imprimir(dest,'alero',4096,2048,[(0,532,lambda s:chapa(s,0)),(532,1064,lambda s:chapa(s,1)),(1064,1184,lambda s:chapa(s,2)),(1184,1744,rampa),(1744,2048,sillares)])
 imprimir(dest,'pabellon',2048,2048,[(0,1024,lambda s:chapa(s,3)),(1024,1424,piedra),(1424,1784,lambda s:chapa(s,4)),(1784,2048,lambda s:chapa(s,5))])
if __name__=='__main__':exterior(T/sys.argv[1]/'texturas')
