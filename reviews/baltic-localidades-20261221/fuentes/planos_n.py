"""Láminas de replanteo. Situación en el barrio con el norte arriba y planta local para el modelador."""
from encargos_n import *
from PIL import Image,ImageDraw,ImageFont
import io,functools,math
PAPEL='#faf8f1'; NEGRO='#192f30'; GRIS='#536965'; VERDE='#04685e'; ROJO='#b44721'; DEG='#dddfcd'; GRAVA='#d7bd92'; TINTA='#274b4c'
@functools.lru_cache(None)
def fuente(sz,n):
 return ImageFont.truetype('C:/Windows/Fonts/'+('segoeui' if n==0 else 'segoeuib' if n==1 else 'consola')+'.ttf',int(sz*2))
def num(x,a=2):return f'{float(x):.{a}f}'.replace('.',',').replace('-0,'+'0'*a,'0,'+'0'*a)
def simple(x):return f'{float(x):g}'.replace('.',',')
def unidad(x):return simple(x)+' m'
class Hoja:
 def __init__(self):
  self.im=Image.new('RGB',(3360,2320),PAPEL)
  self.p=ImageDraw.Draw(self.im)
 def txt(self,x,y,n,size=18,b=0,c=NEGRO,an='lm',maxw=None):
  fs=fuente(size,b)
  ancho=fs.getlength(n)
  while maxw and ancho>maxw*2:
   size-=1;assert size>12,n
   fs=fuente(size,b);ancho=fs.getlength(n)
  rect=self.p.textbbox((x*2,y*2),n,font=fs,anchor=an)
  assert rect[0]>=0 and rect[2]<=3360 and rect[1]>=0 and rect[3]<=2320,n
  self.p.text((x*2,y*2),n,font=fs,anchor=an,fill=c)
 def linea(self,q,c=NEGRO,w=1):
  self.p.line([tuple(np.rint(np.array(r)*2).astype(int)) for r in q],fill=c,width=round(w*2),joint='curve')
 def rect(self,x,y,x1,y1,c,cont=None,w=1):
  self.p.rectangle((2*x,2*y,2*x1,2*y1),fill=c,outline=cont,width=round(w*2))
 def pol(self,q,c=None,cont=None,w=1):
  q=[tuple(np.rint(np.array(r)*2).astype(int)) for r in q]
  self.p.polygon(q,fill=c,outline=cont,width=int(w*2))
 def disco(self,x,y,r,c,cont=None):
  self.p.ellipse((2*(x-r),2*(y-r),2*(x+r),2*(y+r)),fill=c,outline=cont,width=2)
 def flecha(self,q,r,c=ROJO):
  v=np.asarray(r);u=v-q;u=u/np.linalg.norm(u);t=u[::-1]*[1,-1]
  self.linea([q,v-u*6],c,2.4);self.pol([v,v-u*11+5*t,v-u*11-5*t],c)
 def guardar(self):
  buf=io.BytesIO()
  self.im.resize((2100,1450),Image.Resampling.LANCZOS).save(buf,'PNG',compress_level=7)
  return buf.getvalue()
