"""Atlas independiente de taller, esmaltes, estampillas y programas de teatro."""
from tonos_patio import *
from PIL import ImageFont
# Altura en textura y en metros de las muestras de taller.
LISTA={
 'pino':(0,203,4.92,.56),'corte':(203,361,2.1,.34),'cabo':(361,447,2.9,.13),
 'cal':(447,561,3.54,.22),'ocre':(561,689,3.69,.28),'azulmar':(689,805,3.64,.237),
 'goma':(805,907,2.98,.39),'salva':(907,1034,3.34,.268)}
LIT={
 'programa':(12,1044,988,1580),'bodega':(12,1594,578,1762),'puerta':(12,1772,578,1936),
 'placaDK':(12,1945,576,2038),'riesgo':(593,1594,988,1828),'folio':(593,1840,784,2035),
 'papeleta':(796,1840,988,2035),'norte':(1006,1044,1584,1188),'puerto':(1006,1201,1584,1374),
 'aros':(1006,1388,1584,1487),'turnos':(1006,1500,1584,1809),'mesa':(1006,1822,1584,2036),
 'ancla':(1599,1044,2036,1481),'tablilla3':(1599,1496,2036,1711),
 'numeros':(1599,1723,2036,1858),'madera':(1599,1872,2036,2036)}
