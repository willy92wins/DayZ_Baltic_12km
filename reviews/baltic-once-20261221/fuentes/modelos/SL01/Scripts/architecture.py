"""Slantsy shift bathhouse; metres with Blender Z up."""
from formas import *

survey=json.loads((R/'Scripts/Cotas.json').read_text(encoding='utf-8-sig'))
# Each ramp is 3 lateral guides x 8 longitudinal stations.
for start in (0,24):
    grid=survey['vertices'][start:start+24]
    for i in range(2):
        for j in range(7):
            a,b,c,d=[grid[t] for t in (i*8+j,(i+1)*8+j,(i+1)*8+j+1,i*8+j+1)]
            if a[2]>d[2]:a,b,c,d=d,c,b,a
            pts=[(x,y,h) for x,h,y in (a,b,c,d)]
            item('Umbral','cement',[(x,y,-.55) for x,y,z in pts]+pts,solid=True,road=True)
for x1,x2,y1,y2 in [(-9.72,9.72,-2.5,3.45),(-9.72,-5.25,-5.55,-2.5),(-2.75,9.72,-5.55,-2.5),(-9.72,4,3.45,5.55),(6,9.72,3.45,5.55)]:
    prism('Solera continua','ceramic',x1,y1,x2,y2,-.55,0,solid=True,road=True)
F=-5.4;B=5.4
def skin(label,axis,f,a,b,gaps,inside):
    wall(label,axis,f,a,b,-.55,4.0,gaps,'brick',.28)
    for za,zb,mat in [(.02,1.64,'tiles'),(1.64,4,'lime')]:
        cut=[(s,e,max(za,lo),min(zb,hi)) for s,e,lo,hi in gaps if hi>za and lo<zb]
        wall(label+' · acabado',axis,f+inside*.149,a,b,za,zb,cut,mat,.012)
    for a,b,lo,hi in gaps:
        if lo>0:window(label,axis,f,a,b,lo,hi)
front=[(-8.57,-7.01,1.18,3.13),(-5.25,-2.75,-.55,2.77),(-1.3,.28,1.18,3.13),(1.63,3.21,1.18,3.13),(4.55,6.11,1.18,3.13)]
back=[(-8.4,-6.9,1.18,3.13),(-5.4,-3.9,1.18,3.13),(-1.7,-.2,1.18,3.13),(1.19,2.69,1.18,3.13),(4,6,-.55,2.77)]
skin('Plaza','x',F,-9.6,9.6,front,1);skin('Patio','x',B,-9.6,9.6,back,-1)
for x,s in [(-9.56,1),(9.56,-1)]:
    skin('Testero','y',x,F,B,[(-1.65,.15,2.64,3.49),(1.65,3.35,2.64,3.49)],s)
def panel(n,m,x1,x2,y1,y2,z1,z2,t=.13):
    p=[z1,z1,z2,z2];prism(n,m,x1,y1,x2,y2,p,[q+t for q in p],solid=True)
for a,b,h1,h2 in [(-5.68,-1.02,4,5.0),(1.02,5.68,5.0,4)]:
    panel('Faldón de fibrocemento','roof',-9.86,5.91,a,b,h1,h2)
    if a>0:panel('Faldón servicios','roof',5.91,9.85,a,b,h1,h2)
    for x in [-9.55+i*1.12 for i in range(14)]:
        stick('Nervio de cubierta','metal',(x,a,h1+.132),(x,b,h2+.132),.018,6,2)
for y in (-1.02,1.02):
    for i in range(13):
        a=-9.65+i*1.19
        box('Vidrio de monitor','glass',a+.58,y,5.02,1.16,.038,.62)
        box('Montante en T','metal',a,y,5,.05,.09,.69,2)
    for z in (5,5.64):box('Carrera','metal',-1.89,y,z,15.65,.105,.07,2)
for y in (-5.68,5.68):
    box('Canalón zinc','metal',-1.94,y,3.96,15.83,.16,.13,2)
    stick('Bajante','metal',(-9.25,y,.15),(-9.25,y,4.01),.065,10,2)
for a,b,h1,h2 in [(-1.14,0,5.71,5.98),(0,1.14,5.98,5.71)]:
    panel('Sombrero del lucernario','roof',-9.84,5.98,a,b,h1,h2)
for x in [-8.85,-5.86,-2.92,.1,3.21]:
    box('Tirante','metal',x,0,3.94,.09,10.8,.14,2)
    for y in (-5.24,5.24):
        stick('Cabio','metal',(x,y,4.03),(x,0,5.2),.055,6,2)