def contexto(h,d,ub,reg,cs):
 k=d['k'];s=Solar(k)
 x0=41;y0=222;x1=640;y1=821;cx=(x0+x1)/2;cy=(y0+y1)/2
 p=np.array(d['p']);a=64 if k not in EQUIPOS else 44;esc=(x1-x0)/(2*a)
 def xy(x):return (cx,cy)+np.array([esc,-esc])*(np.asarray(x)-p)
 rec=sh.box(*(p-a),*(p+a))
 h.rect(x0,y0,x1,y1,'#e9ebdb')
 def geom(g,col,c=None,w=1):
  g=g.intersection(rec)
  for t in sh.get_parts(g):
   if t.geom_type=='Polygon'and not t.is_empty:h.pol(xy(t.exterior.coords),col,c,w)
   elif t.geom_type=='LineString' and not t.is_empty:h.linea(xy(t.coords),col,w)
   elif t.geom_type in ('MultiPolygon','MultiLineString'):geom(t,col,c,w)
 for q in range(-60,61,20):
  if abs(q)>a:continue
  x,y=xy(p+q)
  h.linea([(x,y0),(x,y1)],'#dadfcc',.8);h.linea([(x0,y),(x1,y)],'#dadfcc',.8)
 nuevos={e['id']:e['raiz'][::2]for e in cs}
 for planta,origen,tip,rad in zip(s.verde,s.xz,s.tip,s.rad):
  r=np.asarray(nuevos.get(int(planta['ids']),origen));tam=min(2.7,max(.44,rad[2]*.64))
  if np.max(abs(r-p))<a-tam:h.disco(*xy(r),esc*tam,'#b4c4a4'if tip in ('conifera','frondosa')else'#ced6b8')
 for t,g in s.vias:
  if t not in ('playa','llegadas'):
   geom(g.buffer(3.1 if t in ('principales','carreteras')else 1.65),'#c4c6b8')
   geom(g,'#957a66'if t!='tren'else'#575652',None,1.3)
 for _,(t,g)in s.fijos.items():
  geom(g,{'ribera':'#8ebbc0','calzada':'#aa9c88','ferro':'#66555c','fijo':'#637471','verde':'#8ea481'}[t])
 for g in ub['plazas']:geom(sh.Polygon(g),'#e2cbab')
 for calle in ub['calles']:
  v=sh.LineString(calle['p'])
  geom(v.buffer(calle['semiancho']),GRAVA);geom(v,'#b68e64',None,1.)
 for g in ub['pasos']:geom(sh.LineString(g['p']).buffer(g['semiancho']),'#8fbbb2')
 for e in reg:
  if 'raiz'in e:
   r=e['raiz'][::2]
   if np.max(abs(r-p))<a-2:h.disco(*xy(r),4,'#98b491')
  else:
   geom(sh.from_wkb(e['casco']),'#546963'if 'salidas'in e else '#80918a')
 for g in ub['pasos']:geom(sh.LineString(g['p']),VERDE,None,2.6)
 h.pol(xy(d['solar']),None,ROJO,1.5)
 h.pol(xy(d['huella']),'#cc6236',ROJO,1.5)
 if 'sendero'in ub:
  g0=sh.LineString(ub['sendero'])
  geom(g0,PAPEL,None,3.8);geom(g0,VERDE,None,1.9)
  for u in (g0.coords[0],g0.coords[-1]):h.disco(*xy(u),3.7,VERDE,PAPEL)
 rz=np.array([d['eje_este'],d['eje_fondo']])
 for ac in d['soleras']:
  b=xy(p+np.array(ac['centro'][::2])@rz)
  h.disco(*b,4.7,ROJO if ac==d['soleras'][0]else VERDE,PAPEL)
 h.rect(x0,y0,x1,y1,None,'#b4bdae')
 h.rect(57,237,105,317,PAPEL)
 h.txt(81,253,'N',15,1,NEGRO,'mm')
 h.pol([(81,267),(71,302),(81,295)],NEGRO);h.pol([(81,267),(91,302),(81,295)],VERDE)
 h.rect(57,767,57+20*esc+29,804,PAPEL)
 h.rect(70,790,70+10*esc,795,NEGRO);h.rect(70+10*esc,790,70+20*esc,795,PAPEL,NEGRO)
 h.txt(70,780,'0',12,1,NEGRO);h.txt(70+20*esc,780,'20 m',12,1,NEGRO,'rm')
 for j,(etq,color)in enumerate([('Encargo','#cc6236'),('Construcción','#546963'),('Camino',GRAVA),('Arbolado','#98b491')]):
  xx=[42,177,362,496][j];h.rect(xx,843,xx+14,857,color)
  h.txt(xx+22,850,etq,16,0,GRIS)
 h.txt(42,902,'POSICIÓN DEL CENTRO   /   X   Y   Z',16,1,VERDE)
 h.txt(42,938,'   '.join(num(v,3)for v in d['origen']),24,2,NEGRO)
 h.txt(42,983,'GIRO DESDE EL NORTE',15,1,VERDE)
 h.txt(310,983,'TERRENO BAJO LA HUELLA',15,1,VERDE)
 h.txt(42,1019,simple(d['giro'])+'°   ·   eje +Z',21,1)
 h.txt(310,1019,num(d['min'],3)+' a '+num(d['max'],3)+' m',21,1)
 h.txt(42,1066,'En verde se indica el recorrido entre el camino y la pieza.'if k in EQUIPOS else 'Las posiciones se expresan en metros del mundo.',17,0,GRIS)
