"""Fichas a partir de las coordenadas del paquete y capturas originales, sin montajes fotográficos."""
from cartografia import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFont,stringWidth
from reportlab.lib.colors import HexColor
from pypdf import PdfReader
for key,f in zip(['regular','fuerte','fino','mono'],['segoeui','segoeuib','segoeuil','consola']):
 registerFont(TTFont(key,'C:/Windows/Fonts/'+f+'.ttf'))
C=PALETA
def pintar(c,v):return HexColor(C.get(v,v))
def tip(c,x,y,v,tam=10,fuente='regular',color='ink',align=0,tope=None):
 if tope:assert stringWidth(v,fuente,tam)<tope,(v,stringWidth(v,fuente,tam))
 c.setFillColor(pintar(c,color))
 c.setFont(fuente,tam)
 [c.drawString,c.drawCentredString,c.drawRightString][align](x,y,v)
def texto(c,x,y,an,s,tam=11,dy=14.75,color='ink',f='regular'):
 lin=''
 for t in s.split(' '):
  nxt=lin+' '+t if lin else t
  if stringWidth(nxt,f,tam)>an:
   tip(c,x,y,lin,tam,f,color);y-=dy;lin=t
  else:lin=nxt
 if lin:tip(c,x,y,lin,tam,f,color);y-=dy
 return y
def cuadro(c,x,y,w,h,col):
 c.setFillColor(pintar(c,col));c.rect(x,y,w,h,stroke=0,fill=1)
def circulo(c,x,y,r,col):
 c.setFillColor(pintar(c,col));c.circle(x,y,r,stroke=0,fill=1)
def tr(c,pts,w=.6,color='ink',rell=None,guion=None,cerrar=False):
 if len(pts)<2:return
 p=c.beginPath();p.moveTo(*pts[0])
 for a,b in pts[1:]:p.lineTo(a,b)
 if cerrar or rell:p.close()
 if rell:c.setFillColor(pintar(c,rell))
 if color:c.setStrokeColor(pintar(c,color))
 c.setLineWidth(w);c.setDash(guion or [])
 c.drawPath(p,stroke=int(color is not None),fill=int(rell is not None))
 c.setDash([])
def num(a,n=2):
 if n==0:return str(int(a))
 return f'{a:.{n}f}'.replace('.',',')
