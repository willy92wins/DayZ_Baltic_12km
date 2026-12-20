"""Atlas de la cabecera. Piedra partida, hierro, roble y las dos placas esmaltadas."""
from intemperie_zinc import *
from rotulos import texto,lerot
def balasto(s):
 r=np.random.default_rng(902121)
 x,y=ejes(s);w=s[1];h=s[0]
 por=r.standard_normal(s,dtype=F)
 nube=fractal(r,s,[(131,.59),(51,.42),(19,.27),(8,.16),(2,.157)])
 q=ruido(r,s,3.8)*.16+por*.097
 # Vecinos de cada grano, con arista recta de fractura y facetas inclinadas.
 nc,nf=482,124
 u=x*(nc/w);v=y*(nf/h)
 cr,fl=u.astype(np.int32),v.astype(np.int32)
 a1,a2,pend,calor,taman,plano=(r.uniform(.045,.955,(nf,nc)).astype(F)for _ in range(6))
 d0=np.full(s,9.,F);d1=d0.copy();tono1=np.zeros(s,F);voz=tono1.copy();cu=tono1.copy();cx=tono1.copy()
 for j in (-1,0,1):
  for i in (-1,0,1):
   idx=((fl+j)%nf,(cr+i)%nc)
   dx=(u-(cr+i)).astype(F)-a1[idx]
   dy=(v-(fl+j)).astype(F)-a2[idx]
   ang=(pend[idx]-.5)*1.13
   dist=dx*dx+dy*dy+ang*dx*dy*.53-(taman[idx]-.5)*.212
   z=dist<d0
   d1=np.where(z,d0,np.minimum(d1,dist))
   d0=np.minimum(d0,dist)
   tono1=np.where(z,plano[idx],tono1)
   voz=np.where(z,calor[idx],voz)
   cu=np.where(z,ang*dx+dy*(plano[idx]-.5),cu)
   cx=np.where(z,dx*(calor[idx]-.5)*1.7+dy*ang,cx)
 # Envejecido pardo en la caja, grava más clara a la intemperie.
 frac=escalon(.0,.181,d1-d0+q*.17)
 plano1=escalon(.026,.109,cx+cu*.49+q*.16)
 alt=frac*(.857+.38*cu+.21*plano1+.37*voz)-sat(d0)*.43+q*.437
 a=mezcla(color([87,90,90]),color([126,106,82]),sat(.19+.87*voz+.21*nube))
 g=tono(a,64*(tono1-.5)+cu*29+plano1*20+q*43+por*4+nube*12.-sat(d0)*18.-19.*(1.-frac))
 c=mezcla(tono(color([47,40,31]),por*6+nube*9),g,escalon(-.051,.105,d1-d0+q*.21)*.97)
 # Aceite viejo sobre el eje, polvo oscuro bajo los patines y suciedad del hombro.
 t=(y-480)*6.20/936
 mal=caida(t,.37)*sat(.58-nube*.54+q)+caida(abs(t)-.73,.155)*.78
 suelo=sat((abs(t)-1.53)*.79+nube*.309+q*.5)
 c=mezcla(c,tono(color([92,78,59]),nube*11+por*11),suelo*.68)
 c=tono(c,-mal*30-12*suelo+por*6.-5.)
 return c,alt*(1-.39*suelo),.849-.16*mal,5.+12*mal
