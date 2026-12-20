"""Un atlas compartido de herrajes pintados, cartelería local y marcas de uso."""
import plaza
from rotulista_k import texto,cenefa
from pasta_k import *
from material_k import compilar,IMG,CONV
from plaza import T,save,read,sha,code
CAJAS={'vertedero':(0,0,1024,384),'carril':(1024,0,2048,384),'ocrevia':(0,384,1024,512),'canto':(1024,384,2048,512),
 'otoño':(0,512,768,1152),'grava':(768,512,1536,1152),'huella1':(1536,512,1792,832),'huella2':(1792,512,2048,832),
 'grasa':(1536,832,2048,1152),'autobus':(0,1152,448,1728),'comarca':(448,1152,1024,1728),'pizarra':(1024,1152,1472,1728),'aviso':(1472,1152,2048,1728),
 'anden':(0,1728,768,2048),'mercado':(768,1728,1408,1936),'salida':(1408,1728,2048,1936),
 'placaferrea':(768,1936,1152,2048),'limite':(1152,1936,1536,2048),'estacion':(1536,1936,2048,2048)}
DIM['barrio']=(2048,2048)
def uv_de(t):
 x,y,u,v=CAJAS[t]
 return np.array([[x+6,v-6],[u-6,v-6],[u-6,y+6],[x+6,y+6]],float)/2048
def cartel(n,w,h):
 c='#d4c797';b='#1a3e48';p='#232a22';m='#752f20'
 col={'pizarra':p,'comarca':c,'aviso':c,'autobus':'#254a62','anden':b,'salida':'#584939','mercado':'#224239','limite':m}.get(n,'#343c37')
 im=Image.new('RGB',(w,h),col);d=ImageDraw.Draw(im)
 def t(s,x,y,X,Y,r=c,f='arialbd'):texto(im,s,[x,y,X,Y],r,f)
 if n=='autobus':
  d.rounded_rectangle((36,37,w-36,h-142),17,fill='#d4d0b9')
  d.rounded_rectangle((77,133,367,322),25,fill=p)
  d.rectangle((95,146,347,221),fill=c)
  for x in range(129,341,36):d.rectangle((x,145,x+5,226),fill=p)
  for x in [128,316]:
   d.ellipse((x-29,291,x+29,351),fill=c);d.ellipse((x-24,296,x+24,346),fill=p)
   d.ellipse((x-9,311,x+9,330),fill=c)
  d.line((67,347,379,347),p,width=6)
  t('РЫНОК',61,461,387,539)
 elif n=='aviso':
  d.rectangle((23,16,w-23,h-24),outline=m,width=4)
  t('ПРИЁМ  ГРУЗОВ',50,47,w-50,110,m)
  d.line((39,134,w-39,134),m,width=6)
  for i,s in enumerate(['ПН – ПТ   7⁰⁰ – 18⁰⁰','СБ          7⁰⁰ – 14⁰⁰','ОБЕД     12⁰⁰ – 13⁰⁰']):
   t(s,59,160+75*i,w-59,207+75*i,p,'consolab')
  d.rectangle((22,400,w-22,h-23),fill=m)
  t('ПОСТОРОННИМ ВХОД',44,424,w-44,464)
  t('ЗАПРЕЩЁН',126,480,w-126,531)
 elif n=='comarca':
  t('РАСПИСАНИЕ',33,38,w-32,108,p)
  t('КИНГИСЕПП     /     РЫНОК',39,129,w-41,164,m)
  for i,(tag,s) in enumerate([('2','ВОКЗАЛ'),('4','БОЛЬНИЦА'),('8','УЛ.  ЖУКОВА'),('11','АВТОБАЗА')]):
   y=194+78*i
   d.line((34,y,w-38,y),fill=p,width=3)
   d.rectangle((34,y,94,y+77),fill=m)
   t(tag,49,y+19,80,y+56)
   t(s,116,y+14,327,y+45,p)
   t(['06.10     23.00','07.00     21.20','06.55     22.00','05.30     19.10'][i],349,y+17,w-44,y+45,p,'consolab')
   d.line((121,y+58,w-45,y+58),fill='#766442',width=1)
  t('ГОРОДСКИЕ МАРШРУТЫ',139,526,w-140,548,p)
 elif n=='pizarra':
  t('СЕГОДНЯ',52,48,w-50,106,'#dbc89b','segoeprb')
  d.line((47,126,w-44,116),fill=c,width=3)
  for i,(s,N)in enumerate([('Мёд','80'),('Яблоки','12'),('Груши','16'),('Лук','10')]):
   y=155+86*i;t(s,37,y,213+len(s)*9,y+49,'#c6c7ae','segoeprb');t(N,323,y,401,y+48,c,'segoeprb')
   d.line((42,y+63,w-40,y+58),fill='#716952',width=1)
  t('руб. / кг',224,503,388,542,'#a5aa95','segoeprb')
 elif n=='anden':
  cenefa(d,w,h,c)
  t('КИНГИСЕПП',58,42,710,142)
  d.line((47,169,721,169),fill=c,width=4)
  t('ГРУЗОВАЯ   ПЛАТФОРМА',57,202,710,266)
 elif n in ('mercado','salida'):
  cenefa(d,w,h,c)
  t(('РЫНОК' if n=='mercado'else 'СКЛАД'),155,54,580,149)
  d.polygon([(43,104),(109,54),(109,86),(145,86),(145,122),(109,122),(109,154)],fill=c)
 else:
  cenefa(d,w,h,c,9,10)
  t({'placaferrea':'КГП   14 – 62','limite':'  2 т  ','estacion':'ПУТЬ   2'}[n],41,27,w-41,h-27)
 return np.asarray(im,dtype='f')
