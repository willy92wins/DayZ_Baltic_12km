"""Plano de trabajo de las dos fachadas con la colisión medida y la flora vigente."""
import plaza as b
from pasos_k import *
from PIL import Image,ImageDraw,ImageFont
from pisos_k import senda
from borde_calle_k import cotas
from solar_k import altura_k
from plaza import EV,T,CALLE
def arbustos():
 cambio={o['id']:np.array(o['nuevo'])for o in read(E/'verde.json')['cambios']}
 return [(o['id'],cambio.get(o['id'],o['raiz']),o['radio'],o['nombre'].split('/')[-1])for o in recorte()if o['flora']]
def localiza(k,g):
 a=sh.get_coordinates(g); p=taller(k,a)
 return sh.set_coordinates(g,p)
def plano(k,obra=None,alias='inicio'):
 a,b0,c,d=(-24,-24,24,16)if k=='K01' else (-31,-14,31,22)
 esc=27 if k=='K01'else 24
 w,h=(c-a)*esc+56,(d-b0)*esc+54
 pic=Image.new('RGB',(w,h),(229,229,212))
 dib=ImageDraw.Draw(pic,'RGBA')
 font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',13)
 def xy(x,y):return round((x-a)*esc)+29,round((d-y)*esc)+24
 def pt(q):return [xy(*u[:2])for u in q]
 def pol(g,tinta,cnt=None):
  for o in sh.get_parts(g):
   if not o.is_empty and o.geom_type=='Polygon':dib.polygon(pt(o.exterior.coords),fill=tinta,outline=cnt)
 def txt(x,y,s,ink='#2e3031'):dib.text(xy(x,y),str(s),anchor='mm',font=font,fill=ink)
 zona=sh.box(a,b0,c,d)
 data=read(E/'obra.json')
 for o in data['plan']:
  g=localiza(k,sh.from_wkb(o['vis']))
  if not g.intersects(zona):continue
  p=taller(k,o['centro']);u,v=p.round(2)
  print(k,o['ref'],o['modelo'],*p.round(2),'bounds',np.round(g.bounds,2),'puerta',[taller(k,r[0]).round(2).tolist()for r in o['portal']])
  pol(g,'#bb966a','#806339')
  txt(*p,o['ref'],'#402617')
  for u in o['portal']:txt(*taller(k,u[0]),'•')
 for uid,raiz,rd,nom in arbustos():
  p=taller(k,raiz)
  if not zona.contains(sh.Point(p)):continue
  pol(sh.Point(p).buffer(max(.46,rd)),'#a4b487','#5b6d53')
  pol(sh.Point(p).buffer(.121),'#3b5f25')
 for n in ('pavement','rail'):
  pol(localiza(k,huella(n)).intersection(zona),'#85817b')
 if obra is None:obra=CALLE
 D,W=pistas(obra)
 for name,q in W.items():
  g=localiza(k,unir(q)).intersection(zona)
  pol(g,'#93938c'if name.startswith('19')else'#cecdbe','#686d70')
  if name.startswith('19399463'):print('andén',k,g.bounds)
 for name,q in D.items():
  if name.startswith('19'):continue
  local=taller(k,q[:,:,:2])
  z=q[:,:,2]-cota(q[:,:,:2])
  if k=='K02':z=q[:,:,2]-POSE[k][2]
  maxz=z.max(1);minz=z.min(1)
  g=unir(local[(maxz>.229)&(minz<2.8)&(np.max(abs(local),axis=(1,2))<35.)])
  pol(g,'#5d5056'if name.startswith(('K01','K02'))else'#ac5536')
 for name,p in RUT[k].items():dib.line(pt(p),fill='#247884',width=3)
 if k=='K01':
  print('calzada',cotas(1).round(3).tolist(),cotas(-1).round(3).tolist())
  dib.line(pt([[-8.75,-17.65],[-8.75,-8.56],[-1.88,-8.56],[0,-7.75],[0,-5.7]]),fill='#247884',width=3)
 for u,v in [(taller(k,senda()),1.75)]+[(r,m)for r,m in ramales()['K03'if k=='K01'else'K04']]:
  dib.line(pt(u),fill=(160,106,65,41),width=int(2*esc*v))
  dib.line(pt(u),fill=(150,95,32,220),width=2)
 for x in range(a,c+1):
  dib.line([xy(x,b0),xy(x,d)],fill=(53,46,87,56 if x%2==0 else 20))
  if x%2==0:txt(x,d+.48,x);txt(x,b0-.48,x)
 for y in range(b0,d+1):
  dib.line([xy(a,y),xy(c,y)],fill=(53,46,87,56 if y%2==0 else 20))
  if y%2==0:txt(a-.54,y,y);txt(c+.54,y,y)
 pic.save(EV/(k+'-'+alias+'.png'))
 for y in range(b0+2,d,3):
  v=np.stack([np.arange(-20,21,4),np.full(11,y)],1)
  print('cota',k,y,altura_k(k,v).round(2))
if __name__=='__main__':
 for k in KM:plano(k,*([T/sys.argv[1],sys.argv[1]]if len(sys.argv)>1 else[]))
