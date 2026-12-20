from atlas import *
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
 ('Grava y taludes','VR1 VR2 LAGE MSH'),
 ('Meandros y pasos','CHN CHS ORET OREV LAGN TPUENTE'),
 ('El Zhelcha y la salida al lago','ZALTO ZPUNTA ZLADO ZGIRO ZCURVA ZLAGO'),
 ('El exterior de la curva del Tigoda','TIGX T105 T106 T106B T107N T104'),
 ('Cauces bajos y rápidos','T101 T102 OR113 ORE1 ORER SISTA'),
 ('Lyuta y Orédezh','LY1 LY2 LY3 ORE2 ORE3 ORE4'),
 ('Pliussa y lagos del sudeste','PLX205 PLCURVA KUREYA GIRO25 LECHO25 LAGOSE'),
 ('Lemovzha y Saba','LEMO LEMO2 HORMIGON SABA SABAN SABAE'),
 ('Afluentes y accesos','SUYDA VRUDA CHIOR MGAS MGA MG31'),
 ('Las uniones del Tosna','TOSX TOS1 TOS2 TOS3 A120'),
 ('Calzadas y ferrocarril','COMUNA TREN O33 KING')]
def crear(root,preview=False):
 if preview:
  photos=old;book=read(old/'indice.json')
 else:
  photos=root/'Baltic-Vruda-Fotos';book=read(photos/'indice.json')
 sites={a['id']:a for a in book['items']}
 assert sorted(k for title,keys in sheets for k in keys.split())==sorted(sites)
 pkg=book['package'][:8]
 file=root/'Baltic-Vruda-61.pdf'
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
  text(966,40,f'{j:02}   /   12','num',14,gold,'right')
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
  head(1,1118,'Vruda · Dos orillas, antes y después','COMPARACIÓN','Las imágenes proceden del cliente de DayZ. Entre visitas pueden cambiar la luz y el ángulo.')
  for j,key in enumerate(['VR1','VR2']):
   a=sites[key];ytop=151+j*459
   text(34,ytop,a['title'],'ser',22)
   for b,x in enumerate((34,514)):
    f=a['frames'][1-b]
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
  fresh=j<2 and not preview
  tag='NUEVA VISITA' if fresh else 'ARCHIVO'
  foot='El código de ocho caracteres identifica la versión del mapa de cada fotografía.' if fresh else 'Última foto disponible del lugar. Estas vistas pertenecen al archivo de versiones anteriores.'
  head(j+2,138+380*n+55,heading,tag,foot)
  for b,k in enumerate(ids):
   a=sites[k];x=34+(b%2)*480;y=143+(b//2)*380
   if not preview:assert bool(a['current'])==fresh
   caption(a,x,y)
  if len(ids)%2:
   x=514;y=143+(n-1)*380
   block(x,y+14,452,254.25,'#1E3026')
   text(x+23,y+65,'LECTURA DEL CAUCE','sem',12,gold)
   for ix,(p,q)in enumerate([('13 m','Tramo junto a la curva'),('8 m','Unión desde el giro')]):
    text(x+23,y+126+ix*60,p,'ser',30,mint)
    text(x+132,y+123+ix*60,q,'reg',17,white)
   text(x+23,y+235,'Las dos distancias indican los huecos originales.','reg',13.5,faint)
  c.showPage()
 c.save()
 reader=PdfReader(file)
 assert len(reader.pages)==len(sheets)+int(not preview)
 logs=[]
 for j,(heading,keys)in enumerate(sheets):
  page=reader.pages[j+int(not preview)];s=page.extract_text()
  assert heading in s
  for k in keys.split():
   a=sites[k];assert a['frames'][0]['version']in s and net(a['title'])in s,(k,s[:90])
  assert len(page['/Resources']['/XObject'])==len(keys.split())
  logs.append(dict(encabezado=heading,ids=keys.split(),caracteres=len(s),objetos=len(page['/Resources']['/XObject'])))
 if not preview:assert len(reader.pages[0]['/Resources']['/XObject'])==4
 d=D/'tmp/pdfs'/root.parent.name;d.mkdir(parents=True,exist_ok=True)
 exe=Path(r'X:/BALTIC_WORKSPACE\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe')
 sp.run([str(exe),'-png','-scale-to','720',str(file),str(d/'hoja')],check=True,timeout=140,creationflags=sp.CREATE_NO_WINDOW)
 assert all((d/('hoja-%02d.png'%i)).is_file()for i in range(1,len(reader.pages)+1))
 put(root/'control-pdf.json',enc(dict(archivo=sha(file),paginas=len(reader.pages),album=logs)))
 print(file.stat().st_size,len(reader.pages),'páginas',sum(q['objetos']for q in logs),'puntos',d)
if __name__=='__main__':
 arg=sys.argv[1]
 crear(D/arg/'entrega',arg=='previa')
