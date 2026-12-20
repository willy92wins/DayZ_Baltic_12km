"""Solado y calzada pintados sobre las coordenadas del mundo. Sin repetición de la textura."""
from motivos import *
from ribetes import menudos
def preparar_campos():
 # Para esta superficie cabe la geometría completa en memoria. La misma precisión
 # del testigo de contactos, sin volver a leer cuatro mapas de unos 50 MB durante la impresión.
 g=planta()
 campos={'borde':campo(g['losa']).astype('float16'),'calzada':campo(g['rodada']).astype('float16'),
  'paso':rodadas().astype('float16'),'zonas':sombra_apoyos().astype('float16')}
 r=np.random.default_rng(632991)
 campos.update(huella=fractal(r,DIM,[(352,.61),(143,.475),(67,.216),(28,.112)]),
  arenisca=fractal(r,DIM,[(62,.63),(24,.47),(8,.312),(4.5,.25),(2.6,.19)]),
  agua=fractal(r,DIM,[(175,.36),(84,.58),(23,.32),(9,.20),(4,.14)]),poros=ruido(r,DIM,2.4),
  grano=r.standard_normal(DIM,dtype=F),sal=ruido(r,DIM,11.3),agrietado=rotura(DIM,6767,128,.72))
 raices,hojas=menudos()
 # Limos de anchura irregular y la penumbra muy corta bajo las hojas.
 campos.update(raiz=raices,hoja=hojas)
 return campos