def roble(s):
 r=np.random.default_rng(23311);x,y=ejes(s)
 xx=x%1024.;yy=y%112.
 p=((y//112)*4+x//1024).astype('int32')
 tosco=p<12
 trav=p<5
 # 5 durmientes, 7 tablones de rampa, 6 listones de asiento, 6 de respaldo.
 a=r.uniform(-1,1,24).astype(F)
 rec=r.uniform(-1,1,24).astype(F)
 por=r.standard_normal(s,dtype=F)
 broad=ruido(r,s,154,40)*.79+ruido(r,s,63,12)*.36
 dev=ruido(r,s,146,69)*1.58+ruido(r,s,446,12)*1.25
 nudo=(xx-514-a[p]*389)/58;nd=(yy-51+rec[p]*31)/19
 D=np.sqrt(nudo*nudo+nd*nd)
 osc=sat(1.47-D)*.78
 ond=yy+dev+9.5*nd*caida(D,.86)+a[p]*xx*.009
 v=np.sin(ond*1.21+ruido(r,s,73,3)*.51)+.38*np.sin(ond*2.9)
 veta=ruido(r,s,135,2.1)*.52+ruido(r,s,41,1.43)*.374+.257*v
 vet=ruido(r,s,68,4.2)
 astilla=escalon(.98,1.73,veta-por*.22+vet*.16)
 ranura=escalon(.92,1.53,ruido(r,s,108,1.2)+v*.14+por*.07)*sat(.5+broad*.58)
 raiz=osc*(1.18+np.sin(D*25)*.37)
 c=mezcla(color([96,73,52]),color([149,136,112]),sat(.68+broad*.24+rec[p]*.34))
 c=mezcla(c,color([55,43,32]),np.where(trav,.743,np.where(tosco,.23,.09)).astype(F))
 sombre=caida(np.minimum(yy,112-yy),6.)+caida(np.minimum(xx,1024-xx),24.)*.57
 c=tono(c,por*6.-raiz*33+veta*11.4+astilla*14.-ranura*42.+broad*8.-sombre*27+8*a[p])
 altura=.104*veta+.054*por-.129*raiz-.51*ranura+.153*astilla-sombre*.29
 sal=escalon(-.44,.24,broad*.56+vet*.23+veta*.19+por*.141-sombre*.53-.25*raiz)
 barniz=sal*(1.-tosco.astype(F))*(1-sat(ranura*.94))
 pintura=mezcla(color([46,70,65]),color([65,94,83]),sat(.48+.25*vet+.6*a[p]))
 c=mezcla(c,tono(pintura,por*4+veta*7+vet*5-sombre*15.),barniz)
 # Forja de las puntas de la tarima y desgaste al pisarla.
 ox=abs(abs(xx-512)-384)
 punta=np.sqrt(ox*ox+(abs(yy-56)-23)**2)
 metal=escalon(5.4,3.55,punta)*(tosco&~trav)
 halo=caida(punta,12.5)*(tosco&~trav)*sat(.67+broad*.26)
 c=tono(c,caida(xx-497,237)*19*(tosco&~trav)-halo*39)
 c=mezcla(c,tono(color([49,45,38]),por*7.+vet*9.),metal)
 # Los tablones que pisan los viajeros pierden color y se abren en las testas.
 rampa=(tosco&~trav).astype(F)
 perdida=escalon(-1.,1.05,broad+.39*vet+.23*por)
 negro=caida(np.minimum(yy,112-yy),6.)+caida(np.minimum(xx,1024-xx),38.)*.6
 carcoma=escalon(.8,1.69,ruido(r,s,46,2.1)+veta*.47+ranura*.7)*sat(.55+negro+vet*.19)
 c=mezcla(c,tono(color([112,112,101]),por*11.+vet*16+veta*11-42*raiz),perdida*rampa*.79)
 c=tono(c,-rampa*(17.+43*negro+9*a[p])-carcoma*31.-4.*veta)
 altura=altura+metal*.79+.16*barniz-.28*halo-rampa*negro*.31-.38*carcoma
 return c,altura,.843-.145*barniz-.23*metal,7.+10.*barniz+13*metal
def perfil(s):
 r=np.random.default_rng(947);x,y=ejes(s);p=r.standard_normal(s,dtype=F)
 costra=fractal(r,s,[(62,.44),(24,.41),(10,.283),(3,.29),(2,.23)])
 hilo=ruido(r,s,93,1.4);estria=ruido(r,s,19,4)
 # Alma de carril, cabeza pulida, pletina verde, acero oscuro.
 tabla=color([[113,68,42],[123,125,124],[50,70,69],[61,58,53]])
 ran=(y//36).astype(int)
 picado=escalon(.28,.92,costra+.16*p+.137*estria+.57*(ran==0)-.69*(ran==1))
 c=tono(tabla[ran],costra*10+hilo*6+5.*p+estria*5)
 c=mezcla(c,tono(color([124,74,43]),p*9+costra*13+estria*14),picado*.92)
 c=tono(c,escalon(.95,1.57,costra+p*.139)*-44+caida(y-54.,7.)*38.)
 altura=picado*.28+hilo*.053+p*.041+costra*.118
 c=tono(c,-12.*(ran==1)-9.*(ran==0)+4.*estria)
 return c,altura,.59+.21*picado-.24*(ran==1),24+43.*(ran==1)-11*picado
def placas(s):
 r=np.random.default_rng(322114);x,y=ejes(s);p=r.standard_normal(s,dtype=F)
 img=Image.new('RGB',(s[1],s[0]),(44,55,60));g=ImageDraw.Draw(img)
 # 272 px. Los bordes tienen extrusión propia en el modelo.
 mar=(35,57,70);cal=(222,210,175)
 lerot(g,(11,10,1429,261),mar,cal,'МОСКОВСКИЙ',149,'arialbd')
 lerot(g,(1451,10,1698,261),cal,mar,'1',208,'arialbd')
 # Viga de topera antiguamente pintada a franjas rojas y blancas.
 g.rectangle([1728,0,4095,271],(133,52,35))
 for x0 in range(1840,4182,476):
  g.polygon([(x0,0),(x0+171,0),(x0+7,272),(x0-164,272)],(193,179,144))
 g.rectangle((1727,0,1753,272),(74,50,37))
 g.rectangle((4067,0,4095,272),(74,50,37))
 c=np.asarray(img,dtype=F)
 nube=fractal(r,s,[(174,.55),(51,.41),(18,.29),(7,.22),(3,.23)])
 l=lluvia(r,s)
 borde=np.minimum(y,272-y)
 grano=caida(borde,26.)+caida(abs(x-1724.),19.)
 ss=escalon(.62,1.47,nube*.77+l*.31+p*.249+.72*grano+.48*(x>1710))
 ox=escalon(.89,1.51,nube*.77+l*.39+p*.183+.74*grano+.44*(x>1710))
 metal=tono(color([68,61,52]),p*7.+l*11+12*nube)
 c=mezcla(c,metal,ss)
 c=mezcla(c,tono(color([128,78,45]),p*12.+nube*12.),ox*.88)
 c=tono(c,p*4.4+nube*7.+l*6.4-grano*21-caida(y-257,61)*12)
 return c,p*.029-ss*.47+.19*ox+.049*l,.48+.27*ss+.099*(x>1710),31.-ss*23.-(x>1710)*3
def material_ferreo(dest):
 imprimir(dest,'viajero',4096,2048,[(0,960,balasto),(960,1632,roble),(1632,1776,perfil),(1776,2048,placas)])
if __name__=='__main__':
 dest=T/sys.argv[1]/'texturas';dest.mkdir(exist_ok=True,parents=True)
 assert not any(dest.glob('viajero_*.png'))
 material_ferreo(dest)
