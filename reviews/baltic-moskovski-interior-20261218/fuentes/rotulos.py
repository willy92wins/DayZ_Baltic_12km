"""Serigrafía vectorial y tipografía de la estación. Impresión en una única hoja UV."""
from materia import *
INK=(33,42,46);MAR=(34,60,69);CAL=(208,196,161);BL=(203,194,163);BARN=(105,65,41);BR=(88,63,38);RED=(139,59,39)
def tipo(name,h):return ImageFont.truetype('C:/Windows/Fonts/'+name+'.ttf',int(h))
def texto(g,xy,a,h=32,c=INK,font='arialbd',tope=0):
 f=tipo(font,h)
 if tope:
  w=g.textlength(a,font=f)
  if w>tope:f=tipo(font,max(7,int(h*tope/w)))
 x,y=xy
 b=g.textbbox((0,0),a,font=f)
 g.text((round(x-(b[0]+b[2])/2),round(y-(b[1]+b[3])/2)),a,font=f,fill=c)
def esfera(g,ox,oy,con):
 centro=ox+368,oy+368
 x,y=centro
 def polar(a,r):return (x+r*math.sin(a),y-r*math.cos(a))
 for rad,an,col in [(357,22,BR),(342,6,INK),(304,3,BR),(231,3,BR),(222,2,BR)]:
  g.ellipse([x-rad,y-rad,x+rad,y+rad],outline=col,width=an)
 for i in range(60):
  a=i*math.pi/30
  flag=i%5==0
  g.line((polar(a,308 if flag else 317),polar(a,339)),INK,width=10 if flag else 4)
  if flag:texto(g,polar(a,265),str(i//5 or 12),67,INK,'timesbd')
 texto(g,(x,y-93),'Л Е Н И Н Г Р А Д',19,BR,'timesbd')
 texto(g,(x,y+121),'1976',23,BR,'georgia')
 if con:
  for a,h,l in [(.2*math.pi*2,311,15),(6.2/12*math.pi*2,187,23)]:
   g.line((polar(a,-45),polar(a,h)),INK,l)
  g.ellipse((x-26,y-26,x+26,y+26),fill=BR,outline=INK,width=8)
def lerot(g,rc,pap,tinta,msg,alto,face):
 x,y,X,Y=rc
 g.rectangle(rc,pap)
 for a,b in [(8,4),(17,2)]:g.rectangle((x+a,y+a,X-a,Y-a),outline=tinta,width=b)
 texto(g,((x+X)/2,(y+Y)/2),msg,alto,tinta,face,X-x-68)
 for i in (x+24,X-24):
  for j in (y+25,Y-25):g.ellipse((i-4,j-4,i+4,j+4),fill=BR)
def panel(g,rc):
 x,y,X,Y=rc
 g.rectangle(rc,MAR)
 texto(g,(x+288,y+48),'ОТПРАВЛЕНИЕ',53,BL,'arialbd')
 texto(g,(x+288,y+99),'ПОЕЗДОВ  •  МОСКОВСКИЙ ВОКЗАЛ',22,BL,'arialbd')
 g.rectangle((x+21,y+132,X-21,Y-20),BL)
 for j,(hora,destino,via) in enumerate([('Время','Назначение','Путь'),('05.36','ТОСНО','1'),('06.52','ЛЮБАНЬ','1'),('08.18','НОВГОРОД','1'),('09.45','МГА','1'),('11.57','ТОСНО','1'),('14.23','ЛЮБАНЬ','1'),('16.41','ТОСНО','1'),('18.12','НОВГОРОД','1'),('20.07','МГА','1'),('22.54','ТОСНО','1')]):
  k=y+158+j*50
  g.line((x+28,k+25,X-28,k+25),BR,width=2)
  for offset,tx in [(88,hora),(301,destino),(499,via)]:texto(g,(x+offset,k),tx,29,RED if not j else INK,'arialbd')
 for u in (x+159,x+431):g.line((u,y+134,u,Y-30),BR,width=2)
def afiche(g,x,y):
 g.rectangle((x,y,x+424,y+592),BL)
 g.rectangle((x+21,y+20,x+403,y+563),(70,111,118))
 g.ellipse((x+178,y+63,x+386,y+271),fill=(191,122,70))
 g.polygon([(x+21,y+243),(x+206,y+127),(x+403,y+256),(x+403,y+428),(x+21,y+428)],(127,149,137))
 for i,z in enumerate([185,152,208,186,238,192]):
  a=x+52+i*56
  g.polygon([(a-32,y+358),(a,y+z),(a+40,y+358)],MAR)
 g.polygon([(x+21,y+343),(x+403,y+269),(x+403,y+437),(x+21,y+451)],INK)
 g.polygon([(x+21,y+353),(x+403,y+283),(x+403,y+379),(x+21,y+375)],RED)
 for i in range(7):
  a=x+22+i*54
  g.rectangle([a,y+358-9*i,a+38,y+369-4*i],BL)
 g.rectangle((x+21,y+437,x+403,y+566),RED)
 texto(g,(x+211,y+478),'К  Б А Л Т И К Е',49,BL,'arialbd',354)
 texto(g,(x+211,y+539),'ПО ЖЕЛЕЗНОЙ ДОРОГЕ',25,BL,'arialbd')
def avisos(g):
 x,y,X,Y=GRAF['billete']
 g.rectangle((x,y,X,Y),(171,144,105))
 for j in range(2):
  u=x+15+j*201;v=y+23+j*41
  g.rectangle((u,v,u+182,v+256),BL)
  texto(g,(u+91,v+22),'РАСПИСАНИЕ' if j==0 else 'ПРИГОРОД',20,INK,'timesbd',171)
  for a in range(11):
   texto(g,(u+91,v+53+a*17),'%02d.%02d   .............   %02d.%02d'%(6+a,3*(a+1),7+a,5+a*2),14,INK,'arial')
 x,y,X,Y=GRAF['hoja']
 g.rectangle((x,y,X,Y),CAL)
 texto(g,(x+215,y+62),'ОБЪЯВЛЕНИЕ',41,RED,'timesbd')
 texto(g,(x+215,y+125),'Внимание, пассажиры!',27,INK,'arialbd')
 texto(g,(x+215,y+217),'Движение поездов',32,INK,'times')
 texto(g,(x+215,y+263),'временно прекращено.',32,INK,'times')
 texto(g,(x+215,y+378),'Начальник вокзала',26,BR,'arial')
 texto(g,(x+215,y+419),'ст. Санкт-Петербург',23,BR,'times')
def tabla(g,key):
 x,y,X,Y=GRAF[key];g.rectangle((x,y,X,Y),(40,32,28))
 if key=='equipaje':
  g.rectangle((x+8,y+9,X-8,Y-9),fill=(96,57,38),outline=BR,width=10)
  for u in (x+74,X-74):
   g.rectangle((u-15,y,u+15,Y),(52,38,31));g.rectangle((u-19,y+69,u+19,y+110),outline=(150,100,55),width=7)
  g.polygon([(x+184,y+68),(x+349,y+37),(x+364,y+118),(x+198,y+151)],(158,141,104))
  texto(g,(x+272,y+94),'ТОСНО',28,BR,'timesbd')
  return
 if key=='puerta':
  g.rectangle((x+7,y+6,X-7,Y-5),(58,76,67))
  for j in range(2):
   for i in range(2):
    a=x+36+i*193;b=y+44+j*385
    g.rectangle((a,b,a+165,b+352),fill=(34,45,43),outline=(27,35,35),width=7)
    g.rectangle((a+17,b+18,a+148,b+332),fill=(72,85,69),outline=(86,92,76),width=5)
  lerot(g,(x+81,y+180,X-81,y+262),BL,INK,'СЛУЖЕБНОЕ',34,'arialbd')
  g.ellipse((X-57,y+441,X-15,y+483),fill=(153,116,69),outline=BR,width=6)
  return
 pal=[(100,79,59),(78,59,46),(97,76,55),(125,105,79),(76,69,55)]
 for i in range(15 if key=='persiana'else 9):
  yy=y+9+i*(54 if key=='persiana'else 90)
  v=yy+(47 if key=='persiana'else 84)
  c=(54+(i*19)%12,73+(i*21)%16,67+(i*17)%14) if key=='persiana'else pal[(i*3)%len(pal)]
  g.rectangle((x+10,yy,X-11,v),c)
  g.line((x+10,v-2,X-11,v-2),tuple(min(252,t+25)for t in c),4)
  for u in (x+28,X-27):g.ellipse((u-4,yy+22,u+4,yy+30),fill=INK)
 if key=='persiana':
  g.rectangle((x+171,y+8,x+207,Y-9),(48,62,54))
  for u in (y+121,Y-121):g.rectangle((x+56,u,X-55,u+29),(39,44,40))
def imprimir(dest):
 canvas=Image.new('RGB',(2048,2048),CAL)
 g=ImageDraw.Draw(canvas)
 esfera(g,0,0,False);esfera(g,736,0,True)
 panel(g,GRAF['horario'])
 for k,p,t,msg,h,f in [
  ('estacion',BL,INK,'М О С К О В С К И Й   В О К З А Л',126,'timesbd'),
  ('taquilla',BR,BL,'К А С С Ы',104,'arialbd'),
  ('nombre',MAR,BL,'МОСКОВСКИЙ',98,'arialbd'),
  ('numero',BL,INK,'1',274,'arialbd'),
  ('m',BL,MAR,'М',94,'timesbd'),
  ('salida',MAR,BL,'ВЫХОД В ГОРОД',89,'arialbd'),
  ('and',BL,INK,'К ПОЕЗДАМ',98,'arialbd'),
  ('plaque',MAR,CAL,'№ 7',58,'arialbd')]:
  lerot(g,GRAF[k],p,t,msg,h,f)
 afiche(g,0,1220);avisos(g)
 for n in ('equipaje','puerta','persiana','tablones'):tabla(g,n)
 # Transferencia del esmalte a la chapa, oxidación de borde por capilaridad.
 s=(2048,2048);r=np.random.default_rng(1285)
 c=np.asarray(canvas,dtype=F).copy()
 alt=c.mean(2)/255.
 borde=np.zeros(s,dtype=F)
 for k,(x,y,X,Y) in GRAF.items():
  u,v=ejes((Y-y,X-x))
  d=np.minimum(np.minimum(u,X-x-u),np.minimum(v,Y-y-v))
  if k in ('dial','hora'):d=np.abs(np.hypot(u-368,v-368)-338.)
  borde[y:Y,x:X]=escalon(38,1,d)
 a=fractal(r,s,[(181,.59),(51,.45),(13,.25),(5,.21),(2,.18)])
 p=lluvia(r,s)
 g=r.normal(0,1,s).astype(F)
 gastado=escalon(1.59,1.87,a*.81+p*.43+borde*.82+g*.19)
 c=tono(c,5.4*g+7.82*a+6.6*p)
 c=mezcla(c,tono(color([106,75,47]),a*11+g*15),gastado)
 c*=np.clip(1.-borde*.106-escalon(.51,1.83,-p+.44*a)*.184,.56,1.)[...,None]
 for k in ('puerta','persiana','tablones','equipaje'):
  x,y,X,Y=GRAF[k]
  veta=ruido(r,(Y-y,X-x),2,64)
  if k!='puerta':veta=ruido(r,(Y-y,X-x),68,2)
  c[y:Y,x:X]+=veta[...,None]*8.69
  alt[y:Y,x:X]*=3.98
 escribir(dest,'carteles',c,alt*.71-gastado*.74+.049*g,sat(.60+g*.048+gastado*.21),20.-gastado*13.,1.02)
