"""Ornamentos de escayola, carpintería, enseres y papelería de M01.
La hoja UV se calcula desde campos y trazos originales. No utiliza las fotografías de referencia.
"""
from materia import *
from fabrica import ART
from rotulos import texto
def faja(v,c,w,f=.77):return escalon(w+f,w-f,abs(v-c))
def entorno(s,sem):
 r=np.random.default_rng(1282+sem)
 poro=r.normal(0,1,s).astype(F)
 nube=fractal(r,s,[(170,.62),(69,.41),(31,.24),(15,.17),(7,.112),(3,.078)])
 costra=fractal(r,s,[(73,.44),(28,.41),(11,.28),(5,.21),(2,.13)])+poro*.142
 return r,poro,nube,costra
def moldura(x):
 # Perfil que recoge un cordón, una media caña y un fino filete exterior.
 p=escalon(2,7,x)-escalon(9,13,x)*.58+escalon(14,18,x)*.61-escalon(21,27,x)
 l=faja(x,5,1.3)*.51+faja(x,12,1.0)*.32+faja(x,24,1.7)*.34
 return p,l
def escayola(s,principal):
 r,g,m,d=entorno(s,21 if principal else 38)
 h,w=s;x,y=ejes(s);gran=ruido(r,s,3)
 if principal:
  a=x-w/2;b=(y-h/2)*.92
  margen=np.minimum(w*.5-abs(a),(h*.5-abs(y-h/2))*.93)
  # Esquinas recortadas en cuarto de círculo en los tres tramos.
  esquina=np.hypot(abs(a)-(w/2-61),abs(b)-(h*.46-61))
  margen=np.minimum(margen,esquina-7.)
  radio=np.hypot(a,b)
  t=np.arctan2(b,a)
  palma=66+24.*np.cos(t*12)+5*np.cos(t*24)
  roseton=faja(radio,113,2)+faja(radio,102,4.2)+faja(radio,palma,2.1)+faja(radio,37,2.)+faja(radio,27,6.1)
  greca=faja(margen,41,3.8)+faja(margen,53,1.8)+faja(margen,66,1.3)
  motivos=faja(np.hypot(abs(a)-904,abs(b)-191),19.6,2.1)
  sello=sat(greca+roseton+motivos)
  oro=sat(faja(margen,49,1.0)+faja(radio,96,2.7)+faja(radio,palma*.74,1.6)+faja(radio,58,3.5))
  gotera=np.exp(-((a+701)/195.)**2-((b-278)/118.)**2)+np.exp(-((a-948)/81.)**2-((b+77)/186.)**2)
  perimetro=np.maximum(np.exp(-np.minimum(x,w-x)/129.),np.exp(-np.minimum(y,h-y)/87.))
  fondo=color([193,175,144]);n=7
 else:
  a,b,i,j=juntas(x-5,y-5,(w-10)/4,h-10)
  margen=np.minimum(a*.6,b)
  sello=faja(margen,27,1.5)+faja(margen,33,1.3)
  oro=faja(margen,39,1)
  gotera=escalon(.38,1.48,m)*escalon(117.,2.,a)
  perimetro=np.exp(-margen/37)
  fondo=color([184,168,139]);n=3
 trazo=rotura(s,552+int(principal),n,.84)
 # Filtraciones desde la junta. Una rotura no siempre descubre ladrillo.
 hum=sat((.6*perimetro+.81*gotera)*escalon(.05,1.35,m+.38*d+.81*gotera+.37*perimetro))
 cascara=escalon(1.33,1.62,1.01*hum+.33*m+.61*d+.22*gotera+.42*trazo)
 llaga=escalon(1.81,1.94,1.31*hum+.45*m+.56*d+.198*perimetro+.389*trazo)*cascara
 perf,franja=moldura(margen-5.)
 pintura=escalon(-1.88,-.11,m*.41+.77*d+g*.098)
 c=mezcla(fondo,color([72,92,76]),sello*.592*pintura)
 c=mezcla(c,color([153,104,64]),oro*.75*pintura)
 c=mezcla(c,color([98,79,56]),hum*.54)
 c=mezcla(c,tono(color([154,135,111]),24*d+g*7.),cascara)
 c=mezcla(c,tono(color([94,73,55]),18*d+g*17.),llaga)
 c=tono(c,5.1*m+4*d+5.25*g+2.6*gran-59*trazo-42*perimetro+14*perf-26*franja)
 hh=.23*m+.16*d+g*.061+.19*gran-1.6*cascara-.86*llaga-1.64*trazo+2.86*perf+.41*sello-.51*franja
 return c,hh,sat(.78+d*.05+.117*cascara),5+g*1.1