def rotulo():
 w=2048;h=1014;D=1034
 papel=Image.new('RGB',(w,h),(97,84,66));p=ImageDraw.Draw(papel)
 T='#c6b591';N='#242e2e';Ro='#933821';Am='#bf8c41';Av='#284a53';V='#456461';Ma='#574635'
 def letras(x,y,txt,sz,c,f='arialbd',an='mm',maxw=None):
  fuente=ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',sz)
  if maxw and fuente.getlength(txt)>maxw:fuente=ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',max(7,int(sz*maxw/fuente.getlength(txt))))
  p.text((x,y-D),txt,font=fuente,fill=c,anchor=an)
 def caja(x,y,X,Y,c,ol=None,w=1):p.rectangle((x,y-D,X,Y-D),c,ol,w)
 def disco(x,y,a,c):p.ellipse((x-a,y-D-a,x+a,y-D+a),c)
 def pol(li,c):p.polygon([(x,y-D)for x,y in li],c)
 def linea(li,c,w):p.line([(x,y-D)for x,y in li],c,w)
 def banda(n,fondo,tinta,text,sz,iden=False):
  l,y,r,v=LIT[n];X=(l+r)/2;Y=(y+v)/2
  caja(l-4,y-4,r+4,v+4,fondo)
  caja(l+9,y+8,r-9,v-8,None,tinta,4)
  for a in (l+19,r-19):
   for b in (y+19,v-19):
    disco(a,b,5,'#8a806b');disco(a+1,b+1,3,N)
  if text:letras(X,Y,text,sz,tinta,'arialbd','mm',r-l-56)
  return X,Y
 caja(7,1039,992,1587,V)
 caja(21,1055,976,1567,Ma,T,5);caja(28,1061,969,1144,Av)
 letras(510,1099,'А Ф И Ш А',71,'#e0cba6','timesbd')
 for x in [57,718]:
  linea([(x,1090),(x+186,1090)],T,2);linea([(x,1106),(x+186,1106)],T,2)
  disco(x+94,1098,11,Am)
 # Programación municipal. Papel sobre papel y cantos rasgados.
 caja(40,1153,232,1536,T);caja(52,1171,311,1543,Ro)
 caja(60,1179,303,1534,None,Am,3)
 letras(181,1211,'КИНО',51,T)
 disco(181,1322,75,Am);pol([(68,1422),(92,1347),(152,1358),(191,1296),(207,1311),(280,1257),(291,1422)],Av)
 for x,y in [(90,1300),(116,1274),(237,1319)]:linea([(x-13,y-5),(x,y),(x+15,y-10)],N,4)
 letras(181,1451,'БЕЛЫЕ НОЧИ',30,T,'timesbd');letras(181,1500,'16 • 18 • 20 ч',24,T)
 caja(322,1165,511,1549,'#b4a57e')
 pol([(343,1160),(602,1165),(606,1457),(578,1515),(560,1500),(522,1528),(349,1520)],T)
 letras(475,1194,'ТЕАТР ТЕНЕЙ',36,N,'timesbd')
 disco(477,1325,91,Av);disco(488,1318,73,Am);disco(506,1302,70,Av)
 pol([(454,1428),(464,1368),(442,1345),(430,1315),(454,1334),(461,1304),(475,1310),(503,1324),(493,1342),(501,1355),(478,1366),(532,1420)],N)
 letras(474,1450,'ЛЕСНАЯ СКАЗКА',26,Ro)
 letras(470,1491,'начало в 17 часов',18,N,'courbd')
 caja(615,1160,936,1531,Am);caja(641,1170,948,1548,Av)
 letras(795,1212,'ОРКЕСТР',52,T,'timesbd');letras(795,1257,'НАРОДНЫХ ИНСТРУМЕНТОВ',19,T)
 pol([(676,1402),(762,1308),(847,1458)],Ro)
 for i in range(3):linea([(739+i*10,1374),(879+i*6,1302)],Am,5)
 disco(918,1380,13,T);linea([(927,1382),(927,1322),(889,1331),(889,1380)],T,4);disco(882,1387,13,T)
 letras(806,1506,'СУББОТА   19.00',29,Am)
 caja(556,1380,704,1528,'#ccb78e');letras(631,1401,'ОБЪЯВЛЕНИЕ',16,Ro)
 for i in range(6):linea([(567,1419+i*14),(691-9*(i%3),1419+i*14)],Ma,3)
 for i in range(9):linea([(568+i*15,1502),(568+i*15,1529)],Ma,2)
 for x,y in [(75,1188),(296,1184),(357,1173),(588,1180),(568,1391),(688,1394),(657,1184),(934,1182),(484,1510)]:
  disco(x+1,y+2,6,'#312c29');disco(x,y,4,'#a19575')
 banda('bodega',V,T,'РЕКВИЗИТ',81)
 banda('puerta',Ro,T,'СЛУЖЕБНЫЙ ВХОД',56)
 banda('placaDK',Av,T,'ДОМ КУЛЬТУРЫ',53)
 banda('riesgo',T,Ro,None,0)
 letras(790,1664,'СТОЙ!',69,Ro)
 letras(790,1762,'ИДЁТ ПОГРУЗКА',38,N)
 for n,t in [('folio','КВИТАНЦИЯ'),('papeleta','НАРЯД')]:
  a,b,c,d=LIT[n];caja(a-4,b-4,c+4,d+4,T)
  letras((a+c)/2,b+21,t,20,N,'courbd')
  for i in range(10):linea([(a+21,b+48+i*14),(c-14,b+48+i*14)],Ma,2)
  for i in range(2):linea([(a+42+i*64,b+38),(a+42+i*64,d-18)],Ma,2)
  p.ellipse((a+62,b+91-D,a+127,b+154-D),outline=Av,width=5)
 banda('norte',Ma,T,'ПРИЁМКА ЛЕСА',60)
 banda('puerto',Av,T,'КАПИТАНИЯ',78)
 banda('aros',Ro,'#dbd0b1','СПАСАТЕЛЬНЫЙ ПОСТ',45)
 banda('turnos',Av,T,None,0)
 letras(1294,1551,'МОРСКОЙ ПОРТ',46,T);letras(1294,1601,'УСТЬ-ЛУГА',37,T)
 for i,r in enumerate(['ПРИЧАЛ    04   →','СЛУЖБА СУДС   ↑','←   ДЕЖУРНЫЙ']):
  linea([(1042,1632+i*52),(1550,1632+i*52)],T,2)
  letras(1294,1656+i*52,r,35,T,'arialbd')
 banda('mesa',T,Ma,None,0);letras(1294,1865,'ПУНКТ ОБМЕРА',50,N)
 letras(1293,1926,'ДРЕВЕСИНЫ',45,N);letras(1293,1982,'УЧАСТОК  03',36,Ro)
 banda('ancla',Av,T,None,0)
 disco(1817,1145,38,T);disco(1817,1145,18,Av)
 linea([(1817,1169),(1817,1395)],T,25)
 linea([(1721,1205),(1913,1205)],T,21)
 p.arc((1667,1091-D,1967,1400-D),18,162,T,25)
 for sign in (-1,1):pol([(1817+sign*142,1264),(1817+sign*98,1319),(1817+sign*174,1319)],T)
 letras(1817,1442,'УСТЬ-ЛУГА',33,T)
 banda('tablilla3',Am,N,'03',158);banda('numeros',Av,T,'04',92)
 banda('madera',T,N,'ЛЕС • 6 м',66)
 return np.asarray(papel).astype(FL)
