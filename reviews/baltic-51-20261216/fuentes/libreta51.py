from atlas51 import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pypdf import PdfReader
import subprocess as sp
fonts=dict(reg='segoeui',sem='seguisb',ser='georgia',num='consola')
for key,v in fonts.items():pdfmetrics.registerFont(TTFont(key,'C:/Windows/Fonts/'+v+'.ttf'))
ancho=1000
def net(q):return q.replace('\u2011','-').replace('\u2013','-').replace('\u2014','-')
def size(s,f,pts):return pdfmetrics.stringWidth(net(s),f,pts)
def rows(s,f,pts,width):
 out=[];line=''
 for word in net(s).split():
  q=(line+' '+word).strip()
  if size(q,f,pts)>width:
   assert line;out.append(line);line=word
  else:line=q
 return out+[line]
sheets=[
 ('Firme, puentes y ferrocarril','TREN O33 KING COMUNA'),
 ('Arroyo 25b y lagos del sudeste','GIRO25 LECHO25 PLX205 PLCURVA KUREYA LAGOSE'),
 ('El Zhelcha y la salida al lago','ZALTO ZPUNTA ZLADO ZGIRO ZCURVA ZLAGO'),
 ('El exterior de la curva del Tigoda','TIGX T105 T106 T106B T107N T104'),
 ('Cauces bajos y rápidos','T101 T102 OR113 ORE1 ORER SISTA'),
 ('Lyuta y Orédezh','LY1 LY2 LY3 ORE2 ORE3 ORE4'),
 ('Lemovzha y Saba','LEMO LEMO2 HORMIGON SABA SABAN SABAE'),
 ('Afluentes y accesos','SUYDA VRUDA CHIOR MGAS MGA MG31'),
 ('Las uniones del Tosna','TOSX TOS1 TOS2 TOS3 A120'),
 ('Grava y taludes','VR1 VR2 LAGE MSH'),
 ('Meandros y pasos','CHN CHS ORET OREV LAGN TPUENTE')]