# Stairwell built above eastern bay. Ascending real openings with masonry sills.
g=[(6.23,6.83,4.17,5.52),(7.22,7.82,5.05,6.39),(8.21,8.81,5.94,7.28)]
for y in (F,.96):
    wall('Torre de escalera','x',y,5.88,9.6,4,8.2,g if y==F else [],'brick')
for a,b,h,k in g:window('Caja escalera','x',F,a,b,h,k)
for x in (5.97,9.55):wall('Torre lateral','y',x,F,.97,4,8.2,[],'brick')
prism('Cornisa de torre','cement',5.75,-5.63,9.82,1.18,8.20,8.4,solid=True)
for i in range(20):
    y=.72-.24*i
    prism('Escalón','cement',8.04,y-.24,9.37,y,0,.165*(i+1),solid=True,road=True)
    if i%4==0:stick('Balaustre','metal',(8.04,y,.165*(i+1)),(8.04,y,.165*(i+1)+.9),.026)
stick('Pasamanos','wood',(8.04,.72,1.065),(8.04,-4.08,4.2),.045,10,2)
prism('Descanso de inspección','cement',6.05,-5.23,9.37,-4.08,3.15,3.3,solid=True,road=True)
# Rusted steam main, bent offsets and bolted flanges.
pipe=[(8.89,-5.71,.26),(8.89,-5.71,3.18),(8.96,-5.71,3.40),(9.36,-5.71,3.52),(9.50,-5.71,3.72),(9.50,-5.71,7.81),(9.50,-5.62,7.99),(9.50,-5.38,8.03)]
for a,b in zip(pipe,pipe[1:]):stick('Vapor retorno','red',a,b,.149,16,3)
for x,z in [(8.89,1),(8.89,2.85),(9.5,4.04),(9.5,6.02),(9.5,7.61)]:
    stick('Brida de fundición','red',(x,-5.71,z),(x,-5.71,z+.075),.201,16,2)
    for i in range(8):
        t=i*math.pi/4;xx=x+.173*math.cos(t);yy=-5.71+.173*math.sin(t)
        stick('Espárrago','metal',(xx,yy,z-.012),(xx,yy,z+.09),.016,6)
    box('Abrazadera','metal',x,-5.54,z-.02,.11,.21,.08,2)
# Recessed entries, jamb leaves stay beyond clear width.
for x,y,s,w in [(-4,F,1,2.5),(5,B,-1,2)]:
    for side in (-1,1):
        cx=x+side*(w/2+.065)
        box('Hoja abierta','sash',cx,y+s*.66,.005,.085,1.16,2.65,2,True)
        for z in (.22,1.14,2.36):box('Travesaño puerta','wood',cx-side*.052,y+s*.68,z,.033,1.04,.079,1)
    box('Dintel','cement',x,y-s*.08,2.77,w+.34,.42,.16,2)
panel('Marquesina de entrada','roof',-5.67,-2.33,-5.96,-5.16,2.86,3.04,.085)
for x in (-5.51,-2.48):stick('Tornapunta','metal',(x,-5.44,2.42),(x,-5.91,2.87),.032)
box('Cartel de turno','sign',-4,-5.553,3.20,3.15,.036,.71,2)
# Lockers lined along west end and southern working-clothes zone.
def locker(x,y,d):
    box('Casillero esmaltado','sash',x,y,.11,.51,.51,1.84,2,True)
    opened=x<-8.7 or abs(x-.93)<.03
    if opened:
        parts.pop()
        for dx in (-.246,.246):box('Costado de taquilla','sash',x+dx,y,.11,.022,.51,1.84,2,True)
        box('Fondo de taquilla','sash',x,y-.25*d,.11,.49,.023,1.84,2)
        for z in (.14,1.52,1.92):box('Bandeja de taquilla','sash',x,y,z,.49,.5,.026,2)
        box('Puerta de taquilla entornada','sash',x-.227,y+.459*d,.14,.037,.44,1.76,2)
        stick('Barra de perchas','metal',(x-.216,y,1.44),(x+.216,y,1.44),.017,8)
        return
    box('Hoja embutida','sash',x,y+.27*d,.18,.475,.034,1.68,2)
    for z in (1.55,1.61,1.67,.31,.37):
        box('Lama ventilación','metal',x,y+.294*d,z,.28,.018,.016,1)
    box('Tirador','metal',x+.145,y+.308*d,.95,.029,.045,.112,1)
    if d==1:
        item('Número de oficio','numero',[(x-.13,y+.295*d,1.255),(x+.07,y+.295*d,1.255),(x+.07,y+.295*d,1.45),(x-.13,y+.295*d,1.45)],[(3,2,1,0)],1)
    else:
        item('Número de oficio','numero',[(x-.13,y+.295*d,1.255),(x+.07,y+.295*d,1.255),(x+.07,y+.295*d,1.45),(x-.13,y+.295*d,1.45)],[(0,1,2,3)],1)