def nogal(s,talla):
 r,g,m,d=entorno(s,515 if talla else 7)
 h,w=s;x,y=ejes(s)
 xx,yy,i,j=juntas(x-4,y-4,(w-8)/(1 if talla else 4),h-8)
 a=ruido(r,s,9,147)*.14+ruido(r,s,32,115)*.66
 veta=ruido(r,s,2,88)*.58+ruido(r,s,6,47)*.34
 veta+=np.sin(.68*x+4.8*a+4*ruido(r,s,94,133))*.372
 radio=np.hypot((x-172)*1.43,y-286)
 veta+=np.sin(radio*1.32+a*2.7)*np.exp(-radio/33)*1.63
 # Las vetas cambian de dirección en los travesaños superior e inferior.
 veta=np.where(yy+sat(xx-7)<22.,ruido(r,s,94,2)*.83+ruido(r,s,131,12)*.33,veta)
 v=np.minimum(xx,yy*.75)
 perf,franja=moldura(v-8)
 rel=escalon(9.,6.,v)*.69
 marco=escalon(37,34,v)
 fibra=a
 friso=np.zeros_like(g)
 if talla:
  # Abanico y doble borde tallado. El rótulo de la taquilla ocupa la calle central.
  a=x-w/2;b=(h*.69-y)*1.60
  t=np.arctan2(b,a)
  u=np.hypot(a,b)
  rad=escalon(148,162,u)*escalon(337,322,u)*escalon(162,172,b)
  pluma=faja(np.sin(t*17),0,.22,.07)*rad
  trazo=faja(u,349,3.8)*escalon(159,172,b)+faja(u,337,1.5)*escalon(158,172,b)
  borde=faja(yy,47,2.)+faja(yy,55,1.1)
  friso=sat(trazo+pluma+borde)
  cura=faja(b,-114,2.4)+faja(b,-123,1.6)+faja(b,-143,2.3)*faja(np.cos(a*.047),0,.81,.192)
  friso=sat(friso+cura)
  vistoso=faja(u,226,5)*rad
 else:
  # Bisel alto y lágrima en las esquinas de los cuatro paños.
  friso=faja(v,40,1.5)
  vistoso=faja(np.hypot(xx-48,yy-67),8,1.8)*.72
 ara=escalon(1.51,2.17,d+.361*m+.204*g+.42*franja+.39*escalon(170.,0.,h-y))
 ajada=sat(.36*escalon(190.,48.,h-y)+.26*escalon(1.17,2.34,m)+ara)
 brillo=5.9*np.cos(1.47*j)+6.24*m+3.1*d+10.3*veta+3.4*g
 c=tono(color([110,77,51] if not talla else [112,74,45]),brillo+5.54*fibra)
 c=mezcla(c,tono(color([154,121,85]),brillo),sat(.74*ajada+.19*escalon(5.,2.,xx)))
 c=mezcla(c,tono(color([176,133,77]),brillo*.74),sat(.81*friso+vistoso)*(1.-.73*ajada))
 c=tono(c,-22*marco+16*perf-31*franja+10*rel-34*np.exp(-v/4.)-19*np.exp(-yy/28))
 hh=.15*veta+.08*g+.19*d+.33*fibra+2.44*perf-.42*franja+.55*friso+.28*vistoso+rel-.51*marco-.48*ara
 return c,hh,sat(.47+ajada*.271-.112*friso+.035*m),9+18*(1.-ajada)+2*veta+11*friso