def pintura(inicio,d):
 polvo=d['huella'];n=d['arenisca'];agua=d['agua'];sal=d['sal'];pi=d['poros'];gr=d['grano'];rot=d['agrietado']
 h,w=gr.shape
 xx,yy=ejes(gr.shape)
 x,y=np.broadcast_arrays(xx/K+x0,y0-(inicio+yy)/K)
 D=d['borde'];coche=d['calzada'];goma=d['paso'];ao=d['zonas']
 ad=.62*gr+.24*pi+.21*sal
 alter=.19*gr+.73*pi+.15*n
 war=.0016*n+.0007*polvo+.00136*sal+.00225*alter
 # Un zócalo de canto menudo recoge el agua de las alas y el paso técnico posterior.
 galeria=(y>5.86)&(x>-18.44)
 lateral=(x>18.48)&(y>-5.9)
 faja=(y>-6.57)&(y<-5.81)&(abs(x)>8.95)&(abs(x)<18.54)
 senda=(x<-22.9)&(y<-5.86)
 caja=(x<-18.8)&(y<3.12)&(y>-7.8)
 # Despiece. Mantener el eje de los arcos. Reparaciones de dos épocas y rectificación en la tapia.
 xp=np.where(senda|caja,(x+25.8)*.878-(y+1.62)*.48,x)
 yp=np.where(senda|caja,(x+25.8)*.48+(y+1.62)*.878,y+7.82)
 xx=np.where(lateral,y,xp);yy=np.where(lateral,x-18.5,yp)
 m=xx/.782;k=yy/.782
 a=np.floor(m);b=np.floor(k)
 parcial=((a==1)&(b==-5))|((a==4)&(b==-5))|((a==-6)&(b==-6))|((a<=-14)&(a>=-17)&(b==-2))|((a==8)&(b>=-3)&(b<=-2))
 chica=senda|caja|galeria|lateral|parcial
 f0=(m-a)*.782;f1=(k-b)*.782
 tx=np.minimum(f0,.782-f0);ty=np.minimum(f1,.782-f1)
 tx=np.where(chica,np.minimum(tx,abs(tx-.391)),tx)
 ty=np.where(parcial|senda,np.minimum(ty,abs(ty-.391)),ty)
 borde=np.minimum(tx,ty)
 ab=a+np.floor(f0/.391)*chica*.41
 ba=b+np.floor(f1/.391)*(parcial|senda)*.37
 vigor=np.sin(ab*57.17+ba*97.81+1.831*np.cos(a*59+b*7.5))
 matiz=np.sin(a*561.318-b*451.44+np.cos(ab+ba*3.0))
 # Filete de granito teñido, dos franjas delante de los arcos y dos tiras del acceso.
 banda=np.minimum(abs(y+9.082),np.minimum(abs(abs(x)-4.343),abs(y+13.01)))
 cartela=np.minimum(abs(y+9.082),abs(y+13.01))+abs(abs(x)-4.343)
 esquina=escalon(.323,.311,cartela+war)
 cerca=escalon(4.47,4.40,abs(x))*escalon(-13.14,-13.08,y)*escalon(-8.955,-9.011,y)
 tira=np.maximum(escalon(.075,.064,banda+war)*cerca,esquina)*(1.-.55*escalon(.58,1.55,n+.26*sal+.28*ad))
 lateral2=np.maximum(escalon(.016,.006,abs(banda-.072)+war)*cerca*(1.-esquina),escalon(.021,.006,abs(cartela-.27)+war))
 # En las dos fajas de la calle, piezas cortas sonrojadas y canto más claro.
 zona=(D>.0)&(coche>-.01)
 cenefa=(coche>-.268+war)&(coche<.057+war)&(D>.13)
 guarda=(D<.188+war)&(coche<-.15)&(y<5.7)&(x<18.12)
 acera=escalon(-.019,.026,coche+war)
 lista=(tira>.38)|cenefa|guarda
 estrecho=escalon(.028,.018,abs(coche+.122+war))
 # Empedrado trabado sobre el asfalto antiguo.
 u,v,ii,jj=juntas((x+.48)*.921+(y+3.45)*.389,(y+1.43)*.921-(x+2.35)*.389,.276,.164,1)
 canto=np.minimum(u,v)
 sillar=np.sin(ii*59.61+jj*8.717+3.67*np.cos(ii+jj*7.28))
 granillo=np.cos(ii*91.152+jj*7.71+8.26*np.cos(ii*5.7+jj*3.4))
 mat=np.minimum(modul((x+.7*y)*.774,.345),modul((y-.7*x)*.774,.24))
 feston=np.where(tira>.38,np.minimum(np.minimum(modul(x,.391),modul(y+9.24,.391)),abs(banda-.095)),mat)
 # Un encuentro de asfalto reparado en los extremos y algún parche sin adoquín.
 tar=escalon(7.23,9.12,y+.29*n+.08*gr)*escalon(-18.38,-19.9,x)
 tar=np.maximum(tar,escalon(-17.7,-19.35,y+.5*(x+12.1)+.126*n+.045*gr)*escalon(-8.,-10.0,x))
 rem=escalon(.58,1.25,agua+.27*n-.18*gr)*escalon(.42,1.51,-polvo)
 parche=np.maximum(tar,.93*rem)*acera
 sep1=np.where(zona,canto,borde)
 sep=np.where(lista,feston,sep1)
 sep=np.where(tira>.32,np.minimum(abs(banda-.072),np.where(abs(x)>4.22,modul(y+.11,.39),modul(x,.39))),sep)
 sep=np.where(esquina>.42,abs(cartela-.139),sep)
 sep=np.where(guarda,np.minimum(abs(D-.19),mat),sep)
 deficit=escalon(.81,1.425,n+.64*agua+.29*gr+.33*pi)
 ang=np.maximum(tx,ty)
 desport=escalon(.10,.008,ang)*escalon(.53,1.24,agua+.67*sal+.25*gr+.11*pi)
 error=war-deficit*.009-.016*desport
 junta=escalon(.001,np.where(zona,.014,.0115),sep+error)
 junta=junta+(1.-junta)*parche
 boca=(1.-parche)*caida(np.maximum(sep+error,.00),.026)
 # Escurrido y suciedad en charnelas y pies de hierro.
 derrame=np.zeros_like(n)
 for px,py,ang in IMBORNALES:
  if py>y[0,0]+2.5 or py<y[-1,0]-2.5:continue
  fa=1.84 if (px<-17 and py<-5.) else 1.
  val=np.hypot((x-px+.034*n)/(.446*fa),(y-py+.06*sal)/(.74*fa))
  derrame=np.maximum(derrame,escalon(1.67,.17,val+.14*pi+.18*gr))
 mancha=sat(.58*derrame+.46*escalon(.36,1.94,agua+.65*n)+.18*ao+.41*caida(D,.38))
 verdin=escalon(.39,1.61,-polvo*.42+agua*.38+sal*.27+.15*gr+mancha*.76)*sat(boca*.49+ao*.86+caida(D,.46)+.45*derrame)
 piedra=tono(color([129.5,124.5,114.3]),7.7*vigor+4.97*matiz+3.46*sal+6.7*parcial)
 piedra[:,:,0]+=matiz*2.7
 piedra[:,:,2]+=np.cos(a*182.-b*8.9)*2.9
 piedra=mezcla(piedra,tono(color([116,111,103]),12*vigor),.62*(galeria|lateral|caja|senda))
 cal=tono(color([86.4,84.8,78.1]),sillar*12+granillo*7+goma*11)
 cal[:,:,0]+=sillar*5
 cal[:,:,2]+=granillo*5
 c=mezcla(piedra,cal,acera)
 c=mezcla(c,tono(color([76,74,68]),6*n+goma*9),parche)
 c=mezcla(c,tono(color([121,107,93]),sillar*12+polvo*6+17*estrecho),cenefa*.86)
 c=mezcla(c,tono(color([109.,89.,78.]),matiz*11+5*pi+21*esquina*(cartela<.14)),tira)
 c=mezcla(c,tono(color([113,108,97]),sal*11+3*matiz),guarda*.85)
 c=tono(c,polvo*8.6+n*7.9+pi*4.9+gr*6.13+ad*3.1+escalon(.61,1.4,ad+pi*.37)*16.1)
 fractura=escalon(.035,.95,rot)*escalon(-1.01,.36,vigor+.36*n+.32)
 c=mezcla(tono(color([62.,58.,49.]),n*9.+14*ad),c,junta)
 c=tono(c,(-11.*boca-13*deficit-19*mancha-23.*desport*sat(boca*2.)-53.*fractura-24*lateral2))
 c=mezcla(c,tono(color([60.,68.,41.]),22.*pi+18.*ad),.74*verdin)
 c*=np.clip(1.-.55*ao-.09*caida(D,.33),.33,1.)[...,None]
 # Escorrentía contra el bordillo y en el callejón de servicio, que queda en sombra.
 humedad=sat((.45+.44*n+.47*agua+.21*sal+.085*gr)*(.57+.32*galeria+.16*caja))
 orilla=sat(1.04*caida(D,.23)+.55*caida(D,.58)*humedad+.41*caida(coche+.32,.42)*humedad)
 limo=sat(orilla*(.6*humedad+.45*verdin+.10*n+.19*sal+.11*ad+.28*boca))
 c=mezcla(c,tono(color([71.,74.,49.]),n*9.5+sal*4.8+gr*12+pi*7),.61*limo)
 c*=np.clip(1.-.11*orilla-.06*humedad*(.42+.37*(~zona)),.69,1.)[...,None]
 H=.13*ad+.096*sal+.113*pi+.072*gr+.15*polvo+.124*matiz+.12*agua
 H+=junta*(.81+.40*acera)+.075*vigor+.12*granillo*acera-.264*boca-.714*fractura-.18*deficit+.22*verdin-.25*lateral2
 spec=np.clip(4.7+2.7*pi+5.1*mancha-2.6*verdin+5.2*goma,.4,21)
 rug=np.clip(.879-.127*mancha+.026*n+.009*gr-.021*junta,.56,.952)
 relieve_registros(x,y,c,H,spec,rug,n,gr)
 raiz=d['raiz']/255.;hoja=d['hoja']/255.
 a=ndi.gaussian_filter(raiz,2.52)
 b=ndi.gaussian_filter(raiz,7.3)
 man=sat(.71*raiz+.48*a+1.24*b+.65*(a+b)*(.38*n+.76*ad+gr*.32))
 c=mezcla(c,tono(color([46.,48.,29.]),sal*6+pi*5+12*ad+7.*gr),man)
 H-=.32*man;spec*=1.-.6*man
 hoja_a=(hoja>.04).astype(F)
 sombra=ndi.gaussian_filter(hoja_a,1.04)
 c*=np.clip(1.-.7*sombra,.67,1.)[...,None]
 seco=tono(color([78.,66.,36.]),-23.+58*hoja+12.*sal+9.4*ad+4*gr)
 seco[:,:,1]+=11.*np.sin(hoja*17.27)
 seco[:,:,0]+=9.*np.cos(hoja*13.39)
 c=mezcla(c,seco,.92*hoja_a)
 H+=hoja_a*(.24+.32*hoja)-.11*sombra
 return entero(c),H.astype(F),rug.astype(F),spec.astype(F)
