"""Gráfica en cirílico para los dos oficios de Kingisepp. Diseño propio a tamaño de atlas."""
from pasta_k import *
from PIL import ImageOps,ImageFilter
B='#d8c99e';P='#c9b689';V='#214b46';O='#352f26';D='#263934';A='#733828';W='#cf9e49';N='#172724';L='#a98753'
def tipo(f,n):return ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',int(n))
def texto(im,s,q,c=O,font='arialbd',f=0):
 x,y,u,v=q;w=round(u-x);h=round(v-y)
 src=Image.new('L',(3600,335))
 d=ImageDraw.Draw(src)
 d.text((25,9),s,255,font=tipo(font,162),stroke_width=f)
 i=src.crop(src.getbbox())
 im.paste(c,tuple(int(a)for a in (x,y,x+w,y+h)),i.resize((w,h),Image.Resampling.LANCZOS))
def ancho(i,s,c,b=.14,a=.22,f='arialbd'):
 w,h=i.size
 texto(i,s,[w*b,h*a,w*(1-b),h*(1-a)],c,f)
def cenefa(d,w,h,c,b=14,r=12):
 d.rounded_rectangle((b,b,w-b,h-b),r,outline=c,width=3)
 for y in (16,h-16):
  for x in (16,w-16):
   d.ellipse((x-5,y-4,x+5,y+6),fill=O);d.ellipse((x-3,y-3,x+3,y+3),fill=L)