def hojas(r,w,h):
 im=Image.new('RGBA',(w,h),(87,65,41,0));d=ImageDraw.Draw(im)
 for i in range(440):
  x=r.uniform(.09,.91)*w;y=(r.normal(0,.084)+.514+.119*math.cos(9*x/w))*h
  t=r.uniform(0,math.tau);m=r.uniform(3.2,17.4)
  si,co=math.sin(t),math.cos(t)
  if y<38 or y>h-38:continue
  def pt(u,v):return x+m*(co*u-si*v),y+m*(si*u+co*v)
  color=np.array([(132,93,42),(105,82,43),(83,71,41),(137,111,59),(95,93,40),(160,128,63)][i%6])
  if i%7==1:d.line((pt(-1.1,0),pt(.89,.22),pt(2.2,-.12)),fill=(81,55,31,255),width=2)
  else:
   for s in (1,-1):
    c=tuple(int(a)for a in color*(.92+s*.13))
    d.polygon([pt(-.63,0),pt(-.29,s*.42),pt(.17,s*.38),pt(.59,s*.24),pt(1,0)],fill=(*c,255))
   d.line([pt(-1.,0),pt(.76,0)],fill=(91,66,29,255),width=1)
 return np.asarray(im,dtype='f')
def parche(n,w,h,i):
 r=np.random.default_rng(74621+18*i)
 s=h,w;x,y=ejes(s);x/=w;y/=h
 z=r.standard_normal(s,dtype='f')
 a=fractal(r,s,[(36,.63),(17,.56),(6,.41),(2,.28)])
 g=fractal(r,s,[(47,.55),(9,.59),(4,.32)])
 st=ruido(r,s,5,39)
 q=ruido(r,s,72,3.8)
 if n=='otoño':
  im=hojas(r,w,h)
  return entero(np.dstack([tin(im[:,:,:3],8*z+9*a),im[:,:,3]]))
 if n in ('vertedero','grava','grasa','carril','canto','ocrevia','huella1','huella2'):
  borde=sm(.024,.131,np.minimum(y,1-y))*sm(.011,.09,np.minimum(x,1-x))
  oval=np.hypot((x-.51)*2,(y-.53)*2)
  c=tin(color([83,72,57]),11*g+11*a+11*z+4*q)
  if n=='vertedero':
   alfa=sm(.79,.12,y+.148*a+.063*st+.052*z)*sm(.03,.29,np.minimum(x,1-x))*.89
   c=mix(c,tin(color([68,73,43]),9*z+9*a),sm(.17,.95,g*.52+st*.49+a*.26))
  elif n=='grava':
   alfa=sm(1.,.51,oval+.18*a+.171*q+.068*z)*(.72+.16*g)
   c=mix(c,tin(color([154,135,97]),17*z+9*g),sm(.55,1.52,z*.59+a*.53))
  elif n=='grasa':
   alfa=sm(.857,.35,oval+.24*g+.17*a+.102*z)*sm(-2,-.7,z+.5*g)
   c*=.479
  elif n=='carril':
   t=y-.012*np.sin(7*x)-q*.016-.042*a
   alfa=sm(.15,.024,np.minimum(abs(t-.29),abs(t-.68)))*(.75+.19*q+.21*g+.12*z)
   alfa+=.22*sm(.98,.42,oval+.23*g)
   c=tin(c*.74,9*z-13*sm(.008,.049,np.abs(((x*28+2*np.abs(t-.45))%1)-.5)))
  else:
   if n.startswith('huella'):
    im=Image.new('L',(w,h))
    texto(im,n[-1],(41,36,w-41,h-36),255,'arialbd')
    alfa=np.array(im,dtype='f')/255
   else:alfa=sm(.056,.026,abs(y-.5)*.11+.002*g+.002*z)
   alfa*=sm(1.43,.22,a+.39*g+.366*z+.211*q)*.957
   c=tin(color([206,165,73]if n=='ocrevia'else [199,193,162]),9*z+12*g+11*q)
  alfa=sat(alfa)*borde
  return entero(np.dstack([c,(alfa>r.uniform(.062,.979,s))*255]))
 c=cartel(n,w,h)
 d=np.minimum(np.minimum(x,1.-x)*w,np.minimum(y,1.-y)*h)
 ox=sm(.647,1.28,.591*a+.34*st+.302*z+.2*g+.56*sm(14.,0.,d))
 c=tin(c,8*z+6*a+4*g-8*st)
 c=mix(c,tin(color([103,76,45]),19*a+12*z+9*g),ox)
 return entero(np.dstack([c,np.full(s,255,dtype='f')]))
def componer(p):
 t=p/'texturas';b=p/'materiales';b.mkdir(parents=True,exist_ok=True)
 out=np.zeros((2048,2048,4),dtype='uint8')
 for i,(n,(x,y,X,Y))in enumerate(CAJAS.items()):out[y:Y,x:X]=parche(n,X-x,Y-y,i)
 png(out,t,'barrio_ca')
 a=compilar(t/'barrio_ca.png',b)
 save(p/'materia.json',dict(src={'barrio_ca.png':a['origen']},paa={'barrio_ca':a},mat={},ImageToPAA=sha(IMG),CfgConvert=sha(CONV)))
 print('Atlas Kingisepp',a['paa'],flush=True)
if __name__=='__main__':componer(T/sys.argv[1])