def hierro(s,n):
 r,g,m,d=entorno(s,731+(n=='hueso'))
 h,w=s;x,y=ejes(s);borde=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y))
 oxido=escalon(1.46,2.14,.86*m+.44*d+.15*g)
 if n=='hueso':
  # Cornisa de cal de la imposta. Se lee también en los cantos oblicuos.
  pefilado=np.cos(y*.252)*.51+np.sin(.326*y)*.16+np.sin(.117*y)*.33
  media=escalon(59,73,y)
  c=tono(color([188,171,139]),pefilado*25.-media*19.+5.*m+5*g+6*d)
  c=mezcla(c,color([96,69,55]),.46*oxido)
  return c,pefilado*2.7+.12*m+.07*g+.08*d-.87*oxido,.72,6.
 a=x-w*.5;b=(y-h*.5)*1.107
 rad=np.hypot(a,b);alfa=np.arctan2(b,a)
 anilla=sat(faja(rad,209,8)+faja(rad,189,4)+faja(rad,92,3)+faja(rad,42,5)+faja(rad,11,11))
 raya=sat(escalon(6.,4.,abs(np.sin(alfa*10))*rad*.1)*escalon(201.,192.,rad))
 eje=np.maximum(abs(a),abs(b))
 nervio=np.maximum(faja(eje,230,4),sat(anilla+raya))
 chapa=escalon(189,211,rad)
 pasador=faja(np.hypot(abs(a)-209,abs(b)-209),4.,5.3)
 lleno=sat(nervio+chapa)
 c=mezcla(color([27,29,25]),color([77,90,81]),lleno)
 c=mezcla(c,color([161,139,92]),sat(pasador+faja(rad,211,1.8)))
 c=mezcla(c,color([119,69,42]),oxido*lleno)
 c=tono(c,5.3*g+3*d+7*m-19*np.exp(-borde/8.))
 return c,2.1*nervio+.8*chapa+.1*g+.14*d+.8*pasador-.85*oxido,.59+.14*oxido,10+14*lleno
def maletin(s,n):
 # Tiras de cuero teñido cosidas a un armazón rígido y chapa repujada.
 # La mitad alta de 'cuero' es el canto largo. La mitad baja sirve para las testas.
 r,poro,m,d=entorno(s,132 if n=='tapa' else 514)
 h,w=s;x,y=ejes(s);alto=h if n=='tapa' else h/2
 y0=np.mod(y,alto)
 dy=np.minimum(y0,alto-y0);dx=np.minimum(x,w-x)
 dist=np.minimum(dy,dx)
 pliegue=ruido(r,s,2.4,6.)+ruido(r,s,5,3.8)*.46
 raya=escalon(1.43,2.11,d+.18*poro+.56*escalon(28.,0.,dist))
 ajado=sat(raya*.91+.39*escalon(17.,1.,dist)+.35*escalon(1.,1.93,m))
 vivo=faja(dist,10,2.8)
 hilo=faja(dist,14.4,.62)*escalon(.0,.17,np.cos(np.where(dx<dy,y0,x)*1.24))
 piel=mezcla(color([89,45,33]),color([154,107,65]),ajado)
 c=tono(piel,7.36*m+4.*d+3.46*pliegue+5.66*poro-26*vivo+48*hilo)
 hh=.095*poro+.063*d+.125*pliegue-.49*raya+.76*vivo+.29*hilo
 correa=escalon(16.,14.,abs(abs(x-w/2)-w*.311))
 ribete=faja(abs(abs(x-w/2)-w*.311),11,1)*escalon(-.25,.25,np.cos(y*.892))
 if n=='cuero':
  correa=correa*(y<h/2)
  ribete=ribete*(y<h/2)
  c=tono(c,-42*faja(y0,41.,2.8)+12*faja(y0,36.,2.1))
  hh=hh-.75*faja(y0,41.,1.7)
 else:
  anillo=faja(np.hypot((x-193)*.71,(y-94)),59,1.31)
  c=tono(c,-14*anillo)
 c=mezcla(c,tono(color([55,35,28]),d*4+8*poro+11*ajado+47*ribete),correa)
 hh+=.92*correa+.56*ribete
 # Protectores de latón y remaches en las esquinas.
 casq=escalon(30,26,dx)*escalon(24,22,dy)
 boton=faja(np.hypot(dx-21,dy-16),0,3.)
 c=mezcla(c,tono(color([119,82,47]),d*15+11*poro+39*boton),casq)
 hh+=.86*casq+.55*boton
 if n=='tapa':
  b=Image.new('RGBA',(w,h),(0,0,0,0));g=ImageDraw.Draw(b)
  g.polygon([(143,74),(268,56),(277,120),(151,137)],(190,165,116),(89,57,38),3)
  texto(g,(210,88),'ТОСНО',23,(68,46,33),'timesbd')
  texto(g,(214,112),'№ 4619',13,(107,48,31),'courbd')
  g.ellipse((118,99,164,145),outline=(106,43,35,183),width=2)
  g.ellipse((123,104,159,140),outline=(106,43,35,158),width=1)
  a=np.asarray(b,dtype=F);masc=a[:,:,3]/255
  c=mezcla(c,tono(a[:,:,:3],d*9.+8*poro-13*ajado),masc)
  hh+=.313*masc
 return c,hh,np.clip(.486+.162*ajado+.034*poro+.09*correa,.35,.91),18+casq*24.-ajado*10.