def breve(x):return num(x,0)if int(x)==x else num(x,1)
def dim(g):return breve(g['ancho'])+' × '+breve(g['fondo'])+' m'
def plano_local(c,s,l,x,y,w,h):
 c.saveState();cp=c.beginPath();cp.rect(x,y,w,h);c.clipPath(cp,stroke=0,fill=0)
 c.setLineCap(1);c.setLineJoin(1)
 X,Z,span=VENTANA[l['id']]
 a=w/span
 t=matriz([x+w*.5-X*a,y+h*.5-Z*a])
 def xy(v):return t+matriz(v)*a
 def linea(v,*b,**kw):tr(c,xy(v),*b,**kw)
 def marca(p,r,color):circulo(c,*xy(p),r,color)
 def visible(p):return abs(p[0]-X)<span*.5+7 and abs(p[1]-Z)<h*.5/a+7
 cuadro(c,x,y,w,h,'campo')
 for n,pts in s['lineas']:linea(pts,.54,'nivel')
 for g in s['agua']:linea(g,1,'mar','agua')
 for pa in s['patios']:linea(pa,.1,None,'rellano')
 for t0,li in s['vias']:
  if t0=='tren':
   linea(li,a*3.2,'nivel');linea(li,a*1.75,'via');linea(li,a*1.22,'papel');linea(li,.65,'via',guion=(1.1,2.1))
  elif t0=='carreteras':linea(li,6.8*a,'firme')
  elif t0 in ('caminos','pistas'):linea(li,a*(1.9 if t0=='caminos'else 2.64),'rellano')
 for nom,tp,an,li in s['viales']:
  linea(li,(an+.2)*a,'nivel')
  linea(li,an*a,'paseo' if tp in ('calzada','arena')else 'fondo')
 for g in s['madera']:linea(g,.44,'tronco','#B7AB8F')
 for ox,oz,r in s['arboles']:
  if not visible([ox,oz]):continue
  marca([ox,oz],r*a,'vegetal');marca([ox,oz],.82,'tronco')
 for o in s['objetos']:
  k=o['tipo'];p=o['p']
  if k=='reserva':continue
  if k=='verde':
   marca(p,o['radio']*a,'nuevo');marca(p,1.08,'tronco')
  else:linea(o['pl'],.46,'borde' if k not in ('calle','cerca','detalle')else None,k)
 lot=l['esquinas']
 linea(lot,1.1,'linde','lote',guion=(4.5,2.8))
 for k,d in l['propuesta'].items():linea(d['esquinas'],.8,'acento','propuesto' if k=='cuerpo'else'detalle_obra')
 if l.get('giro_camion'):
  q=l['giro_camion']
  linea(q['contorno'],.55,'acceso','camion')
  linea(q['linea'],1.15,'acceso',guion=(3,2))
  for u in q['soportes_propuestos']:
   a1=u['lado']*a;px,py=xy(u['centro']);cuadro(c,px-a1/2,py-a1/2,a1,a1,'pilar')
 for p in lot:marca(p,2.2,'linde')
 for n,obj in enumerate(l['accesos']):
  if 'itinerario_pie'in obj:
   puntos=[obj['umbral'],*obj['itinerario_pie']['desde_borde']]
   linea(puntos,2.7,'papel');linea(puntos,1.3,'acceso')
  p=xy(obj['borde']);circulo(c,*p,7.3,'papel');circulo(c,*p,6.2,'acceso')
  tip(c,p[0],p[1]-2.65,str(n+1),7.8,'fuerte','papel',1)
 p=xy(l['centro']);circulo(c,*p,2.1,'ink')
 tr(c,[p-[4.3,0],p+[4.3,0]],.7);tr(c,[p-[0,4.3],p+[0,4.3]],.7)
 cuadro(c,x+8,y+8,10*a+33,18,'papel')
 for n in range(2):cuadro(c,x+14+n*5*a,y+14,5*a,4,'ink'if not n else'tronco')
 tip(c,x+10*a+17.5,y+13.2,'10 m',7,'fuerte','ink')
 dx=x+w-18;dz=y+h-37
 circulo(c,dx,dz+13,15,'papel')
 tr(c,[[dx,dz+16],[dx-4,dz+4],[dx,dz+6.6],[dx+4,dz+4]],.5,'ink','ink')
 tip(c,dx,dz+18.4,'N',6.5,'fuerte','ink',1)
 c.restoreState()
RESUMEN={
 'M01':('Vestíbulo de ladrillo revocado y zócalo de piedra. Abrir la planta baja entre la plaza y los andenes. El reloj debe leerse desde el paseo.', 'Dejar el tope de vía y su poste fuera de la marquesina. La salida oeste mira al quiosco.'),
 'B01':('Salón de una planta y altillo de madera con cubierta a dos aguas. Puerta doble bajo el pórtico y letras sueltas en la fachada.', 'El pórtico mira a la bomba. Conservar el claro de reunión y la salida trasera del huerto.'),
 'U01':('Oficina baja con porche y cabina acristalada hacia el agua. La señal de listones rojiblancos se apoya en un bastidor independiente.', 'Separar el mirador del tronco caído. Conservar el camino al golfo, la playa y el humedal.'),
 'U02':('Pórtico fijo de acero envejecido con celosía ocre, pasarela superior y cabina al norte. Mantener el vano abierto a la carga.', 'Retrasar los primeros pilares hasta Z 8797,20. Camión de 7,5 × 2,65 m con 0,55 m de margen en planta. Falta probar la maniobra en juego.')}
def datos(l):
 c=l['centro']
 return [('X  ESTE',num(c[0])),('Z  NORTE',num(c[1])),('Y  TERRENO',num(l['y'],3)),('FRENTE',breve(l['frente_desde_norte'])+'°'if l['id']!='M01'else '170,33°')]
