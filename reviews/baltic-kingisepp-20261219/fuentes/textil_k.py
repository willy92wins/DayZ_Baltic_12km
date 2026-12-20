from pasta_k import *
def longitud(a,k):
 x,y=a.x,a.y;t=a.t;ti,g,po,r,s,n=a.tiz,a.gran,a.poro,a.rec,a.s,a.pol
 if k=='zincK':
  frac=(x+.48*po+.52*g)/(a.w/78)
  per=(x+.56*po+.44*g)/(a.w/13)
  i=np.floor(per)
  junta=sm(.021,.005,np.minimum(per%1,1-per%1))
  ang=TAU*frac
  giro=1.8*np.cos(ang)+.24*np.cos(3*ang)
  line=t*3.0
  dx=np.abs((per-.5)%1-.5)
  dy=np.abs((line-.5)%1-.5)
  solape=sm(.017,.002,dy)
  tinte=np.cos(i*17.64+np.floor(line)*37.41)
  inox=tin(color([115,127,122]),5*po+6*ti+8*tinte+8.4*g+7*r+6.6*giro+5.8*n-32*junta-21*solape)
  costra=sm(.94,1.56,ti*.59+.37*g+.42*r+.23*po+.13*n+1.15*sm(.2,.0,dy)+.58*sm(.1,.0,dx)+.23*t-.2)
  c=a.oxidar(inox,costra*.94)
  # fijaciones de chapa y líneas de arrastre de óxido
  dist=np.hypot((np.abs((frac/3+.5)%1-.5))*a.w/26,((line-.050+.5)%1-.5)*a.h/3)
  c=mix(c,tin(color([87,62,38]),po*7),sm(8.,3.,dist))
  c=tin(c,83*sm(2.4,.4,dist))
  z=giro+.14*po+.25*ti+.06*n-.62*costra+solape*.70-junta*.88+1.7*sm(4.5,2.,dist)
  return c,z,sat(.60+.25*costra-.03*po),np.clip(47.-35*costra+6*po,4,91)
 nx,ny=(32,20)if k=='terrazoK'else (6,4)
 dx,dy,i,j=juntas(x+.57*po,y+.53*po,a.w/nx,a.h/ny,0)
 d=np.minimum(dx,dy)
 bal=k=='terrazoK'
 cra=a.rasgado(22,.74 if bal else 1.07)
 vari=np.sin(i*9.24+j*11.8+np.cos(i-j*6.)*7.)
 de=sm(.89,2.1,ti+.44*po+.33*g)
 fis=sm((3.7 if bal else 5.2),.87,d-(1+de*10)*.65)
 c0=tin(color([160,139,112]if bal else [131,127,112]),6*vari+6*g+8*ti+9.4*po+7.3*n)
 if bal:
  v1=(i%2+j%2)%2
  c0=mix(c0,tin(color([123,110,93]),8*vari+9.7*po+10.3*n+5.1*ti+5*g),v1*.75)
  mote=a.ruido(2.2,2.2)
  c0=tin(c0,37*sm(1.05,1.67,mote)-34*sm(-1,-1.47,mote))
 else:
  c0=tin(c0,7.8*a.ruido(4,17)+3.3*a.ruido(117,1.7))
 c=mix(c0,tin(color([69,66,55]),12*ti+16*po+9*n),fis)
 c=tin(c,-cra*66+9*sm(8.,3.,d)*(1-fis))
 c=mix(c,c*.42,sm(.75,1.65,g*.81+.53*ti+.38*po)*(.44 if bal else .75))
 z=.17*po+.12*vari+.031*n+.09*g+.15*ti-1.11*fis-.85*cra-.38*sm(10.,1.3,d)
 return c,z,sat((.61 if bal else .83)+.077*ti+.16*fis),np.clip((27. if bal else 13.)-4*fis+3*ti,3,44)
def bandas(n,d):
 w,h=DIM[n]
 c=np.zeros((h,w,3),dtype='uint8')
 z=np.zeros((h,w),dtype='f')
 r=z.copy();g=z.copy()
 for i,(k,(nm,aa,bb,an,al))in enumerate(BANDA.items()):
  if nm!=n:continue
  t=Placa(k,51484+189*i)
  if n=='taller':res=t.tabla(BORDES[k][1],BORDES[k][0])
  elif n=='ladrillo':res=t.pared(k)
  else:res=longitud(t,k)
  c[aa:bb]=entero(res[0]);z[aa:bb]=res[1];r[aa:bb]=res[2];g[aa:bb]=res[3]
  print(k,c[aa:bb].mean((0,1)).round(1),flush=True)
  del t,res
 assert not(np.isnan(z).any())and np.min(g)>-12.
 emitir(n,c,z,r,g,d,1.01 if n=='lonja'else 1.26)
if __name__=='__main__':
 for n in sys.argv[2:]:bandas(n,Z/sys.argv[1]/'texturas')