def oficio(dst):
 s=(2048,2048)
 c=np.zeros(s+(3,),np.uint8)
 h,r,b=(np.zeros(s,FL)for _ in range(3));rg=np.random.default_rng(81488)
 base={'cal':[189,186,159],'ocre':[204,146,52],'azulmar':[42,76,94],'goma':[41,39,36],'salva':[184,59,28]}
 for nombre,(lo,hi,L,H) in LISTA.items():
  tam=(hi-lo,2048)
  y,x=np.indices(tam,dtype=FL)
  gr=rg.standard_normal(tam,dtype=FL);a=ruido(rg,tam,2.4)
  nu=fractal(rg,tam,[(118,.653),(41,.41),(17,.28),(6,.255),(2.6,.18)])
  ray=ruido(rg,tam,73,3.8);sal=ruido(rg,tam,18,3.)
  z=.5+gr*.071+a*.078+.087*nu
  r0=.77+.047*nu;spec=9.
  if nombre in ('pino','corte','cabo'):
   if nombre=='pino':
    g=np.exp(-((x-346)/82)**2-((y-77)/32)**2)+np.exp(-((x-1432)/148)**2-((y-121)/24)**2)
    beta=np.sin(.64*y+5.2*g*3+.73*nu+1.6*ray+1.3*np.cos(.017*x+.032*y))
    grieta=escalon(1.02,1.52,sal*.41+1.24*ray+.24*gr)*escalon(.2,.8,nu+.3*gr)
    cc=tono(color([154,123,83]),6.7*gr+7*a+8.9*nu-8*ray-9*sal+6.6*beta-27*g-28*grieta)
    cc=mezcla(cc,tono(color([124,112,92]),8*ray+gr*5),escalon(.2,1.41,.7*nu+.46*ray+sal*.4))
    z+=.102*sal-.096*beta+.075*ray-.42*grieta
   elif nombre=='corte':
    ox=modul(x,302);oy=y-79.;radio=np.hypot(ox+2.6*nu,oy+4.8*nu)
    an=np.sin(1.25*radio+.34*a+.78*ray)
    cc=tono(color([145,119,82]),gr*7+ray*4+nu*11+a*6-an*11)
    z+=.09*an-.07*ray
   else:
    rad=modul(x+y*.86+ray,19)
    cc=tono(color([126,111,82]),gr*9+nu*11+sal*4+ray*6-38*caida(rad,4))
    z+=.08*ray-.64*caida(rad,4)
  else:
   rust=escalon(.73,1.31,nu+.14*gr+.24*a+.14*ray)
   cc=tono(color(base[nombre]),5*gr+a*5+12*nu+5*sal+3*ray)
   if nombre=='goma':
    nervio=escalon(.7,3.95,modul(y+.12*nu,23))
    cc=tono(cc,9*nervio-5*nu)
    z+=.32*nervio
   elif nombre=='salva':
    cc=tono(cc,-18*caida(abs(y-23),1.3))
   else:
    lam=escalon(.61,.91,nu+.12*gr+.24*a+.11*sal)
    cc=mezcla(cc,tono(color([76,77,68]),gr*6.+8*a+nu*7.7),lam)
    cc=mezcla(cc,tono(color([106,61,32]),gr*10+12*a+18*ray),rust*.94)
    z+=-.28*lam+.092*a*rust
    r0=.38+lam*.28+nu*.03;spec=24.-12.*rust
  c[lo:hi]=entero(cc);h[lo:hi]=z;r[lo:hi]=r0;b[lo:hi]=spec
 im=rotulo()
 tam=im.shape[:2];y,x=np.indices(tam,dtype=FL)
 gr=rg.standard_normal(tam,dtype=FL);p=ruido(rg,tam,2.8)
 pa=fractal(rg,tam,[(260,.49),(95,.45),(38,.34),(9,.18),(3,.22)])
 ch=fractal(rg,tam,[(87,.53),(21,.51),(7,.34),(3,.27)])
 surco=ruido(rg,tam,6,133);ll=ruido(rg,tam,2.2,46)
 es=escalon(.83,1.26,ch+.48*pa+.22*gr+.26*surco)
 hu=escalon(.68,1.43,pa*.51+surco*.4+ll*.46+.17*gr)
 fo=rotura(tam,145,112,.58)
 tu=tono(color([89,68,46]),6*gr+12*p+9*ch+8*surco)
 im=tono(im,gr*5.25+3*p+11*ch+7*pa+4*ll-22*hu-22*fo)
 im=mezcla(im,tu,es*.62)
 c[1034:]=entero(im)
 h[1034:]=.48+gr*.074+p*.03-es*.24-fo*.23+surco*.031
 r[1034:]=.69+.17*es
 b[1034:]=10.+5*pa
 escribir(dst,'oficios',c,h,r,b,1.18)
if __name__=='__main__':
 dst=Z/sys.argv[1]/'texturas';dst.mkdir(parents=True,exist_ok=True)
 oficio(dst)