for start,end,y,side in [(-8.8,7,3.93,-1),(-1.82,12,-4.73,1)]:
    for i in range(end):locker(start+.55*i,y,side)
def bench(x,y):
    for j in range(4):box('Listón de banco','floor',x,y-.16+j*.108,.44,2.14,.09,.057,2)
    for dx in (-.77,.77):
        box('Pie de banco','metal',x+dx,y,.035,.075,.36,.41,2,True)
        box('Zapata de banco','metal',x+dx,y,.012,.22,.46,.045,1)
for x,y in [(-7.3,2.57),(-6.19,-1.86),(-.35,-3.06),(2.05,-3.06)]:bench(x,y)
# Shower alcove along west wall, coal carried to trench, boiler east of service.
for y in (-1.35,-.10,1.15):
    stick('Columna ducha','metal',(-9.31,y,.52),(-9.31,y,2.29),.032,12,2)
    stick('Brazo acodado','metal',(-9.31,y,2.29),(-8.89,y,2.38),.033,12,2)
    stick('Rociador','base',(-8.89,y,2.38),(-8.88,y,2.30),.122,16,2)
    stick('Mezclador','red',(-9.31,y-.14,1.17),(-9.31,y+.14,1.17),.042,10,1)
    box('Rejilla al ras','metal',-8.86,y,.004,.26,.67,.011,2)
    for j in range(8):box('Ranura de desagüe','base',-8.86,y-.27+j*.078,.015,.19,.021,.004,1)
for y in (2.1,4.08):
    box('Cuna caldera','brick',7.72,y,0,1.36,.41,.42,2,True)
stick('Cuerpo de caldera','metal',(7.72,1.59,1.19),(7.72,4.48,1.19),.83,20,3)
for y in (1.62,2.37,3.64,4.43):stick('Zuncho caldera','red',(7.72,y,1.19),(7.72,y+.09,1.19),.845,20,2)
stick('Registro de caldera','base',(7.72,4.49,1.15),(7.72,4.59,1.15),.41,16,2)
box('Caldera colisión','metal',7.72,3.05,.48,1.22,2.77,1.35,3,True)
stick('Chimenea caldera','red',(7.72,2.15,1.9),(7.72,2.15,5.65),.178,16,3)
for y in (-2.32,1.9):
    stick('Alimentación duchas','metal',(-9.26,y,.54),(-9.26,y,1.25),.044)
stick('Colector','metal',(-9.26,-2.32,.56),(-9.26,1.9,.56),.05,12,2)
for x in (-6.25,0,4.2):
    stick('Péndulo','metal',(x,0,3.22),(x,0,3.96),.018,6,1)
    stick('Pantalla esmaltada','sash',(x,0,3.19),(x,0,3.24),.22,16,2)
    stick('Tulipa','porcelain',(x,0,3.14),(x,0,3.19),.115,12,1)


# Masonry gable returns and centre of the north service roof.
for x1,x2 in [(-9.68,-9.41),(9.42,9.67)]:
    spans=[(-5.41,-1.02,4.07,5),(1.02,5.41,5,4.07)]
    for ya,yb,za,zb in spans:
        if x1>0 and ya<0:continue
        prism('Fábrica del hastial','brick',x1,ya,x2,yb,3.99,[za,za,zb,zb],solid=True)
    if x1<0:
        prism('Testero de monitor','brick',x1,-1.02,x2,1.02,3.99,5.71,solid=True)
        for a,b,h1,h2 in [(-1.02,0,5.71,5.97),(0,1.02,5.97,5.71)]:
            prism('Remate del monitor','roof',x1,a,x2,b,5.69,[h1,h1,h2,h2],solid=True)
panel('Remate de servicios','roof',5.9,9.85,.94,1.021,5.02,5)
for i in range(18):
    y=-4.08+.22*i
    prism('Segundo tramo de escalera','cement',6.19,y,7.53,y+.22,3.03+i*.17,3.47+i*.17,solid=True,road=True)
    if i%4==0:stick('Balaustre alto','metal',(7.5,y,3.47+i*.17),(7.5,y,4.37+i*.17),.025)