def minutas(s,n):
 sem=list(ART).index(n)+83
 r,poro,m,d=entorno(s,sem)
 h,w=s;x,y=ejes(s)
 az=(53,67,72);marron=(94,61,44);borg=(128,58,43);cal=(202,183,141);osc=(48,43,35)
 b=Image.new('RGB',(w,h),(206,191,155))
 g=ImageDraw.Draw(b)
 al=Image.new('L',(w,h),0);rel=ImageDraw.Draw(al)
 metal=False;barniz=False
 def marco(l,k=2,c=az):g.rectangle((l,l,w-1-l,h-1-l),outline=c,width=k)
 def rot(v,t,tam=24,c=az,f='timesbd'):texto(g,(w/2,v),t,tam,c,f,w-37)
 if n=='fichero':
  g.rectangle((0,0,w,h),(51,33,23))
  for j in range(4):
   for i in range(5):
    u=6+159*i;v=5+94*j
    tono0=int(r.integers(-12,10))
    c=(98+tono0,61+tono0,38+tono0)
    if (i,j)==(1,2):
     g.rectangle((u,v,u+156,v+90),(35,30,26))
     for z in range(9):g.rectangle((u+11+z*13,v+int(r.integers(16,54)),u+22+z*13,v+88),(110+6*z,98+6*z,82+5*z),osc,2)
     continue
    g.rectangle((u,v,u+156,v+90),c,(144,106,65),3)
    rel.rectangle((u+3,v+2,u+153,v+87),fill=94)
    g.rectangle((u+2,v+2,u+154,v+88),outline=(65,44,31),width=2)
    g.rectangle((u+35,v+11,u+122,v+47),fill=osc,outline=(153,115,73),width=4)
    if (i+2*j)%7!=2:
     g.rectangle((u+43,v+17,u+114,v+40),cal)
     texto(g,(u+77,v+28),str(5*j+i+1).zfill(2),21,osc)
    rel.rectangle((u+36,v+12,u+121,v+46),outline=212,width=5)
    g.pieslice((u+47,v+56,u+112,v+92),180,360,(163,125,75),osc,4)
    g.line((u+49,v+75,u+110,v+75),osc,6)
    rel.pieslice((u+47,v+56,u+112,v+92),180,360,245)
  barniz=True
 elif n=='telegrama':
  marco(13,2,marron);rot(53,'ТЕЛЕГРАММА',36,borg)
  rot(95,'Служебная   № 02438',19,az,'arial')
  g.line((19,118,w-20,118),marron,2)
  for j,t in enumerate(('СТ. МОСКОВСКАЯ','НАЧАЛЬНИКУ ВОКЗАЛА','','ПОСАДКУ ПАССАЖИРОВ','ПРЕКРАТИТЬ ДО ОСОБОГО','РАСПОРЯЖЕНИЯ ТЧК','','ДЕЖУРНЫЙ ПО СТАНЦИИ')):
   rot(155+j*35,t,19,osc,'courbd')
  g.ellipse((193,h-129,294,h-28),outline=az,width=4)
  g.ellipse((202,h-120,285,h-37),outline=az,width=2)
  texto(g,(241,h-76),'ДСП',26,borg)
 elif n=='tarifa':
  marco(13,3)
  rot(57,'БИЛЕТЫ',40,borg,'arialbd');rot(108,'Пригородные поезда',25)
  for k,t in enumerate(('Колпино','Тосно','Любань','Чудово','Новгород')):
   v=178+44*k
   texto(g,(115,v),t,25,az,'times');texto(g,(255,v),'зона '+str([3,5,8,11,19][k]),22,az,'times')
   g.line((27,v+20,w-27,v+20),az,1)
  rot(433,'Сохраняйте билет',24,borg);rot(465,'до конца поездки',24,borg)
 elif n=='libro':
  g.rectangle((0,0,w,h),(91,48,36));marco(13,3,(49,37,29))
  g.line((26,4,26,h-3),(60,42,35),4)
  g.rectangle((39,53,w-21,157),cal,osc,3)
  rot(84,'   ЖУРНАЛ',25,osc)
  rot(119,'   кассовых операций',15,osc)
  rot(266,'   №   048',18,cal)
  rel.rectangle((39,53,w-21,157),fill=141)
  barniz=True
 elif n=='sello':
  rot(28,'КВИТАНЦИЯ',23,az)
  for i,t in enumerate(('№ 061582','Станция отправления','______________________','Назначение','______________________','Уплачено','__________ руб.')):
   rot(68+i*29,t,20,osc,'times')
  for l in [0,6]:g.ellipse((149+l,168+l,264-l,283-l),outline=borg,width=3)
  texto(g,(205,226),'КАССА',26,borg,'timesbd',97)
 elif n=='billetes':
  g.rectangle((0,0,w,h),(201,170,123));marco(10,3,marron)
  for k in range(11):g.line((396,11+k*14,396,16+k*14),marron,3)
  texto(g,(197,38),'ПРИГОРОДНЫЙ    БИЛЕТ',26,borg)
  texto(g,(196,79),'С.-ПЕТЕРБУРГ   —   ТОСНО',24,osc)
  texto(g,(196,118),'ТУДА           18 XII           № 46073',21,osc,'timesbd')
  texto(g,(460,52),'ЗОНА',25,marron)
  texto(g,(460,102),'05',48,marron)
 elif n=='placa':
  g.rectangle((0,0,w,h),(112,45,33));marco(12,4,cal)
  rot(74,'ЗАКРЫТО',69,cal,'arialbd')
  for a in (40,w-40):
   g.ellipse((a-8,20,a+8,36),fill=osc,outline=cal,width=2)
   rel.ellipse((a-8,20,a+8,36),fill=160)
  metal=True
 else:raise KeyError(n)
 borde=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
 desgaste=sat(escalon(1.49,2.16,d+.29*m+.14*poro+.68*np.exp(-borde/18)))
 fibra=ruido(r,s,54,2.1)*8 if barniz else 0
 c=np.asarray(b,dtype=F)
 c=mezcla(c,color([144,113,83]if barniz or metal else[138,116,79]),.78*desgaste)
 c=tono(c,4.7*poro+4.8*m+3.44*d-23*np.exp(-borde/19.)+fibra)
 hh=np.asarray(al,dtype=F)*.014+.03*poro+.078*d-.36*desgaste+.008*fibra
 return c,hh,(.43 if metal else .55 if barniz else .855)+.07*desgaste,20 if metal else 14 if barniz else 5
def archivo(dest):
 h=np.zeros((2048,2048),dtype=F)
 c=np.zeros(h.shape+(3,),dtype=F)
 sp=h.copy();rug=h.copy();ocupado=np.zeros_like(h,dtype=bool)
 for n,(x,y,X,Y) in ART.items():
  s=(Y-y,X-x);r=np.s_[y:Y,x:X]
  assert not ocupado[r].any()
  if n in ('yeso','caseton'):p=escayola(s,n=='yeso')
  elif n in ('talla','cuarteron'):p=nogal(s,n=='talla')
  elif n in ('rejilla','hueso'):p=hierro(s,n)
  elif n in ('cuero','tapa'):p=maletin(s,n)
  else:p=minutas(s,n)
  for d,t in zip((c,h,rug,sp),p):
   assert np.isfinite(t).all(),n
   if d is c:assert np.mean((t<0)|(t>255))<.035,(n,float(t.min()),float(t.max()))
   d[r]=t
  ocupado[r]=True
 assert ocupado.all(),int((~ocupado).sum())
 escribir(dest,'oficio',c,h,np.clip(rug,.28,.96),sp,.974)
if __name__=='__main__':archivo(T/sys.argv[1]/'texturas')