def plantalocal(h,d):
 cx=1159;cy=477;f=d['fondo'];a=d['ancho'];b=d['retiro']
 z=d['ref']=='GR01';r=d['ref']=='AL01';q=min(698/(a+2*b),369/(f+2*b))
 def xy(x,y):return np.array([cx+x*q,cy-y*q])
 x0,y0=xy(-a/2,f/2);x1,y1=xy(a/2,-f/2)
 h.rect(673,222,1639,752,'#f1f0e7','#d6dbcd')
 for qx in range(-16,17):
  x=xy(qx*2,0)[0];y=xy(0,qx*2)[1]
  if 692<x<1620:h.linea([(x,241),(x,733)],'#e4e6d9',.7)
  if 240<y<734:h.linea([(695,y),(1618,y)],'#e4e6d9',.7)
 h.rect(x0-q*b,y0-q*b,x1+q*b,y1+q*b,'#e1e6d3','#98a78b',1.25)
 h.rect(x0,y0,x1,y1,'#faf5e7',NEGRO,2)
 y=y0-q*b-53
 h.linea([(x0,y0-3),(x0,y-6)],GRIS)
 h.linea([(x1,y0-3),(x1,y-6)],GRIS)
 h.linea([(x0,y),(x1,y)],GRIS)
 for x in [x0,x1]:h.linea([(x-5,y+5),(x+5,y-5)],GRIS,1.8)
 h.rect(cx-59,y-14,cx+59,y+14,'#f1f0e7')
 h.txt(cx,y,unidad(a),19,1,NEGRO,'mm')
 x=x0-q*b-30
 for yy in (y0,y1):
  h.linea([(x-7,yy),(x0-3,yy)],GRIS)
  h.linea([(x-5,yy+5),(x+5,yy-5)],GRIS,1.8)
 h.linea([(x,y0),(x,y1)],GRIS)
 yy=cy-55 if z else cy
 h.rect(x-37,yy-14,x+37,yy+14,'#f1f0e7')
 h.txt(x,yy,unidad(f),18,1,NEGRO,'mm')
 h.txt(1620,247,'+Z   ↑',16,1,GRIS,'rm')
 h.txt(1620,721,'+X   →',16,1,GRIS,'rm')
 if z:
  h.rect(x0+2,cy-1.6*q,x1-2,cy+1.6*q,'#ddeee3')
  for i in (-1,1):h.flecha((cx+153*i-45,cy),(cx+153*i+45,cy),VERDE)
 elif r:
  h.rect(cx-.65*q,y0+2,cx+.65*q,y1-2,'#ddeee3')
  h.txt(cx+155,cy,'Cajas y apoyos',17,1,VERDE,'mm')
  h.txt(cx-155,cy,'Cajas y apoyos',17,1,VERDE,'mm')
 else:
  h.txt(cx,cy-20,'Suelo interior',18,1,VERDE,'mm')
  for (x,y),cc,i in zip([(x0+13,y1-19),(x1-13,y1-19),(x1-13,y0+19),(x0+13,y0+19)],d['cotas_esquinas'],[0,1,2,3]):
   h.txt(x,y,num(cc-d['cota'],3),15,2,GRIS,'lm'if i in (0,3)else 'rm')
  h.txt(691,730,'Esquinas en Y local',15,0,GRIS)
 h.linea([(cx-8,cy),(cx+8,cy)],NEGRO,1.4);h.linea([(cx,cy-8),(cx,cy+8)],NEGRO,1.4)
 h.txt(cx,cy+24,'0,000',16,2,NEGRO,'mm')
 for j,l in enumerate(d['soleras']):
  x,y=xy(*l['centro'][::2]);an=l['ancho']*q/2
  col=(ROJO,VERDE)[j];s=1 if j==0 else -1
  if z:
   h.linea([(x,y-an),(x,y+an)],col,6)
   h.flecha([x-43*s,y],[x-8*s,y],col)
   u=x-(q*b+45)*s;v=y
  else:
   h.linea([(x-an,y),(x+an,y)],col,6)
   h.flecha([x,y+s*34],[x,y+s*6],col)
   u=x;v=y+s*(b*q+21)
  h.disco(u,v,13,col);h.txt(u,v-1,'AB'[j],15,1,PAPEL,'mm')
 h.txt(676,792,'03   /   ENCUENTRO CON EL TERRENO',16,1,VERDE)
 cols=[718,905,1041,1183,1333,1517]
 for x,et in zip(cols,['Paso','X local','Z local','Luz libre','Y terreno','Subida']):
  h.txt(x,835,et,17,1,NEGRO)
 h.linea([(676,854),(1639,854)],'#b9c9b9',1.5)
 for j,(l,y)in enumerate(zip(d['soleras'],[884,940])):
  h.disco(690,y,13,(ROJO,VERDE)[j]);h.txt(690,y-1,'AB'[j],15,1,PAPEL,'mm')
  u,v,w=l['centro']
  for i,(x,et)in enumerate(zip(cols,[l['nombre'].capitalize(),num(u,2),num(w,2),num(l['ancho'])+' m',num(v,3),num(-v*100,1)+' cm'])):
   h.txt(x,y,et,19,0 if i==0 else 2,NEGRO)
  h.linea([(676,y+28),(1639,y+28)],'#ced6c9')
 alto=1.45 if z else 1.55 if r else d['altura_propuesta']
 h.txt(676,1005,'Resguardo exterior de '+unidad(b)+'     /     Altura '+('máxima' if z or r else 'propuesta')+' de '+unidad(alto),19,1,NEGRO)
 h.txt(676,1041,'Gálibo continuo de 3,20 m sobre la plataforma. Los extremos se apoyan a ras del terreno.'if z else 'Paso central libre de 1,30 m entre los caballetes. La piquera mira a −Z.'if r else 'La fachada mira a −Z. Incluir aleros, peldaños y rampas dentro del rectángulo de la planta.',17,0,GRIS)
 h.txt(676,1068,'Dejar libre la franja de resguardo. Consultar los niveles de cada paso en Solar.json.',17,0,GRIS)