def numeros(im,k,d,w,h):
 c=B if k=='dialK' else V
 ink=D if k=='dialK'else B
 d.ellipse((6,6,w-6,h-6),fill=O,outline=L,width=10)
 d.ellipse((23,23,w-23,h-23),fill=c,outline=ink,width=2)
 d.ellipse((34,34,w-34,h-34),outline=ink,width=1)
 cx,cy=256,256
 reloj=k=='relojK'
 steps=60 if reloj else 100
 for j in range(steps+int(not reloj)):
  t=math.pi*2*j/steps if reloj else math.radians(-135+270*j/steps)
  def pt(rad):return (cx+rad*math.sin(t),cy-rad*math.cos(t))
  d.line([pt(211),pt(184 if j%5==0 else 197)],ink,6 if j%5==0 else 2)
  if reloj and j%5==0 or not reloj and j%10==0:
   d.text(pt(152),str((int(j//5)or 12)if reloj else j//10),ink,font=tipo('bahnschrift',45 if reloj else 36),anchor='mm')
 if reloj:
  texto(im,'КИНГИСЕПП',[189,188,323,204],ink)
  texto(im,'ОКТ',[232,302,280,318],W)
  for a,h0,t in ((68,181,9),(311,119,15)):
   u,v=math.sin(math.radians(a)),math.cos(math.radians(a))
   d.line([(cx-u*25,cy+v*25),(cx+u*h0,cy-v*h0)],P,t)
 else:
  texto(im,'ВЕСЫ',[196,191,316,222],A)
  texto(im,'10 кг',[212,302,300,330],ink,'georgiab')
  texto(im,'ГОСТ 29329',[171,367,341,385],ink,'consolab')
  d.polygon([(cx-15,cy+25),(cx-133,cy+157),(cx+8,cy-5),(cx+37,cy-27)],A)
 d.ellipse((cx-14,cy-14,cx+14,cy+14),fill=W,outline=O,width=4)
def hoja(im,d,k,w,h):
 d.rectangle((15,18,w-15,h-19),outline=A,width=2)
 texto(im,'КИНГИСЕПП     № 0318'if k=='libro'else 'НАКЛАДНАЯ   № 8421',[26,37,w-26,65],O)
 d.line([(27,74),(w-26,74)],O,2)
 for i in range(12):
  y=98+25*i
  d.line([(25,y),(w-25,y)],L,1)
  if i%4!=3:
   d.text((36,y-14),['Ленинградская обл.','  4 / 24  --  16,5  402','отпр.   122   047', '', '36   491  02'][i%5],O,font=tipo('consolab',14))
 for x in (92,142,221):d.line([(x,98),(x,373)],L,1)
 for z in range(2):d.ellipse((182+z*4,327+z*4,267-z*4,412-z*4),outline=V,width=2)
 d.text((225,373),'ОДТ',V,font=tipo('arialbd',19),anchor='mm')
 d.line([(43,394),(70,362),(53,402),(82,383),(78,397),(112,388),(104,396),(147,385)],V,2)
def cara_k(k,w,h):
 letreros={
 'nombre':('Р Ы Н О К',V,B),'ciudad':('К И Н Г И С Е П П',V,B),'expedicion':('ТОВАРНАЯ   КОНТОРА',V,B),
 'vias':('КИНГИСЕПП    •    ГРУЗОВОЙ  ДВОР',D,B),
 'fruta':('ОВОЩИ  •  ФРУКТЫ',V,B),'pescado':('ЖИВАЯ  РЫБА',D,B),'carne':('МЯСО',A,B),
 'pan':('ХЛЕБ   И   МОЛОКО',A,B),'pesaje':('КОНТРОЛЬНЫЕ  ВЕСЫ',V,B),'sector':('ПРИЁМ  ГРУЗА',A,B),
 'deposito':('СКЛАД   №  2',V,B),'salida':('ВЫХОД    →',V,B),
 'tienda':('П Р О Д У К Т Ы','#704237','#dccea6'),
 'uno':('1',D,B),'dos':('2',A,B),'tarifa':('РЫНОК   →',B,V)}
 im=Image.new('RGB',(w,h),P);d=ImageDraw.Draw(im)
 if k in letreros:
  s,b,c=letreros[k];d.rectangle((0,0,w,h),fill=b)
  ancho(im,s,c,.29 if k in ('uno','dos')else (.21 if k=='carne' else .073),.226,'arialbd')
  cenefa(d,w,h,c)
 elif k in ('libro','hoja'):hoja(im,d,k,w,h)
 elif k in ('dialK','relojK'):numeros(im,k,d,w,h)
 elif k=='peligro':
  for x in range(-2,w//72+2,2):
   x*=72;d.polygon([(x-65,h),(x,0),(x+72,0),(x+7,h)],O)
 elif k=='ventana':
  d.rectangle((0,0,w,h),fill='#2f403d')
  for x in range(0,w,100):
   for y in range(0,h,160):
    d.rectangle((x+1,y+2,x+98,y+158),outline='#a59472',width=7)
    d.rectangle((x+9,y+10,x+90,y+148),outline=N,width=4)
    d.polygon([(x+14,y+116),(x+14,y+14),(x+86,y+14)],fill='#425550')
 elif k=='persiana':
  d.rectangle((0,0,w,h),fill='#777463')
  for y in range(0,h,18):
   d.line([(0,y),(w,y)],O,3);d.line([(0,y+3),(w,y+3)],'#9a907a',3)
 elif k in ('etiqueta','mercancia','placa'):
  if k=='placa':
   d.rectangle((0,0,w,h),fill=V);cenefa(d,w,h,B)
   texto(im,'ЧАСЫ  РАБОТЫ',[48,34,w-48,67],B)
   texto(im,'8  –  18',[76,91,w-76,152],B)
   texto(im,'ВЫХОДНОЙ  ПН',[54,182,w-54,203],P)
  else:
   d.rectangle((13,13,w-13,h-13),outline=O,width=5)
   texto(im,'ЯБЛОКИ' if k=='etiqueta' else 'ОСТОРОЖНО',[43,42,w-43,103],A)
   texto(im,'ЛЕНИНГРАДСКАЯ  ОБЛ.' if k=='etiqueta' else 'СТЕКЛО  ·  032  /  ВЕРХ',[38,124,w-38,147],O)
   texto(im,'СОРТ  I    /    20  кг' if k=='etiqueta' else 'МЕСТ  6     МАССА   48 кг',[38,166,w-38,197],O,'consolab')
 elif k=='precios':
  d.rectangle((0,0,w,h),fill=D);cenefa(d,w,h,L)
  texto(im,'ЦЕНЫ',[86,44,w-86,91],B)
  d.line([(38,108),(w-38,108)],B,3)
  for j,s in enumerate(['Яблоки     32','Картофель  14','Капуста    16','Морковь    18','Лук        25','Свёкла     20']):
   y=136+j*51
   d.text((42,y),s,B,font=tipo('consola',34))
  texto(im,'руб.   /   кг',[122,456,261,477],P,'georgiai')
 elif k=='sello':
  d.rectangle((0,0,w,h),fill=A);cenefa(d,w,h,B)
  texto(im,'НЕ',[85,43,267,95],B);texto(im,'КУРИТЬ',[39,111,w-39,166],B)
  d.ellipse((106,181,246,321),outline=B,width=12)
  d.rectangle((130,244,221,262),fill=B)
  d.line([(125,201),(227,299)],B,10)
 else:raise KeyError(k)
 return im
def rotulos(dest):
 base=Image.new('RGB',DIM['cartel'],O)
 for k,(x,y,X,Y) in GRAFICA.items():base.paste(cara_k(k,X-x,Y-y),(x,y))
 v=np.array(base,dtype='f')
 s=v.shape[:2];r=np.random.default_rng(74441)
 a=fractal(r,s,[(115,.52),(29,.49),(6,.44),(2,.31)])
 b=lluvia(r,s)
 gran=r.standard_normal(s,dtype='f')
 ag=sm(1.09,1.66,a+.39*b+.34*gran)
 cra=rotura(s,1114,48,.46)
 col=tin(v,6.8*gran+6.7*a+4*b-26*cra)
 col=mix(col,tin(color([133,99,64]),32*a+20*gran),ag*.85)
 col=mix(col,tin(color([144,135,105]),12*a+18*gran),.062*sm(-1,-1.8,b-a))
 z=.135*gran+.11*b+.14*a-.38*ag-.36*cra+v[:,:,0]/448.
 emitir('cartel',entero(col),z,sat(.60+.16*ag+.085*a),sat(.124-.08*ag+.027*b)*255,dest)
if __name__=='__main__':rotulos(Z/sys.argv[1]/'texturas')
