from bosque16 import *
from andenes16 import vruda,prensa,gdov,boyas
def novgorod(m):
 i=m.lod
 # Muestra de dovelas y cimbra de carpintería apartadas del futuro campanario.
 f=arranque(m,'Cimbra y prueba de dovelas',4.831,2.214,-24.)
 for s in (-1,1):
  x=1.166*s
  f.box(x-.312,x+.321,-.416,.418,-.432,.328,'muelleK','concrete',True)
  f.box(x-.26,x+.256,-.362,.376,.326,1.426,'rojo','concrete',True)
  f.box(x-.298,x+.293,-.405,.39,1.415,1.586,'sillarK','concrete',True)
  if i<=2:
   f.box(x-.333,x+.332,-.442,.449,.294,.405,'sillarK',None,True)
   f.box(x-.331,x+.327,-.418,.405,1.371,1.459,'molduraK',None,True)
   f.panel(x-.252,x+.243,.406,1.144,-.366,'salitre'if s>0 else'humedad')
   for k in range(3):
    y=.637+.223*k
    if k==1 and s>0:continue
    f.box(x-.22,x-.07,-.383,-.361,y,y+.081,'cal')
 for j in range(15):
  a=j*pi/15+.003;b=(j+1)*pi/15-.003
  def curva(t,r):return (r*cos(t),1.586+r*sin(t))
  if j not in (4,5,6,9,10):
   d=.387-.01962*cos(7*j);k=1.468-.022*sin(j*12.61)
   f.section([curva(a,.924),curva(a,k),curva(b,k),curva(b,.924)],-d,d,'sillarK'if j%3 else 'muelleK','concrete',True)
   if i<=2:
    f.section([curva(a,.968),curva(a,1.043),curva(b,1.043),curva(b,.968)],-d-.043,-d+.029,'molduraK')
  for lado in (-1,1):
   if i>=4 and lado==1:continue
   f.section([curva(a,.806),curva(a,.923),curva(b,.923),curva(b,.806)],.26*lado-.048,.26*lado+.049,'colaK','wood'if i==1 else None,True)
  if i<=2:
   x,h=curva((a+b)*.5,.852);f.box(x-.039,x+.04,-.362,.358,h-.035,h+.037,'maderaK')
 for s in (-1,1):
  x=s*.743
  f.box(x-.062,x+.062,-.14,.135,-.291,1.957,'maderaK','wood',True)
  f.beam((x,0,1.603),(.198*s,0,2.419),.091,.092,'colaK',phys='wood',shade=True)
  if i<4:
   f.box(x-.115,x+.129,-.288,.265,-.164,.164,'colaK')
   for j in (.355,1.449):f.box(x-.071,x+.068,-.151,.146,j,j+.075,'cobreK')
   if i==1:perno(f,x,-.147,1.493,.026)
 f.box(-.782,.782,-.098,.097,2.231,2.351,'maderaK','wood',True)
 # Cada bloque se ha preparado a otra profundidad, aún sin levantar.
 for j,(x,z,g,w,h)in enumerate([(-2.163,.495,12,.667,.391),(-2.28,1.533,7,.848,.714),(-1.039,1.886,-7,.951,.511),(4.628,-.565,-11,1.112,.551),(5.56,-.876,11,.593,.34)]):
  f=arranque(m,'Dovelas almacenadas',x,z,g)
  f.box(-w/2,w/2,-.326,.332,-.232,h,'sillarK','concrete',True)
  if i<4:
   f.box(-w*.461,w*.451,-.286,.262,h,h+.101,'cal',None,True)
   if i<=2:
    f.box(-w*.449,w*.439,-.331,-.288,h-.012,h+.043,'molduraK')
    for s in (-1,1):f.box(s*.244*w-.031,s*.244*w+.031,-.331,-.29,h-.114,h+.033,'colaK')
    if not j%2:f.panel(-w*.475,w*.47,.041,h-.016,-.331,'desconchon')
 if i<3:
  f=arranque(m,'Escuadra y puntero',-2.28,1.533,7)
  f.box(-.301,.281,-.113,-.069,.815,.834,'aceroK')
  f.box(-.311,-.269,-.109,.203,.815,.834,'aceroK')
  f.tube((-.191,.073,.828),(.223,.143,.828),.013,'hierroK',7)
 grava(m,[(-2.094,-.046,.344,5),(-1.675,1.301,.366,4),(3.784,-.794,.492,8),(3.893,1.64,.327,7),(5.66,.497,.464,6)])
FUNCIONES=[vruda,prensa,gdov,boyas,mga,cine_verano,dachas,temporal,playa,tosno,juegos,mina,humedal,resinero,saba,novgorod]
PIEZAS={f'E{i:02d}':f'ent_{i:02d}_'+func.__name__ for i,func in enumerate(FUNCIONES,1)}
if __name__=='__main__':
 from control16 import validar
 for i in [int(a)for a in sys.argv[1:]]or [16]:validar(i,FUNCIONES[i-1])