def ficha(c,s,l,foto,n,i,doc):
 W,H=842.,595.
 cuadro(c,0,0,W,H,'papel')
 cuadro(c,0,H-8,W,8,'ink')
 tip(c,28,559,'BALTIC     /     PLAN DE POBLAMIENTO',9.4,'fuerte','acceso')
 tip(c,813,559,'SOLAR  ' +l['id']+'     /     0'+str(i+1)+'   DE   04',9,'fuerte','soft',2)
 tip(c,27,519,l['nombre'],30,'fuerte','ink')
 tip(c,814,524,l['localidad'],17,'regular','ink',2)
 tr(c,[[28,506],[814,506]],.75,'nivel')
 tip(c,28,482,'RESERVA LIBRE',9,'fuerte','acento')
 tip(c,28,460,dim(l),15,'fuerte','ink')
 for j,(k,v)in enumerate(datos(l)):
  x=189+j*113
  tip(c,x,482,k,8.35,'fuerte','soft')
  tip(c,x,460,v,14,'regular','ink')
 x=646
 tip(c,x,482,'RÓTULO PROPUESTO',8.35,'fuerte','soft')
 tip(c,x,461,l['rotulo'],11.8,'fuerte','acceso',tope=171)
 plano_local(c,s,l,28,160,441,281)
 for j,(nombre,col)in enumerate([('Solar','linde'),('Cuerpo','propuesto'),('Elemento','detalle_obra'),('Acceso','acceso')]+([('Giro','camion')]if l['id']=='U02'else[])):
  x=29+85*j;cuadro(c,x,140,11,7,col);tip(c,x+16,140,nombre,8.5,'regular','ink')
 x=491
 c.drawImage(str(foto),x,259.31,width=323,height=181.69,preserveAspectRatio=True)
 tip(c,x,246,'DAYZ    /    '+n+'    /    TERRENO ACTUAL',8.3,'fuerte','soft')
 tip(c,814,246,'SIN CONSTRUIR',8.3,'fuerte','acento',2)
 txt,obs=RESUMEN[l['id']]
 y=texto(c,x,222,323,txt,11.3,14.4)
 y=texto(c,x,y-4.,323,l['altura'],10.2,13.2,'soft')
 assert y>133,y
 tr(c,[[28,127],[814,127]],.75,'nivel')
 tip(c,28,106,'GEOMETRÍA PROPUESTA',8.5,'fuerte','acento')
 tip(c,262,106,'ACCESOS',8.5,'fuerte','acento')
 tip(c,491,106,'CONDICIONES DE ENCAJE',8.5,'fuerte','acento')
 q=l['propuesta']
 tip(c,28,86,'Cuerpo de '+dim(q['cuerpo']),10.2,'fuerte')
 y=texto(c,28,70,215,l['detalle']+' de '+dim(q['accesorio'])+'.',9.75,12.5)
 assert y>40.
 for j,u in enumerate(l['accesos']):
  y=84-20*j
  circulo(c,269,y+3,6.65,'acceso');tip(c,269,y+.27,str(j+1),8.1,'fuerte','papel',1)
  tip(c,281,y,u['nombre'],9.6,'fuerte','ink',tope=96)
  tip(c,472,y,'Y '+num(u['cota'],3),9.35,'mono','soft',2)
 yy=texto(c,491,86,323,obs,10.,13.4)
 assert yy>=40.
 tr(c,[[28,37],[814,37]],.6,'nivel')
 tip(c,28,20,'Metros locales. Centro marcado con una cruz. Frente en sentido horario desde el norte.',8.15,'regular','soft')
 tip(c,814,20,'Baltic '+doc['mapa'][:8]+'    /    '+doc['credito'],8.15,'regular','soft',2)
 c.showPage()
def ejecutar(root,fotos,destino,guia=None):
 doc=read(root/'plano.json')
 c=Canvas(str(destino),pagesize=(842.,595.),invariant=1,pageCompression=1,lang='es')
 c.setTitle('Baltic  /  Cuatro solares para los edificios singulares')
 c.setAuthor('Baltic')
 for i,l in enumerate(doc['fichas']):
  n=(guia or {}).get(l['id'],l['fotos'][0]);foto=fotos/(n+'.jpg')
  with Image.open(foto)as im:assert im.size==(1600,900)
  ficha(c,doc['sectores'][l['sector']],l,foto,n,i,doc)
 c.save()
 rd=PdfReader(destino)
 assert len(rd.pages)==4
 for p,q in zip(rd.pages,doc['fichas'],strict=True):
  txt=p.extract_text()
  assert q['rotulo']in txt and q['nombre']in txt and dim(q)in txt
 print('fichas leídas',sha(destino)[:14],flush=True)
if __name__=='__main__':ejecutar(*map(Path,sys.argv[1:]))