def crear(root,preview=False):
 if preview:
  photos=old;book=read(old/'indice.json')
 else:
  photos=root/'Baltic-Riberas51-Fotos';book=read(photos/'indice.json')
 sites={a['id']:a for a in book['items']}
 assert sorted(k for title,keys in sheets for k in keys.split())==sorted(sites)
 otras=[
  ('Entradas del 25b y otros recodos','AL25 BA25 ZS ZT KR SB'),
  ('El Tigoda y el sur del Tosna','TI TN TC TO'),
  ('El Orédezh desde cinco ángulos','OT OA OC OD OD2'),
  ('Lyuta, Chórnaya, Vruda y Mgá','LYC LYM LYH CHC VC MGC')]
 vistas=['Unión alta del 25b','Codo bajo del 25b','Zhelcha · Brazo inferior','Zhelcha · Brazo oriental','Kureya · Afluente','Saba · Borde de la poza',
 'Tigoda · Dos entrantes','Tigoda · Entrada al remanso','Tigoda · Lengua de grava','Tosna · Margen al sur',
 'Talud del rápido','Entrada de agua','Giro del cauce','Orilla del sur','Confluencia · Ángulo interior',
 'Lyuta · Codo','Lyuta · Meandro central','Lyuta · Salida al norte','Chórnaya · Cauce al noreste','Vruda · Borde de la orilla','Mgá · Curva']
 claves=[v for title,ids in otras for v in ids.split()]
 extra={f['site']:f for a in sites.values()for f in a['frames']if f.get('otro_angulo')and f.get('visita')and not f.get('previo')}
 if not preview:
  assert len(vistas)==len(claves)==21 and set(extra)==set(claves)|{'TDN','TDS'}
  for k,t in zip(claves,vistas):
   f=extra[k]
   sites[k]=dict(id=k,title=t,note=f['note'],frames=[f],current=True)
  sheets[-2:-2]=otras
 pkg=book['package'][:8]
 file=root/'Baltic-Riberas51-61.pdf'
 file.parent.mkdir(exist_ok=True,parents=True)
 c=Canvas(str(file),pagesize=(ancho,1250),pageCompression=1,invariant=1,lang='es-ES')
 c.setAuthor('Baltic');c.setTitle('Baltic | 61 lugares. Ríos, taludes y cruces')
 white='#F4F2E9';faint='#BBC8BF';mint='#C2DBAE';light='#E3E9DF';gold='#ECCC8F';bg='#122019';line='#425748'
 def block(x,y,w,h,col):
  c.setFillColor(col);c.rect(x,H-y-h,w,h,fill=1,stroke=0)
 def text(x,y,s,f='reg',pts=14,col=white,align='left',limit=932):
  assert size(s,f,pts)<=limit,(s,size(s,f,pts),limit)
  c.setFillColor(col);c.setFont(f,pts)
  (c.drawRightString if align=='right'else c.drawString)(x,H-y,net(s))
 def head(j,h,heading,tag,foot):
  nonlocal H
  H=h;c.setPageSize((ancho,H));block(0,0,ancho,H,bg)
  ident='hoja'+str(j);c.bookmarkPage(ident);c.addOutlineEntry(heading,ident)
  text(34,40,'B A L T I C', 'sem',14,mint)
  text(144,40,'ATLAS DE RIBERAS   /   '+tag,'sem',12,faint)
  text(966,40,f'{j:02}   /   {len(sheets)+2:02}','num',14,gold,'right')
  text(34,84,heading,'ser',31)
  text(966,83,'16 dic 2026','num',14,faint,'right')
  block(34,104,932,1,line);block(34,H-58,932,1,line)
  text(34,H-27,foot,'reg',13,faint,limit=791)
  text(966,H-27,'BALTIC   '+pkg,'num',13,mint,'right')
 def photo(f,x,y):
  p=photos/f['file'];assert sha(p)==f['sha']
  c.drawImage(str(p),x,H-y-254.25,width=452,height=254.25)
 def caption(a,x,y):
  f=a['frames'][0];name=a['title']
  if a['id'].startswith('Z')and not name.startswith('Zhelcha'):name='Zhelcha · '+name
  pts=16
  while size(name,'sem',pts)>339:pts-=.25
  assert pts>=12
  text(x,y,name,'sem',pts,white,limit=339)
  text(x+452,y-1,f['version'],'num',13,gold,'right',100)
  photo(f,x,y+14)
  q=rows(a['note'],'reg',13.5,452)
  assert len(q)<=4,(a['id'],q)
  for n,s in enumerate(q):text(x,y+290+n*17.6,s,'reg',13.5,light,limit=452)
 H=1250
 if not preview:
  head(1,1230,'El doble paso de San Petersburgo','CONDUCCIÓN','El visor interactivo incluye las curvas de las cuatro pasadas y el historial de cada punto.')
  a=sites['TREN']
  side={q['site']:q for q in a['frames']if q.get('otro_angulo')}
  term=a['frames'][0];old_road=next(q for q in a['frames'] if q['site']=='TREN'and not q.get('visita'))
  frames=[('Antes del ajuste',old_road),('Firme revisado',term),('Desde el norte',side['TDN']),('Desde el sur',side['TDS'])]
  for i,(tag,f) in enumerate(frames):
   x=34+(i%2)*480;y=145+(i//2)*314
   text(x,y,tag,'sem',16);text(x+452,y-1,f['version'],'num',13,gold,'right',100)
   photo(f,x,y+14)
  d=book['conduccion']
  legs=[d['referencia'],*d['casos']]
  rowscar=[('Antes',legs[0]),('Ajustado',legs[1]),('Carril al sur',legs[2]),('Carril al norte',legs[3])]
  text(34,779,'Qué registró el sedán','ser',24)
  text(966,778,'VÍAS SEPARADAS POR 42 M','sem',12,mint,'right')
  block(34,801,932,33,'#263a32')
  def carrow(y,content,hd=False,color=light):
   for j,(xx,s)in enumerate(zip([48,272,474,644,795,949],content)):
    text(xx,y,s,'sem'if hd else ('reg'if j<2 else 'num'),13.4 if hd else 14,mint if hd else color,'left'if j<2 else 'right',193)
  def fn(v,p=2):return f'{float(v):.{p}f}'.replace('.',',')
  carrow(823,['Recorrido','Vía','km/h','Variación, mm','Vertical, m/s²','Balanceo, °/s'],True)
  for col,(caption0,run)in enumerate(rowscar):
   for i,rec in enumerate(sorted(run['pasos'],key=lambda x:x['s'])):
    speed='–'.join(fn(v,1)for v in rec['kmh'])
    y=855+27*(col*2+i)
    carrow(y,[caption0 if not i else '','Sur' if i else 'Norte',speed,fn(rec['plano_mm']),fn(rec['acel_y']),fn(rec['giro_lateral_deg_s'])],False,gold if col==0 else (mint if col==1 else white))
    if i:block(34,y+8,932,.65,line)
  paragraphs=['Cada medición abarca los 15 m anteriores y posteriores al eje de la vía. La variación mide cuánto sube y baja la carrocería respecto al plano de las cuatro ruedas, en el centro del coche. Las dos últimas columnas dan los picos en valor absoluto.', 'Las dos primeras pasadas siguen el mismo recorrido y las mismas órdenes. Las otras dos usan su carril derecho. La lectura del servidor no reproduce lo que se siente desde la cámara del conductor.']
  for j,para in enumerate(paragraphs):
   for n,s in enumerate(rows(para,'reg',14,918)):
    assert n<2
    text(34,1081+j*44+n*18,s,'reg',14,faint)
  c.showPage()
  head(2,1118,'El cauce del 25b y el Tigoda','COMPARACIÓN','Las imágenes proceden del cliente de DayZ. Entre visitas pueden cambiar la luz y el ángulo.')
  for j,key in enumerate(['GIRO25','T102']):
   a=sites[key];ytop=151+j*459
   text(34,ytop,a['title'],'ser',22)
   for b,x in enumerate((34,514)):
    f=next(q for q in a['frames']if not q.get('visita'))if not b else a['frames'][0]
    text(x,ytop+32,'ANTES'if not b else 'AHORA','sem',12,gold if not b else mint)
    text(x+452,ytop+32,f['version'],'num',13,faint,'right')
    photo(f,x,ytop+44)
   for n,s in enumerate(rows(a['note'],'reg',16,920)):
    assert n<4
    text(34,ytop+331+n*22,s,'reg',16,light,limit=920)
   if not j:block(34,ytop+408,932,1,line)
  c.showPage()
 for j,(heading,keys) in enumerate(sheets):
  ids=keys.split();n=math.ceil(len(ids)/2)
  fresh=all(sites[k]['current']for k in ids) and not preview
  tag='REVISIÓN' if fresh else 'VISITA ANTERIOR'
  foot='El código de ocho caracteres identifica la versión del mapa de cada fotografía.' if fresh else 'Última foto disponible del lugar. Estas vistas pertenecen al archivo de versiones anteriores.'
  if ids[0]in claves:tag='OTROS ÁNGULOS'
  head(j+3,138+380*n+55,heading,tag,foot)
  for b,k in enumerate(ids):
   a=sites[k];x=34+(b%2)*480;y=143+(b//2)*380
   if fresh:assert bool(a['current'])
   caption(a,x,y)
  if len(ids)%2:
   x=514;y=143+(n-1)*380
   block(x,y+14,452,254.25,'#1E3026')
   if ids[0]=='OT':
    text(x+23,y+65,'LA CONFLUENCIA','sem',12,gold)
    text(x+23,y+124,'El agua entre las cañas','ser',24,mint)
    for k0,ln in enumerate(rows('La orilla sur oculta el segundo brazo. Desde el interior del giro se ve cómo enlaza el agua con el otro cauce.','reg',16.5,396)):
     text(x+23,y+165+23*k0,ln,'reg',16.5,light)
    c.showPage()
    continue
   text(x+23,y+65,'LECTURA DEL CAUCE','sem',12,gold)
   for ix,(p,q)in enumerate([('13 m','Tramo junto a la curva'),('8 m','Unión desde el giro')]):
    text(x+23,y+126+ix*60,p,'ser',30,mint)
    text(x+132,y+123+ix*60,q,'reg',17,white)
   text(x+23,y+235,'Las dos distancias indican los huecos originales.','reg',13.5,faint)
  c.showPage()
 c.save()
 reader=PdfReader(file)
 assert len(reader.pages)==len(sheets)+2*int(not preview)
 logs=[]
 for j,(heading,keys)in enumerate(sheets):
  page=reader.pages[j+2*int(not preview)];s=page.extract_text()
  assert heading in s
  for k in keys.split():
   a=sites[k];assert a['frames'][0]['version']in s and net(a['title'])in s,(k,s[:90])
  assert len(page['/Resources']['/XObject'])==len(keys.split())
  logs.append(dict(encabezado=heading,ids=keys.split(),caracteres=len(s),objetos=len(page['/Resources']['/XObject'])))
 if not preview:assert all(len(reader.pages[i]['/Resources']['/XObject'])==4 for i in (0,1))
 d=D/'tmp/pdfs'/root.parent.name;d.mkdir(parents=True,exist_ok=True)
 exe=Path(r'X:/BALTIC_WORKSPACE\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe')
 sp.run([str(exe),'-png','-scale-to','720',str(file),str(d/'hoja')],check=True,timeout=140,creationflags=sp.CREATE_NO_WINDOW)
 assert all((d/('hoja-%02d.png'%i)).is_file()for i in range(1,len(reader.pages)+1))
 put(root/'control-pdf.json',enc(dict(archivo=sha(file),paginas=len(reader.pages),album=logs)))
 print(file.stat().st_size,len(reader.pages),'páginas',sum(q['objetos']for q in logs),'vistas en las fichas',d)
if __name__=='__main__':
 arg=sys.argv[1]
 crear(D/arg/'entrega',arg=='previa')
