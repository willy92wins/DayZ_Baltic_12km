"""Croquis técnico en el marco local, para la colocación y diagnóstico de intersecciones."""
from solar_base import *
def lamina(k,archivo,union=None,elementos=None):
 from PIL import Image,ImageDraw,ImageFont
 a,b,c,d={'B01':(-29,-33,27,21),'U01':(-37,-24,36,22),'U02':(-34,-37,32,17)}[k]
 s=17 if k=='B01'else 15
 im=Image.new('RGB',(s*(c-a)+1,s*(d-b)+1),'#eee6d4');pen=ImageDraw.Draw(im,'RGBA')
 fuente=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',11)
 def at(x,z):return int(round(s*(x-a))),int(round(s*(d-z)))
 def shp(g,col,ol=None,w=1):
  if g.is_empty:return
  if hasattr(g,'geoms'):
   for u in g.geoms:shp(u,col,ol,w)
  elif g.geom_type=='Polygon':
   li=[at(*t)for t in g.exterior.coords]
   pen.polygon(li,col,ol,width=w)
  elif g.geom_type=='LineString':pen.line([at(*t)for t in g.coords],col,w)
 def txt(p,x,col='#111625'):pen.text(at(*p),str(x),fill=col,font=fuente,anchor='mm')
 def label(g,x,col='#111625'):txt(g.centroid.coords[0],x,col)
 rect=sh.box(a,b,c,d)
 if k=='U02':shp(convertir(k,patio()),'#e7a477','#b56734')
 for key,i in vecinos(k).items():
  t=i['tipo'];g=i['vis']
  if not rect.intersects(g):continue
  if t in TIPOS:shp(g,(34,113,35,48));shp(i['paso'],(25,92,28,165))
  elif t=='agua':shp(g,(75,149,191,73))
  elif t=='calle':shp(g,'#c7b790','#938f70')
  else:
   shp(g,'#a4a8b8'if t!='hito'else'#7089a3','#3c4248')
   if t=='hito':shp(i['paso'],'#466076')
   elif t!='cerca':label(g,key)
 for i in range(a,c+1):
  pen.line([at(i,b),at(i,d)],(1,1,1,58 if i%5==0 else 17))
  if i%5==0:
   for j in (d-1,b+1):txt((i,j),i)
 for j in range(b,d+1):
  pen.line([at(a,j),at(c,j)],(1,1,1,58 if j%5==0 else 17))
  if j%5==0:
   for i in (a+1,c-1):txt((i,j),j)
 if union is not None:shp(union,(225,165,33,115),'#a94320')
 for n,l in rutas(k).items():
  shp(l.buffer(datos(k)['rutas'][n]['r']),(50,166,98,62))
  shp(l,'#037846',2)
 for n,p in datos(k)['cam'].items():
  x,y=at(*p['p'])
  pen.ellipse((x-5,y-5,x+5,y+5),'#d35443');txt(np.array(p['p'])+[.8,.4],n,'#93242b')
 for n,b in ENTRADAS[k].items():
  m=sh.LineString(np.array(b).reshape(2,2))
  shp(m,'#f9a012',4);label(m,n,'#711920')
 if elementos is not None:
  for key,f in elementos:shp(f,'#c46349','#752f22');label(f,key)
 im.save(archivo)
if __name__=='__main__':
 for k in IDS:lamina(k,Z/'lugar'/(k+'.png'))
