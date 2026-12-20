"""M01. Pavimento continuo de 26,56 por 13,28 metros, sin repetición entre puertas."""
from materia import *
def terrazo(dest):
 dest.mkdir(exist_ok=True,parents=True)
 r=np.random.default_rng(4138)
 s=(2048,4096);a,b=ejes(s);x=(a+.5)*26.56/4096.-19.48;y=6.64-(b+.5)*13.28/2048.
 def caja(u,v,w,h):
  return np.hypot(np.maximum(abs(x-u)-w*.5,0),np.maximum(abs(y-v)-h*.5,0))
 def marca(u,v,w,h):
  return np.exp(-(((x-u)/w)**2+((y-v)/h)**2))
 def pincel(u,v,d,e,ancho):
  dx=d-u;dy=e-v
  t=sat(((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy))
  return np.exp(-((x-u-t*dx)**2+(y-v-t*dy)**2)/(ancho*ancho))
 # Paños y perímetros según las medidas de la planta M01. Centrar las piezas en los dos vanos.
 ala=x<-6.2
 X=x+np.where(ala,F(12.20),F(0.))
 Y=y-np.where(ala,F(.315),F(0.))
 sucio=fractal(r,s,[(129,.84),(68,.51),(31,.38),(16,.22),(8,.18),(3,.13)])
 casc=fractal(r,s,[(15,.47),(8,.46),(4,.38),(2,.31)])
 granito=r.standard_normal(s,dtype=F);marmol=ruido(r,s,24,7)
 # Distancia al borde interior. El giro de cada cenefa es una sola loseta, con su rombo y roseta.
 col=np.where(ala,F(21),F(20))
 u=X/.24+.5;v=Y/.24+.5
 i=np.floor(u);j=np.floor(v)
 fugax=abs(u-i-.5);fugay=abs(v-j-.5)
 diam=fugax+fugay
 banda=((np.abs(i)==col)&(np.abs(j)<=21))|((np.abs(j)==21)&(np.abs(i)<=col))
 esq=(abs(i)==col)&(abs(j)==21)
 afuera=(abs(i)>col)|(abs(j)>21)
 lado=np.where(abs(i)==col,fugax,fugay)
 li=np.minimum(.5-fugax,.5-fugay)
 # Pulimento del paso en el centro y franja exterior de piedra gris.
 par=np.mod(i+j,2)
 linea=escalon(.362,.377,lado)+escalon(.316,.327,lado)-escalon(.338,.353,lado)
 loza=mezcla(color([160,139,112]),color([86,83,72]),par)
 loza=mezcla(loza,mezcla(color([133,111,85]),color([96,86,74]),par),afuera*.74)
 roseta=escalon(.342,.317,diam+.01*casc)
 filete=np.where(esq,escalon(.333,.353,np.maximum(fugax,fugay)),sat(linea))
 faja=mezcla(color([175,153,120]),color([69,70,59]),sat(roseta+filete))
 faja=mezcla(faja,color([161,102,64]),escalon(.155,.127,diam))
 faja=mezcla(faja,color([189,164,119]),escalon(.113,.084,diam)*esq)
 loza=mezcla(loza,faja,banda)
 li=np.where(banda,np.minimum(li,abs(diam-.328)+.002),li)
 esquina=escalon(.179,.023,1.-diam+.039*casc)
 canto=escalon(.001,.043,li+.0071*casc+.002*granito-.05*esquina)
 variacion=np.sin(i*19.28+j*13.31+np.sin(i+j*34.8)*7.19)*8.55
 poros=escalon(.94,1.66,casc*.55+granito*.62)-escalon(-1.26,-1.69,granito*.71)
 c=tono(loza,variacion+granito*4.9+poros*19+marmol*3.1+sucio*6.2)
 c=mezcla(tono(color([71,62,47]),casc*9+granito*9),c,canto)
 h=1.48*canto-.76*esquina+.097*poros+.049*granito+.126*sucio+variacion*.045
 del faja,loza,u,v,par,roseta,linea,esq,afuera,banda,li,filete,lado,diam,fugax,fugay,marmol
 # Grietas capilares y piezas arrancadas en el perímetro. Las juntas están a escala de la baldosa.
 falla=rotura(s,5552,48,.65)
 rota=np.zeros(s,'f')
 for iz,jz,ang,dp in [(-15,19,-1,.87),(-15,20,1,-.54),(-19,18,-1,-.75),(-10,-19,1,.56),(-13,-23,1,.43),
                       (4,-24,-1,-.84),(5,-24,1,.6),(12,-4,-1,.95),(20,2,-1,.93),(-2,24,1,.38),
                       (-64,-22,1,-.61),(-64,-23,-1,.16),(-63,-22,-1,-.52),(-39,24,-1,-.45),(-30,-20,1,.81),
                       (-68,21,-1,.64),(-71,19,1,.85),(-69,-1,-1,.83)]:
  xc=(iz*.24 if iz>-26 else (iz+51)*.24-12.20);yc=.24*jz+(.315 if xc<-6.2 else 0)
  Xx=X if xc>=-6.2 else X-12.20
  yy=Y if xc>=-6.2 else Y+.315
  near=np.maximum(np.abs(Xx-xc),np.abs(yy-yc))
  limite=(Xx-xc)*ang+(yy-yc)*(.78 if jz%2 else -.65)
  dent=.014*casc+.004*granito
  a0=escalon(.124,.109,near+dent*.46)*escalon(.14*dp,.14*dp+.013,limite+dent)
  np.maximum(rota,a0,out=rota)
  del a0,near,limite,dent
 c=mezcla(c,tono(color([95,82,64]),granito*15+poros*21+casc*10),rota)
 h-=2.96*rota+.58*falla
 c=tono(c,-43*falla-18*esquina)
 # Polvo atrapado por rodapiés y muebles, aureola de tierra en la entrada, roce de la cola de viajeros.
 cerca=np.minimum(abs(y-np.where(ala,F(-5.51),F(-6.14))),np.minimum(abs(y-6.14),abs(x+18.14)))
 cerca=np.minimum(cerca,abs(x-5.84))
 cerca=np.where((x<-17.3)&(y>3.512)&(y<6.),1.92,cerca)
 cerca=np.where((abs(x)<1.39)&(y<-4.92),1.92,cerca)
 for z,Z0 in [(-6.12,-4.78),(1.6,2.712),(5.226,6.14)]:
  cerca=np.minimum(cerca,caja(-6.0035,(z+Z0)*.5,.393,Z0-z))
 pie=np.zeros(s,'f')
 for xc,yc,w,d in [(-12.29,5.6,3,.4),(-3.357,5.64,2.64,.42),(5.32,-2.49,.44,2.57),
                   (0.,6.065,1.52,.109),(-3.857,-6.04,1.43,.178),(-10.94,-5.43,1.46,.138),(-3.339,4.746,.58,.307)]:
  a0=caja(xc,yc,w,d)
  np.maximum(pie,np.exp(-a0*4.12),out=pie)
 for a0,b0,a1,b1 in [(-17.55,4.82,-14.554,3.291),(-14.55,3.3,-5.78,-1.85),(-6.21,-1.69,-1.4,-3.93),(-1.42,-3.92,.1,-6.5),(-4.42,-1.17,2.96,1.608),(2.881,1.741,.074,-5.72)]:
  tr=pincel(a0,b0,a1,b1,1.49)
  if a0==-17.55:paso=tr
  else:np.maximum(paso,tr,out=paso)
 for start,end in [((3.20,5.85),(3.20,3.27)),((3.20,3.27),(4.68,1.791)),((4.68,1.791),(5.89,1.791))]:
  np.maximum(pie,pincel(*start,*end,.29),out=pie)
 polvo=np.exp(-cerca*2.85)+pie*.4
 umbral=marca(-18.27,4.746,2.27,1.128)+marca(0,-6.25,1.359,2.03)
 mancha=marca(-7.474,5.678,1.355,.82)+marca(-15.245,-5.549,1.874,1.377)+marca(-4.053,-5.713,1.664,1.022)+marca(5.526,.54,1.166,1.248)
 barro=sat(escalon(-.26,1.627,casc*.36+sucio*.6+umbral*.91+mancha*.81+polvo*.56)*(.065+.75*umbral+.57*mancha+.38*polvo)+.18*umbral)
 c=mezcla(c,tono(color([94,78,56]),granito*14.+poros*16+casc*9+sucio*5),barro)
 c=mezcla(c,tono(color([141,124,101]),sucio*5+casc*6+granito*7),sat(polvo*.147+paso*.188+.04*sucio))
 # Contactos de patas y perfiles. Evitar cualquier sombra proyectada ligada a una hora del día.
 c*=np.maximum(.34,1.-pie*.33-.35*np.exp(-cerca*9.)-.069*polvo-.11*barro)[...,None]
 for X1,Y1,W1 in [(-12.29,5.564,3.018),(-3.357,5.637,2.71),(5.331,-2.491,2.56)]:
  for lado in (-1,1):
   for largo in (-.258,.21):
    rel=(W1/2-.103)*lado
    dx,dy=(largo,-rel)if X1>0 else(rel,largo)
    c*=1.-.33*marca(X1+dx,Y1+dy,.133,.125)[...,None]
 h+=.24*barro*casc
 rug=np.clip(.63+.052*sucio+.021*granito+.17*(1.-canto)+.163*barro-.235*paso+.253*rota,.28,.97)
 sp=5.1+23.*sat(1.-rug)+poros*3.4
 escribir(dest,'dameros',c,h,rug,sp,.924)
if __name__=='__main__':terrazo(T/sys.argv[1]/'texturas')
