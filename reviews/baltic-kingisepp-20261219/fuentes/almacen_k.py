from oficina_k import *
from estiba_k import *
def volumenes(m):
 for j,(x,y,a,num) in enumerate([(-10.74,-2.62,-6,2),(-9.10,-2.72,4,1),(-7.496,-2.927,3,2),
  (8.64,-2.644,177,1),(10.268,-2.711,181,2),(-10.221,2.658,-5,2),
  (10.13,2.768,8,2),(8.365,2.986,1,1),(2.81,3.124,-5,1)]):
  f=m.en('Carga en tránsito',x,y,0,a)
  if m.lod>=4:
   f.box(-.621,.636,-.462,.462,.0,.76*num+.156,'maderaK')
   continue
  palet(f);sombra(f,.0,.0,.005,1.724,1.28)
  for u in range(num):
   p=f.sub(.0,.0,.151+.781*u,radians([2,-3,0,-1][j%4])if u else 0)
   tablones(p,1.102,.806,.747,'mercancia'if j%3 or u else'etiqueta','colaK' if (j+u)%5==0 else'maderaK')
  if m.lod==1 and j in [1,5,7]:
   for i in [-.5,.4]:
    f.box(i-.015,i+.016,-.454,-.436,.12,.171+.781*num,'hierroK')
    f.box(i-.015,i+.016,-.442,.45,.171+.781*num,.183+.781*num,'hierroK')
    f.box(i-.015,i+.016,.44,.459,.12,.171+.781*num,'hierroK')
 if m.lod>=4:return
 f=m.en('Carro para bultos',.191,-2.624,0,171)
 carretilla(f)
 f=m.en('Puesto de pesaje',-3.871,2.841)
 romana(f)
 placa(f,.0,.933,1.903,1.986,.335,'pesaje','colaK',.132)
 for x,y,a,r in [(6.899,-2.884,119,.518),(6.226,2.761,-13,.752),(4.667,3.032,22,.58)]:
  f=m.en('Bobinas y calzos',x,y,0,a)
  bobina(f,r,r>.53)
 if m.lod<=2:
  f=m.en('Banco de herramientas',-10.08,3.58)
  placa(f,.0,.211,2.461,1.174,.62,'sello','verdeK',.091)
  f=m.en('Pared de operaciones',-7.178,3.863)
  placa(f,0,-.116,2.82,3.056,.464,'expedicion','verdeK',.123)
  for u in [-1,1]:
   placa(f,1.355*u,-.051,1.569,.436,.69,'hoja'if u==1 else'libro')
  p=m.en('Reloj del muelle',0,-3.858,0,180)
  disco(p,0,-.326,4.027,.357,'relojK','colaK',21,.339)
  f=m.en('Rincón de bidones',-2.206,-3.232)
  barril(f,'burdeosK');barril(f.sub(.72,.175))
  a=m.en('Expedición en espera',10.08,4.921,0,180)
  tablones(a,1.231,.86,.852)
  tablones(a.sub(1.412,.041,.0,-.044),1.236,.856,.664)
  tablones(a.sub(1.374,.034,.697,-.076),.89,.767,.571)
  papeles(a,2.90,-.31)
def pintura(m):
 f=m.en('Franja de circulación')
 if m.lod>2:return
 for q in (-1,1):
  y=q*1.638
  for x,X in [(-11.831,-6.538),(-3.042,3.038),(6.54,11.816)]:
   if q==1 and x<0:continue
   for j in np.arange(x,X-.65,.894):
    if int(abs(j)*41)%11==0:continue
    m.face(f.p([[j,y-.039,.004],[j+.727,y-.039,.004],[j+.727,y+.039,.004],[j,y+.039,.004]]),'senialK',UP)
  for x in [-4.8,4.8]:f.box(x+q*1.692-.035,x+q*1.692+.035,-3.821,-1.712,.003,.008,'senialK')
  if m.lod==1:
   for j in range(3):
    a=f.sub(q*(7.93-3*j),q*.983,.005,j*13.97)
    m.face(a.p([[-.76,-.38,0],[.76,-.38,0],[.76,.38,0],[-.76,.38,0]]),'rotoK',UP)
   a=f.sub(q*6.418,.0,.007,0. if q>0 else pi)
   m.face(a.p([[-.672,-.553,0],[.672,-.553,0],[.672,.553,0],[-.672,.553,0]]),'flecha',UP)
 papeles(f,2.648,1.438,5)
 papeles(f,-8.628,1.835,3)
 for sg in (-1,1):
  f=m.en('Bancos fluorescentes')
  f.box(-11.74,11.74,sg*1.876-.035,sg*1.876+.036,4.147,4.212,'hierroK')
  for x in (-9.257,-4.862,.16,4.755,9.49):
   if sg==1 and x< -9.:continue
   foco(f,x,1.876*sg,3.734,1.79)
def almacen(m):
 anexo(m)
 volumenes(m)
 pintura(m)
 gancho(m.en('Monorraíl y polipasto'))
