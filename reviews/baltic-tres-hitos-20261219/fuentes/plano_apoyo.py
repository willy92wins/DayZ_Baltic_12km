"""Planta local a partir de las matrices del WRP y las caras del ODOL."""
from parcelario import *
COLORS={'arbol':'#3e7035','mata':'#719953','leña':'#9b7955','calle':'#565867','cerca':'#8c5441','bomba':'#137cbb','anexo':'#9b624c','negocio':'#a35333','taller':'#854551','vivienda':'#754136','servicio':'#a63c3c','detalle':'#675438','luz':'#192e8a','carga':'#cf793a','agua':'#739ab3','barca':'#434e7b','hito':'#076358'}
def planta(k,p,obs=None,ter=None,tam=53,delta=(0,0),annot=True,rej=10,withid=False,mascara=None):
 if obs is None:obs=calles(k)
 cc=centro(k)+np.array(delta);sc=504/tam;u=1008
 foot=sh.box(*(cc-tam),*(cc+tam))
 grid=np.arange(u)/sc-tam
 y=cc[1]-grid;x=grid+cc[0]
 if ter is None:ter=suelo()
 h=coords(ter,np.stack(np.meshgrid(x,y),axis=-1))
 delta=h-LOTES[k]['y']
 # Hipsometría con curvas cada 0.25 m. Nivel de referencia en amarillo claro.
 ar=np.array([241.,236.,195.])+np.array([10.,-18.,-22.])*np.maximum(delta,0)[:,:,None].clip(0,4)
 ar+=np.array([-26.,-14.,-10.])*np.maximum(-delta,0)[:,:,None].clip(0,5)
 ar[h<1.6]=[115,180,180];ar[h<.08]=[84,146,180]
 cont=np.floor(h*4)
 ar[1:,1:]-=np.where((cont[1:,1:]!=cont[:-1,1:])|(cont[1:,1:]!=cont[1:,:-1]),23,0)[...,None]
 im=Image.fromarray(np.uint8(np.clip(ar,0,255)));d=ImageDraw.Draw(im,'RGBA')
 zfont=ImageFont.truetype('C:/Windows/Fonts/consolab.ttf',13);sfont=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',11)
 def to(a):return tuple((np.asarray(a)[:2]-cc)*[sc,-sc]+504)
 def line(q,b,w=2,fill=None):
  if q.is_empty:return
  if q.geom_type=='Polygon':
   if fill:d.polygon(list(map(to,q.exterior.coords)),fill)
   if b:d.line(list(map(to,q.exterior.coords)),fill=b,width=w)
  elif hasattr(q,'geoms'):
   for g in q.geoms:line(g,b,w,fill)
  else:d.line(list(map(to,q.coords)),fill=b,width=w)
 for j in np.arange(int((cc[0]-tam)//rej)*rej,cc[0]+tam,rej):
  a,b=to([j,cc[1]]);d.line((a,0,a,u),'#20172a5f');d.text((a+2,1),str(j),'black',font=zfont)
 for j in np.arange(int((cc[1]-tam)//rej)*rej,cc[1]+tam,rej):
  a,b=to([cc[0],j]);d.line((0,b,u,b),'#20172a5f');d.text((1,b+1),str(j),'black',font=zfont)
 if mascara is not None:line(mascara,'#036099',1,'#2cbcf450')
 for q in sorted(obs.values(),key=lambda x:0 if x['tipo']in TIPOS else 1):
  typ=q['tipo'];c=COLORS.get(typ,'#703279')
  if not q['vis'].intersects(foot):continue
  if typ in TIPOS:line(q['vis'],c+'90',1,c+'48')
  else:line(q['vis'],c,1,c+'64')
  if typ!='calle':line(q['geo'],c,1,c+'a0')
 if k=='U02':line(patio(),'#0479ab',2,'#0479ab66')
 for q in obs.values():
  typ=q['tipo']
  if not q['vis'].intersects(foot):continue
  if (typ in TIPOS and not withid)or typ in ('agua','calle')or not annot:continue
  s=q['ref'];cx,cy=to(sh.get_coordinates(q['vis'].centroid)[0])
  fg='#894328' if typ in TIPOS else '#1a1e2a'
  d.text((cx,cy),s,fg,anchor='mm',font=sfont if typ in ('cerca','detalle')+TIPOS else zfont,stroke_width=1,stroke_fill='#ffffffd0')
 if k not in obs:line(sh.Polygon(LOTES[k]['esquinas']),'#cc143a',3)
 for j in np.arange(np.round((cc[0]-tam)/6)*6,cc[0]+tam,6):
  for b in np.arange(np.round((cc[1]-tam)/6)*6,cc[1]+tam,6):
   a=to([j,b])
   if min(a)<16 or not annot:continue
   v=coords(ter,[j,b]);d.text(a,'%.2f'%v,'#2f261bac',font=sfont,stroke_width=0,anchor='mm')
 d.text((18,u-27),k+'   N ↑',font=zfont,fill='black',stroke_width=2,stroke_fill='white')
 p.parent.mkdir(parents=True,exist_ok=True)
 im.save(p)
if __name__=='__main__':
 for k in IDS:planta(k,Z/(k+'.png'))
