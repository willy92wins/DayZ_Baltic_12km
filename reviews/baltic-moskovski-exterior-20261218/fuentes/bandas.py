"""Muestras repetibles y perfiles de material para molduras, mobiliario y cubiertas."""
from materia import *
PIG={
'piedra':(111,102,88),'marfil':(182,169,143),'pino':(55,74,68),'hierro':(50,58,51),
'roble':(100,66,42),'madera':(129,105,78),'bronce':(135,99,53),'carbon':(34,32,28),
'ladrillo':(123,76,51),'lino':(189,172,140),'teja':(114,55,34),
'zinc':(76,92,81),'boveda':(160,148,128),'losa':(129,123,106),'mosaico':(161,139,112),'opaco':(43,51,50)}
def paño(key,hx,r):
 s=(hx,2048)
 x,y=ejes(s);g=r.normal(0,1,s).astype(F)
 a=fractal(r,s,[(120,.64),(63,.32),(24,.23),(13,.18),(4,.119)])
 b=fractal(r,s,[(62,.44),(24,.38),(12,.27),(5,.25),(2,.18)])+.1*g
 v=ruido(r,s,4)
 p=lluvia(r,s)
 n=ruido(r,s,39,2)
 borde=escalon(.33,.041,np.minimum(y,hx-y)/hx)
 c=tono(color(PIG[key]),8.84*a+7.82*b+6.84*g)
 altura=g*.081+v*.046+b*.16+.17*a
 brillo=4.3+2.7*sat(v)
 rug=.791+b*.04+g*.037
 if key in ['piedra','losa','mosaico']:
  if key=='mosaico':
   u,w,i,j=juntas(x,y,128,128)
   diam=escalon(43,46,abs((x%128)-64)+abs(y-hx*.5))
   c=mezcla(c,tono(color([71,70,62]),g*8+a*8),1-diam)
   c=mezcla(c,tono(color([58,68,61]),g*8),escalon(44,49,np.abs(y-hx*.5)))
   u=np.minimum(u,np.abs(44.-np.abs(y-hx*.5)))
   w=np.minimum(w,abs(abs((x%128)-64)+abs(y-hx*.5)-44.5))
   brillo+=6
  elif key=='piedra':
   u,w,i,j=juntas(x,y,2048/8,104.,1)
  else:u,w,i,j=juntas(x,y,2048/7,128.,1)
  grieta=rotura(s,int(r.integers(1,159)),4,1.22)
  f=escalon(.47 if key=='mosaico' else 1.4,3.8 if key=='mosaico' else 6,np.minimum(u,w)+b*.8+v*.86+g*.2)
  dif=10.*np.cos(8.42*i+23.938*j+2.11*np.sin(i*42+j*18.6))
  c=tono(c,dif-27*(1-f)-32*grieta+7*v)
  altura+=1.46*f+dif*.054-.65*grieta+.041*g
  if key=='piedra':
   moho=escalon(.55,1.6,b+1.53*escalon(.49,1.13,y/hx)+a*.66+.1*p)
   c=mezcla(c,tono(color([69,71,45]),g*12+v*11),moho*.79)
   altura+=moho*(.43+.083*g)
  if key=='losa':
   c=mezcla(c,tono(color([74,71,58]),g*12+v*11),escalon(.58,1.93,b+.82*a+.18*v)*.62)
 elif key in ('marfil','boveda'):
  grieta=rotura(s,1114+hx,9,.87)
  mineral=ruido(r,s,39,41)*.72+.54*a+.21*v
  chip=b+.16*p+.37*a+.28*grieta
  rota=escalon(1.47,1.58,chip)
  c=mezcla(c,tono(color([110,99,82]),g*10+v*9),rota)
  c=tono(c,-3*p-12*escalon(.61,1.43,p+.37*a)-7*borde-62*grieta+5.7*mineral)
  altura-=rota*.83+grieta*.58
  if key=='marfil':
   perfil=escalon(.4,2.4,abs((x%768)-351)+v*.52)
   altura+=perfil*.29
   c=tono(c,(perfil-1.)*25)
 elif key in ('roble','madera','pino'):
  onda=2*pi*(y/7.6+ruido(r,s,189,49)*.813+.14*a+.031*v+.035*n)
  vetas=np.sin(onda)+.37*np.sin(onda*2.7)
  poro=ruido(r,s,36,1.73)*.57+n*.44
  wood=tono(color(PIG[key]if key!='pino'else [118,91,60]),8*g+8*vetas+11.5*poro+11*a)
  altura=poro*.095+vetas*.071+.12*a+.061*g
  if key=='pino':
   pic=b+.52*p+.35*poro+.35*borde
   w=escalon(1.33,1.55,pic);k=escalon(1.17,1.33,pic)
   c=mezcla(mezcla(c,tono(color([151,149,123]),g*8),k),wood,w)
   altura-=k*.58
   brillo=14+6*sat(a)-k*9.
  else:
   c=mezcla(wood,tono(color([143,124,94]),14*poro),escalon(.86,1.72,b+a*.45+.36*borde)*.78)
   brillo=6.+(11. if key=='roble' else 4.)*sat(.79+.31*a)
  rug-=.16
 elif key=='ladrillo':
  c,altura=ladrillos(x,y,2048/14,48,g*.57+v*.8)
  c=mezcla(c,tono(color([169,148,119]),g*12),escalon(.14,.46,b+p*.25+1.01*a))
 elif key=='lino':
  tramo=np.sin(x*2.55)*np.sin(y*2.55)
  altura=.103*tramo+g*.069
  c=tono(c,13.2*tramo-8.8*borde)
 elif key in ['zinc','hierro','bronce','carbon','teja','opaco']:
  chapa=key=='zinc'
  oxido=b+.40*a+.24*p+.12*v+.21*borde
  picado=escalon(1.31 if chapa else 1.18,1.53 if chapa else 1.41,oxido)
  c=mezcla(c,tono(color([103,62,38]if key!='bronce' else [40,89,80]),9*g+14*v+11*a),picado)
  altura=.04*g+.04*v+.14*a-picado*(.46+.11*g)
  rug=.59+.05*g+.08*b+.21*picado
  brillo=17.+18.*sat(.41+a*.67+b*.21)-12*picado
  if chapa:
   u=abs(x%204.8-102.4)
   f=escalon(5.3,1.7,u+v*.18)
   j=escalon(2,7,u)
   chapa_n=np.floor((x+102.4)/204.8)
   verdin=escalon(.38,1.32,a+.84*p-.61*b)
   c=mezcla(c,tono(color([77,112,96]),g*8+9*b),.53*verdin)
   c=tono(c,np.sin(chapa_n*74.83)*8.+18*f-22*(1.-j)*(1.-f)-14*borde+5.64*p)
   altura+=f*2.94+.34*np.sin(x*.082)+.041*v
  if key=='bronce':brillo+=32; rug-=.16
  if key=='opaco':
   c=tono(c,g*1.6+p*5.2)
   rug-=.16
 return entero(c),altura,sat(rug),np.maximum(1.,brillo)
def tiras(dest,key):
 reglas=LAME if key=='molduras' else OTRO
 c=np.zeros((2048,2048,3),dtype='uint8')
 h,r,s=(np.zeros((2048,2048),dtype=F)for _ in range(3))
 for i,(k,(a,b,_,_))in enumerate(reglas.items()):
  c[a:b],h[a:b],r[a:b],s[a:b]=paño(k,b-a,np.random.default_rng(216+33*i))
 escribir(dest,key,c,h,r,s,1.27)
