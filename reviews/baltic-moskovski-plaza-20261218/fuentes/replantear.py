"""Visor ortográfico de obra. Muestrea la proyección UV de cada paño y dibuja su contexto WRP."""
from parque import *
from motivos import *
def dibujar(root,path,vista=(-35.,-26.,22.5,13.),px=27,con=True):
 x0,y0,x1,y1=vista
 w=int((x1-x0)*px);h=int((y1-y0)*px)
 def pt(p):
  return (round((p[0]-x0)*px),round((y1-p[1])*px))
 fondo=Image.new('RGB',(w,h),(134,133,100))
 p=ImageDraw.Draw(fondo)
 def pol(g,t,e=None,a=1):
  for u in sh.get_parts(g):
   if u.geom_type!='Polygon' or u.area<.001:continue
   p.polygon([pt(v) for v in u.exterior.coords],fill=t,outline=e,width=a)
 datos=inventario()
 for i,u in datos.items():
  g=u['geo'];k=u['tipo']
  if k in ('calle','acera','vias'):pol(u['vis'],'#57544a'if k=='calle'else'#a39279','#69604e')
  if k in ('tapia','casa','mueble','farola'):pol(g,'#674137','#4b3935')
 p.rectangle([pt((-18.5,6.50)),pt((18.5,-5.87))],'#c4ab80','#765743',3)
 p.rectangle([pt((-8.99,-5.87)),pt((8.99,-8.948))],'#b2aea0','#786950')
 p.rectangle([pt((-20.76,6.38)),pt((-18.5,3.2))],'#b1aa9e','#786950')
 t=np.array(Image.open(root/'texturas/lonja_co.png'))
 F=np.array(fondo)
 ii,jj=np.meshgrid(np.arange(w),np.arange(h))
 xx=x0+(ii+.5)/px;yy=y1-(jj+.5)/px
 for k in RECORTES:
  pts,fs,bd,g=panel(k)
  use=sh.intersects_xy(g,xx,yy)
  u,v=papelUV(k,xx[use],yy[use])
  F[use]=t[v.astype(int),u.astype(int)]
 fondo=Image.fromarray(F)
 p=ImageDraw.Draw(fondo)
 if con:
  for x,y,r,b,ang in [ABEDUL,JARDIN]:pol(oval(x,y,r,b,ang),'#565634','#b4a58c',max(2,round(px*.205)))
  for v in ESPERA:pol(banco_geom(v,.99,.29),'#8e623f','#412d24')
  for v in LUZ:pol(sh.Point(v[:2]).buffer(.206),'#2d3634')
  for v in URNAS:pol(sh.Point(v[:2]).buffer(.209),'#284239')
  pol(banco_geom(CARRO,1.08,.43),'#7a5237','#37271e')
  pol(banco_geom(TABLA,.704,.092),'#3c392e')
  pol(banco_geom(BUZON,.29,.17),'#1c344f')
  if px<40:
   for q in datos.values():
    if q['tipo'] not in ('arbol','mata'):continue
    pol(q['geo'],'#4c6235');pol(q['vis'],None,'#5e723e',2)
   for q in plantas():
    pol(q['visual'],None,'#394e28',2)
    pol(q['contacto'],'#3d5429','#344328')
   d=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',21)
   def tag(x,y,t,col='#2c2d26'):p.text(pt((x,y)),t,font=d,anchor='mm',fill=col,stroke_width=1,stroke_fill='#e4d7b8')
   tag(0,.3,'MOSKOVSKI    /    M01')
   tag(-31.0,-4.8,'VIVIENDAS')
   tag(-32.8,-18.96,'QUIOSCO')
   tag(-4.,-25.3,'ANDÉN')
   p.line((pt((-16.,3.)),pt((-11.,3.))),'#494136',5)
   for x in (-16,-11):p.line((pt((x,3.2)),pt((x,2.8))),'#494136',3)
   tag(-13.5,3.76,'5 m')
 fondo.save(path,quality=95,subsampling=0)
if __name__=='__main__':
 root=Z/sys.argv[1]
 dibujar(root,root/'planta.jpg')
 dibujar(root,root/'centro.jpg',(-9.4,-15.31,4.19,-6.451),105,False)
 dibujar(root,root/'calle.jpg',(-25.65,-7.95,-15.70,2.62),90,False)
