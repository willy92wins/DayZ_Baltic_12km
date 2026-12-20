"""Moskovski. El despiece y la escorrentía siguen el arco real de la plataforma, en metros."""
from intemperie_zinc import *
from cabecera import tablero,EXT
LIMITES=(0,11,21,32,42)
# Eje del andén en horizontal del mapa UV. Las juntas de dilatación coinciden
# con las cuatro bandas del atlas y con el empalme entre los dos modelos.
def metros(j):
 s=tablero()[1]
 return s[LIMITES[j]],s[LIMITES[j+1]]
def uv(j,d,u,lado=False):
 a,b=metros(j)
 return np.column_stack((16+(d-a)*(4064/(b-a)),1024*j+(720+u*(284/1.49) if lado else 16+u*(660/3.18))))/4096.
def loseta(s,j):
 r=np.random.default_rng(4338+j*3357)
 X,Y=ejes(s);a,b=metros(j)
 u=(Y-16)*(3.18/660)
 x=(X-16)*F((b-a)/4064)
 y=(Y-720)*F(1.49/284)
 d=x+F(a)
 gr=r.standard_normal(s,dtype=F)
 polvo=fractal(r,s,[(140,.58),(49,.44),(16,.25),(5,.21),(2.6,.19)])
 liso=ruido(r,s,250,101)
 arido=ruido(r,s,2.1)*.52+gr*.52+ruido(r,s,4.7)*.23
 gota=lluvia(r,s)
 torcido=(ruido(r,s,22)*.00086+arido*.00149+polvo*.00115)
 corte=abs(torcido)+.0001
 pa=(b-a)/round((b-a)/1.50)
 i=np.floor(x/pa)
 h0=np.floor(u/.960)
 # Albardilla en grandes piezas sobre el canto. Losas de reposición y canaleta.
 bord=u<.420;tras=u>2.993
 v=(u-.42)/.86
 k=np.floor(v)
 lx=modul(x,pa)
 ly=modul(u-.42,.86)
 m=modul(x,pa*.5)
 calzada=np.minimum(lx,ly)
 z=np.where(bord,np.minimum(m,.420-u),np.where(tras,np.minimum(lx,abs(u-3.0)),calzada))
 z=np.minimum(z,abs(u-3.0))
 juntas=escalon(.001,.010,z+torcido)
 boca=1-escalon(.009,.058,z+4*torcido)
 # Manchas distintas para cada prefabricado y desconchones en los cantos.
 num=np.where(bord,2*i+(x%pa>.5*pa),i)
 random_slab=np.sin(num*701.13+k*37.69+5.1*j+np.cos(num*14+k*371))
 sal=escalon(.51,1.9,arido*.51+polvo*.69+liso*.273)
 w=sat((.38-u)*2.1)+sat((u-2.37)*1.5)
 perif=sat(w+caida(z,.038)*.61)
 pizca=escalon(.57,1.38,arido*.73+polvo*.59)
 erosion=escalon(.33,1.18,perif*.84+polvo*.494+.26*gr+.19*arido-.26)
 grietas=rotura(s,578+j*71,12,.92)*juntas
 eflo=escalon(.87,1.67,polvo*.75+gota*.17+arido*.18)
 verdin=escalon(.35,1.3,-polvo*.72+gota*.2+arido*.16)*sat(.49*boca+sat((u-2.63)*2.68)+.17*sat((.33-u)*4.))
 sombra=caida(u-3.16,.19)*(21+polvo*6)
 base=mezcla(color([118,111,101]),color([154,149,139]),sat(.52+.28*polvo+.13*liso+.23*random_slab))
 base=tono(base,6.*bord+sal*6.+arido*9.+3.*gr+2.6*liso)
 base=mezcla(base,tono(color([103,95,82]),19*arido),erosion*.43)
 base=tono(base,eflo*15.-sombra-boca*12.+pizca*8.-grietas*59.-verdin*8.)
 base=mezcla(base,color([59,68,43]),verdin*.76)
 base=mezcla(tono(color([51,49,41]),arido*12+polvo*10),base,juntas)
 # Vestigios de cal sucia en la cara del cantil. Nada flotando por encima.
 raya=escalon(.072,.067,abs(u-.272+torcido*.86))
 queda=escalon(-1.06,.32,polvo*.48+arido*.46-erosion*.77+.57+ruido(r,s,37,8)*.16)
 marca=raya*queda*juntas*(1.-grietas)
 base=mezcla(base,tono(color([193,183,146]),arido*10+polvo*8+gota*5),marca*.90)
 rug=.83+arido*.021+erosion*.048-.057*marca
 hi=.075*arido+.032*polvo+.021*gr+.091*pizca-.168*erosion+juntas*.83-boca*.094-.47*grietas+.046*marca
 # Sumideros contra el borde interior. Placa, cerco, ranuras, cuatro pasadores oxidados.
 for cx in (pa*(1.59+(j%3)),pa*(int((b-a)/pa)-1.4)):
  xx=x-cx;yy=u-2.838
  dx=np.abs(xx);dy=np.abs(yy)
  disco=np.sqrt((dx-.201)**2+(dy-.107)**2)
  fuera=np.maximum(dx-.254,dy-.138)
  com=escalon(.035,.0,fuera)
  flujo=caida(xx,.251)*caida(yy,.218)
  grata=escalon(.006,.0,fuera)
  filo=escalon(.012,.017,-fuera)
  raja=escalon(.0115,.0067,modul(xx,.038))*escalon(.102,.087,dy)*escalon(.203,.192,dx)
  tornillo=escalon(.012,.006,disco)
  oxido=escalon(.2,.91,gota*.37+polvo*.63+arido*.22+.4*caida(disco,.035))
  placa=tono(mezcla(color([61,63,59]),color([122,75,42]),oxido),arido*9+polvo*7+filo*15+tornillo*48-raja*57)
  base=mezcla(tono(base,-flujo*(8.+gota*5.)-com*36),placa,grata)
  hi=hi*(1-grata)+(1.28-filo*.41+arido*.063+tornillo*.9-raja*.9)*grata-com*(1-grata)*.58
  rug=rug*(1-grata)+(.44+oxido*.32)*grata
 # Oscurecimiento bajo las patas, suciedad arrastrada hacia el borde exterior.
 for cx in (11.4,28.25,45.95,61.6):
  if not (a-1<=cx<=b+1):continue
  carril=cx in (11.4,61.6)
  mx=.67 if carril else .99
  for sgn in (-1,1):
   huella=caida(x+a-(cx+sgn*mx),.125)*caida(u-(2.78 if carril else 2.98),.16)
   base=mezcla(base,tono(color([71,50,35]),arido*11.),huella*.77)
 # Paramento vertical de los dos frentes. El remate y la junta casan con la hilada superior.
 bocel=y<.192
 th=np.where(bocel,m,lx)
 tablon=modul(y-.203,.333)
 junta=np.minimum(th,abs(y-.19))
 rain=escalon(.21,1.078,gota*.65+polvo*.248+caida(lx,.064)*.47+arido*.115)*caida(y-.146,.4)
 limo=escalon(.57,1.34,y+polvo*.34+arido*.106+gota*.28)
 flow=16*rain+sat((y-.24)*2)*25+caida(y-.197,.069)*28+caida(th,.043)*9
 surco=escalon(.006,.0025,tablon)*(y>.20)
 incl=escalon(.002,.012,junta+torcido)
 f=tono(color([136,129,117]),polvo*10+arido*11+gota*5+liso*4+10*bocel-flow-grietas*40+surco*9)
 f=mezcla(f,tono(color([59,65,41]),arido*9+gota*6),limo*.69)
 f=mezcla(tono(color([48,45,38]),arido*11),f,incl)
 alt=arido*.097+gota*.035+incl*.87+polvo*.056+.12*surco-.46*grietas
 # Años de intemperie. Los depósitos de la cuneta entran por las juntas de atrás
 # y hay tres reparaciones de color distinto en todo el recorrido.
 bajo=escalon(.15,1.19,polvo*.59+gota*.19+gr*.23-liso*.29+.38)
 raiz=sat((u-2.37)*1.31+caida(z,.04)*.55-.195)
 resto=raiz*bajo
 base=mezcla(base,tono(color([71,73,53]),arido*14.+polvo*6),resto*.76)
 base=tono(base,-10.7+6.2*arido+4.4*polvo-9*erosion-24*grietas)
 for tramo,los,hil in [(0,6,0),(1,3,2),(2,9,1),(3,7,0)]:
  if j==tramo:
   chapa=((i==los)&(k==hil)).astype(F)
   base=mezcla(base,tono(color([95,92,86]),arido*13+polvo*8+9*grietas),.59*chapa*juntas)
 lija=caida(u-.272,.102)*escalon(.55,1.25,polvo*.93+gr*.24+arido*.3)
 base=mezcla(base,tono(color([102,100,88]),arido*13+polvo*3),lija*.86)
 hi+=.075*resto-.078*lija-.21*erosion
 fr=Y>697
 return mezcla(base,f,fr.astype(F)),np.where(fr,alt,hi),sat(np.where(fr,.863-.09*rain,rug)),np.where(fr,6+rain*8,7+2*marca+sat(.77-rug)*58.)
def hormigon(dest):
 imprimir(dest,'muelle',4096,4096,[(j*1024,(j+1)*1024,lambda s,k=j:loseta(s,k))for j in range(4)])
if __name__=='__main__':
 dest=T/sys.argv[1]/'texturas';dest.mkdir(exist_ok=True,parents=True)
 assert not any(dest.glob('muelle_*.png'))
 hormigon(dest)