stick('Pasamanos alto','wood',(7.50,-4.08,4.37),(7.50,-.12,7.26),.043,10,2)
prism('Descanso superior','cement',6.16,-.12,7.55,.81,6.17,6.36,solid=True,road=True)
# Supports for condensate return, flue cap and slipped boards on two panes.
box('Dado del retorno','cement',8.89,-5.7,-.5,.48,.45,.78,3,True)
stick('Pie embridado','red',(8.89,-5.71,.27),(8.89,-5.71,.34),.191,16,2)
stick('Sombrerete chimenea','metal',(7.72,2.15,5.80),(7.72,2.15,5.88),.286,14,2)
for dx in (-.11,.11):stick('Patas del sombrerete','metal',(7.72+dx,2.15,5.61),(7.72+dx,2.15,5.81),.024)
for x,y in [(-7.79,-5.59),(-.95,5.59)]:
    for j in range(2):
        pts=[(x+dx,y+dy,1.6+j*.29+dx*.17+h) for h in (0,.135) for dx,dy in [(-.82,-.025),(.82,-.025),(.82,.025),(-.82,.025)]]
        item('Cristal reparado · tablillas','floor',pts,tier=2)
        for xx in (x-.7,x+.7):stick('Clavo oxidado','metal',(xx,y-.027,1.67+j*.29+(xx-x)*.17),(xx,y-.034,1.67+j*.29+(xx-x)*.17),.015,6)
for x,y,s,w in [(-4,F,1,2.5),(5,B,-1,2)]:
    for side in (-1,1):
        cx=x+side*(w/2+.088)
        box('Jamba biselada','cement',cx,y-s*.11,-.48,.165,.22,3.25,2)
        for z in (.38,1.98):stick('Gozne','red',(cx,y+s*.19,z),(cx,y+s*.19,z+.16),.036,8,2)
        box('Escudo de cerradura','metal',cx-side*.095,y+s*1.1,.94,.022,.079,.186,1)
        stick('Manilla','metal',(cx-side*.11,y+s*1.1,1.04),(cx-side*.11,y+s*.98,1.04),.024,8)
# Local coal deposits are in the joints next to the drains.
import random
rng=random.Random(44)
for y in (-1.35,-.1,1.15):
    for i in range(16):
        x=-8.72+rng.uniform(-.24,.19);yy=y+rng.uniform(-.4,.4)
        if abs(x+8.86)<.15 and abs(yy-y)<.36:continue
        w=rng.uniform(.012,.065)
        item('Residuo de carbón','base',[(x-w,yy,.005),(x+w*.8,yy-w*.4,.005),(x+w,yy+w,.005)],[(0,1,2)],1)
    for yy in (y-.115,y+.115):
        stick('Vástago de grifo','metal',(-9.31,yy,1.17),(-9.185,yy,1.17),.026,10)
        for v in range(8):
            t=v*math.pi/4;u=t+math.pi/4
            stick('Volante de grifo','red',(-9.172,yy+.072*math.cos(t),1.17+.072*math.sin(t)),(-9.172,yy+.072*math.cos(u),1.17+.072*math.sin(u)),.011,6)
        stick('Radio de grifo','metal',(-9.172,yy-.071,1.17),(-9.172,yy+.071,1.17),.012,6)

box('Instrucción de higiene','higiene',-9.396,-3.39,2.17,.027,2.61,.69,2)
for y in (-2.32,1.9):
    stick('Retorno a caldera','metal',(-9.26,y,1.23),(-9.44,y,1.25),.044,10)
    stick('Pasamuros','red',(-9.405,y,1.25),(-9.38,y,1.25),.087,12)
for y in (-1.35,-.10,1.15):
    stick('Enlace al colector','metal',(-9.31,y,.55),(-9.26,y,.55),.052,10)
    for i in range(10):
        t=i*math.pi/5
        stick('Perforación rociador','metal',(-8.88+.08*math.cos(t),y+.08*math.sin(t),2.3001),(-8.88+.08*math.cos(t),y+.08*math.sin(t),2.297),.009,6)
box('Murete de intimidad','tiles',-8.52,2.07,0,1.7,.16,1.54,2,True)
box('Remate bullnose','porcelain',-8.52,2.07,1.54,1.74,.19,.045,2)

for x,y,s,w in [(-4,F,1,2.5),(5,B,-1,2)]:
    for side in (-1,1):
        cx=x+side*(w/2+.102)
        box('Zócalo de jamba','cement',cx,y+s*.7,-.52,.195,1.88,.565,2,True)