def plano(d,ub,reg,cs):
 h=Hoja()
 h.rect(0,0,1680,141,NEGRO)
 h.rect(42,32,49,109,'#eaa165')
 h.txt(73,44,'BALTIC    /    REPLANTEO      •      '+d['ciudad'].upper(),18,1,'#c2d4c7')
 h.txt(72,91,d['nombre'],38,1,PAPEL,maxw=1250)
 h.txt(1637,62,d['ref'],47,1,PAPEL,'rm')
 h.txt(1637,108,'EXTERIOR' if d['k']in EQUIPOS else 'EDIFICIO',16,1,'#c2d4c7','rm')
 h.txt(42,184,'01   /   SITUACIÓN EN EL BARRIO',16,1,VERDE)
 h.txt(676,184,'02   /   PLANTA EN EJES DEL MODELO',16,1,VERDE)
 h.txt(1639,184,'Medidas en metros    ·    Y hacia arriba',17,0,GRIS,'rm')
 contexto(h,d,ub,reg,cs);plantalocal(h,d)
 h.linea([(42,1099),(1639,1099)],'#aab6ab')
 h.txt(42,1129,'BALTIC    /    '+d['ref']+'     •     '+d['ciudad'].upper(),15,1,TINTA)
 h.txt(1639,1129,'Guía de implantación   /   Usar Solar.obj a escala 1∶1   /   Excluir la guía del modelo de juego',16,0,GRIS,'rm')
 return h.guardar()
def montar(nativo,sub='Solares',seleccion=[]):
 f=T/nativo;ub=read(f/'urbanizacion.json');reg=read(f/'registro.json');cs=read(f/'ajustes.json')
 nodos=read(f/'solares.json')+read(f/'equipos.json')
 assert len(nodos)==11
 for z in nodos:
  k=z['k'];ref=z['ref'];ruta=OUT/'Solares'/ref
  if seleccion and ref not in seleccion:continue
  d=read(ruta/'Solar.json')
  assert all(d[a]==b for a,b in z.items()if a!='nombre')
  assert (ruta/'Encargo.md').read_text('utf8')==brief(k)
  assert (ruta/'Solar.obj').read_text('utf8')==malla_guia(k)
  if k in EQUIPOS:
   prueba=read(f/'pasos-exteriores.json')
   assert prueba['mundo']==read(f/'wrp.json')['wrp']
   camino,=[x for x in prueba['pasos']if x['ref']==ref]
   ub[k]['sendero']=camino['recorrido']
   if sub=='Solares':save(ruta/'Accesos.json',camino)
  h=plano(d,ub[k],[v for v in reg if v['k']==k],cs)
  savepath=(OUT if sub=='Solares'else T)/sub/ref/'Plano.png'
  outdata(savepath,h)
  print(ref,code(h)[:10])
if __name__=='__main__':montar(sys.argv[1],sys.argv[2],sys.argv[3:])
