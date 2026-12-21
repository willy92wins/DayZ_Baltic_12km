"""Plantas de trabajo sobre la máscara de apoyos y las caras del mundo existente. Un recuadro son 20 m."""
from area_n import *
from PIL import Image,ImageDraw,ImageFont
import itertools
def fuente_plano(sz):
 return ImageFont.truetype('C:/Windows/Fonts/arial.ttf',sz)
def dibujo(k,side=540,ran=120,c=None,altas=None):
 s=c.s if c else Solar(k)
 h=side//2;render=side-32;scale=render/(ran*2)
 def xy(p):
  return (h+scale*(p[0]-s.p[0]),h-scale*(p[1]-s.p[1]))
 def coords(p):return [xy(z)for z in p]
 # La banda rojiza indica que un edificio exigiría un cambio de alineación o de tamaño.
 a=np.arange(side);p=s.p+np.stack(np.meshgrid((a-h)/scale,(h-a)/scale),axis=-1)
 y=elev(p);d=np.hypot(*np.gradient(y))*scale
 shade=np.clip(y*3.-50*abs(d),-25,24)[...,None]
 fondo=np.clip([240,238,216]+shade,0,255).astype('B')
 fondo[d>.043]=[236,202,162];fondo[d>.095]=[213,152,134];fondo[d>.19]=[179,99,102]
 fondo[y<1.24]=[133,188,207];fondo[calidad(p)!=0]=[164,180,185]
 im=Image.fromarray(fondo)
 draw=ImageDraw.Draw(im);font=fuente_plano(12)
 def geom(g,col,borde=None):
  if g.is_empty:return
  if g.geom_type=='Polygon':
   draw.polygon(coords(g.exterior.coords),fill=col,outline=borde)
  elif g.geom_type in ('MultiPolygon','GeometryCollection'):
   for sub in g.geoms:geom(sub,col,borde)
  elif g.geom_type=='LineString':draw.line(coords(g.coords),fill=col,width=1)
 for z,tip,r in zip(s.xz,s.tip,s.rad):
  if np.max(abs(z-s.p))<=ran:
   x,y=xy(z);a=min(3.1,r[2])*scale*.65
   draw.ellipse((x-a,y-a,x+a,y+a),fill='#a2bb91'if tip in ('conifera','frondosa')else '#becfad')
 for t,g in s.vias:
  if t not in ('playa','llegadas'):geom(g.buffer(RETIRO[t]),'#d5c5a6' if t!='tren'else'#dfb7c8')
 for j,(t,g)in s.fijos.items():
  geom(g,{'ribera':'#4799bf','calzada':'#826e5f','ferro':'#442841','fijo':'#43392f','verde':'#547243'}[t])
 for t,g in s.vias:
  draw.line(coords(g.coords),fill={'carreteras':'#bb5a15','principales':'#672700','tren':'#cb4881','caminos':'#37901d','pistas':'#836a2f','playa':'#0076a1','llegadas':'#968903'}[t],width=2)
 for d in previas(k):draw.line(coords(d['acceso']),fill='#ffb109',width=3)
 if c:
  for t,w,g in c.ejes:geom(g.buffer(w),'#f1bc72');draw.line(coords(g.coords),fill='#b35010')
  for g in c.plazas:geom(g,'#f1bc72')
  if c.r:
   geom(c.r.guarda,'#d7c1ed');geom(c.r.g,'#aa71c7')
  for w,g in c.bocas:geom(g.buffer(w),'#c996b7')
  for d in altas or []:
   if 'raiz'in d:continue
   g=sh.from_wkb(d['casco']);u=d['uso']
   geom(g,{'casa':'#66947e','bloque':'#164b42','tienda':'#aa3f1e','servicio':'#7563ab','taller':'#335d83'}.get(u,'#889926'),'#463824')
   if 'salidas'in d:
    for l in d.get('accesos',[]):
     draw.line(coords(l['p']),fill='#c21428',width=2)
    draw.text(xy(d['p']),d['n'],'#ffffff',font=fuente_plano(11),anchor='mm')
 for t in range(-ran,ran+1,20):
  x=xy(s.p+[t,0])[0]
  if not c:
   col='#674e3c'if t==0 else'#a6a397'
   draw.line((x,15,x,side-15),col,width=1)
   draw.line((15,x,side-15,x),col,width=1)
  draw.text((x,side-8),str(t),'#283342',font=font,anchor='mm')
  draw.text((11,x),str(-t),'#283342',font=font,anchor='mm')
 draw.rectangle((0,0,side,15),fill='#152d37')
 draw.text((18,7),k+'   '+NOMBRES[k]+'    '+str([int(q)for q in s.p])+'    '+str(round(float(elev(s.p)),1))+' m','#fff',font=font,anchor='lm')
 return im
def unir(tags,prefix,caja='bocetos',obj=None):
 d=T/caja;d.mkdir(parents=True,exist_ok=True)
 lado=530;m=2 if len(tags)!=3 else 3
 im=Image.new('RGB',(m*lado,math.ceil(len(tags)/m)*lado),'#dedddd')
 for i,k in enumerate(tags):
  q=dibujo(k,lado,120 if k not in ALDEAS else 60,**(obj(k)if obj else {}))
  im.paste(q,((i%m)*lado,i//m*lado))
 im.save(d/(prefix+'.png'))
if __name__=='__main__':
 for i in sys.argv[1:]:
  grupos=[3,4,2,4,4,4,3,2,4,4,4,2];j=int(i)-1
  unir(list(K)[sum(grupos[:j]):sum(grupos[:j+1])],'area'+i)
  print(i,flush=True)
