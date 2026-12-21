"""Ladrillera de Nikolskoye. Coordenadas de taller X,Y,Z (Z arriba)."""
from formas import *
import random
rng=random.Random(27)
survey=json.loads((R/'Scripts/Cotas.json').read_text(encoding='utf-8-sig'))
for start in (0,32):
    grid=survey['vertices'][start:start+32]
    for i in range(3):
        for j in range(7):
            a,b,c,d=[grid[t] for t in (i*8+j,(i+1)*8+j,(i+1)*8+j+1,i*8+j+1)]
            if a[2]>d[2]:a,b,c,d=d,c,b,a
            pts=[(x,y,h) for x,h,y in (a,b,c,d)]
            item('Umbral','cement',[(x,y,-.28) for x,y,z in pts]+pts,solid=True,road=True)
for rect in [(-8.63,-4.3,8.63,4.6),(-8.63,-5.00,1.175,-4.3),(3.625,-5,8.63,-4.3),(-8.63,4.6,-4.15,5.0),(-1.85,4.6,8.63,5.0)]:
    prism('Solera desgastada','cement',*rect,-.28,0,solid=True,road=True)
# The kiln projects forward of the long wall; drying shed wraps its rear face.
def boards(axis,fixed,a,b,lo,hi):
    length=b-a;count=max(1,round(length/.21))
    for j in range(count):
        u=a+(j+.5)*length/count
        top=hi(u) if callable(hi) else hi
        z=lo+rng.uniform(0,.026)
        if axis=='x':box('Tablazón ventilada','pine' if j%7==0 else 'wood',u,fixed,z,length/count-.024,.077,top-z)
        else:box('Tablazón ventilada','pine' if j%7==0 else 'wood',fixed,u,z,.077,length/count-.024,top-z)
def pier(axis,f,a,b):
    if axis=='x': box('Zócalo de fábrica','worn',(a+b)/2,f,-.27,b-a,.25,.60,c=True)
    else:box('Zócalo de fábrica','worn',f,(a+b)/2,-.27,.25,b-a,.60,c=True)
for y,a,b in [(-4.9,-8.60,1.175),(-4.9,3.625,8.60),(4.9,-8.60,-4.15),(4.9,-1.85,8.60)]:
    if y<0 and a<0: a=-2.85
    pier('x',y,a,b)
    # Continuous convex collision at wall independent of gaps between drying slats.
    if y<0 and a<0: a=-2.85
    boards('x',y,a,b,.30,3.68)
    box('Travesaño de cierre','wood',(a+b)/2,y,.57,b-a,.115,.115,c=True)
    box('Travesaño de cierre','wood',(a+b)/2,y,2.1,b-a,.115,.115,c=True)
    box('Carrera','pine',(a+b)/2,y,3.46,b-a,.20,.22,c=True)
for y,xc,w in [(-4.9,2.4,2.45),(4.9,-3,2.3)]:
    for s in (-1,1):
        x=xc+s*(w/2+.102)
        box('Jamba cepillada','pine',x,y,-.13,.20,.29,3.03,c=True)
        for h in (.48,2.24):
            box('Fleje de jamba','iron',x,y-.02,h,.214,.30,.055,1)
    box('Cargadero','wood',xc,y,2.88,w+.46,.29,.26,c=True)
    boards('x',y,xc-w/2,xc+w/2,3.14,3.68)
    # A sliding door is parked outside the clear opening.
    x=xc+w+.22
    box('Guía de corredera','iron',xc+w*.5,y+(-.16 if y<0 else .16),3.10,w*2.15,.095,.08,2)
    if y<0:
        boards('x',y-.18,x-w*.49,x+w*.49,.16,2.92)
        for h in (.42,2.68):box('Traviesa de hoja','pine',x,y-.235,h,w,.09,.16)
        stick('Tornapunta de hoja','iron',(x-w*.44,y-.30,.47),(x+w*.44,y-.30,2.73),.048,4,2)
for x in (-8.55,8.55):
    pier('y',x,-4.9,4.9)
    boards('y',x,-.74 if x<0 else -4.9,4.9,.30,lambda y:5.82-abs(y)*.44)
    left=-.74 if x<0 else -4.9
    for h in (.63,2.17,3.40):box('Arriostramiento lateral','wood',x,(4.9+left)/2,h,.14,4.9-left,.15,c=True)
def roofheight(y):return 5.94-abs(y)*.448
for y1,y2 in [(-5.28,0),(0,5.28)]:
    for i in range(11):
        x1=-8.92+i*17.84/11;x2=-8.92+(i+1)*17.84/11
        ya=-.74 if i<4 and y1<0 else y1
        top=[roofheight(ya)]*2+[roofheight(y2)]*2
        prism('Faldón de chapa','rust' if i in (0,7) and y1<0 else 'roof',x1,ya,x2,y2,[z-.105 for z in top],top,solid=True)
        stick('Solape longitudinal','iron',(x1,ya,top[0]+.012),(x1,y2,top[2]+.012),.021,5,1)
for x in [-8.40,-4.85,-1.15,2.60,6.35,8.40]:
    for y in (-4.65,4.65):
        # Door openings stay clear, with beams bearing above on headers.
        if (y<0 and x< -2.85) or (y<0 and 1<x<3.8) or (y>0 and -4.25<x<-1.7):continue
        box('Pie derecho','pine',x,y,0,.20,.23,3.65,c=True)
        box('Zapata pétrea','cement',x,y,0,.35,.36,.33,2)
    cut=x < -2.44
    box('Tirante','pine',x,2.08 if cut else 0,3.53,.20,5.64 if cut else 9.8,.22)
    box('Pendolón','wood',x,0,3.71,.19,.19,1.89)
    for s in (-1,1):
        if cut and s==-1:
            stick('Par corto','pine',(x,0,5.75),(x,-.74,5.40),.145,4,3)
            continue
        stick('Par de cubierta','pine',(x,0,5.75),(x,s*4.94,3.53),.145,4,3)
        stick('Jabalcón','wood',(x,s*.08,3.72),(x,s*2.64,4.49),.112,4,2)
        box('Estribo forjado','iron',x,s*2.5,3.52,.215,.08,.23,1)
for y in (-4.94,-2.5,0,2.5,4.94):
    clipped=y < -.74
    box('Correa','wood',3.15 if clipped else 0,y,roofheight(y)-.28,11.1 if clipped else 17.4,.15,.17)
for y in (-5.29,5.29):
    stick('Canalón de zinc','iron',(-2.44 if y<0 else -8.8,y,3.50),(8.8,y,3.55),.074,8,2)
for x,y in [(-8.45,5.29),(8.48,-5.29)]:
    stick('Bajante','iron',(x,y,3.53),(x,y,.42),.074,10,2)
    stick('Codo','iron',(x,y,.43),(x+.19,y,.21),.074,10,1)
# Clerestory slats close the tall setback wall above the kiln lean-to.
boards('x',-.74,-8.60,-2.433,3.62,5.52)
box('Carrera del retorno','wood',-5.51,-.74,5.33,6.17,.16,.17,3)
boards('y',-2.433,-4.96,-.74,3.60,lambda y:roofheight(y)-.12)
# Kiln firebox: two mouths with recessed shutters, real ring segments and inner throats.
box('Masa de cocción','brick',-5.73,-2.48,-.22,5.62,3.40,2.55,c=True)
box('Cornisa de horno','worn',-5.73,-2.48,2.30,5.78,3.55,.18,c=True)
for x in (-7.15,-4.34):
    box('Fondo de boca','soot',x,-4.205,.15,1.46,.06,1.34)
    for s in (-1,1):
        box('Machón de hogar','brick',x+s*.91,-4.46,-.08,.40,.65,1.05,c=True)
    # Elliptical segmental arch with the wedge face visible in the street.
    for j in range(13):
        a,b=[math.pi*(j+q)/13 for q in (.012,.988)]
        pts=[(x+rx*math.cos(t),y,.92+rz*math.sin(t)) for y in (-4.80,-4.20) for rx,rz,t in [(.74,.49,a),(1.095,.84,a),(1.095,.84,b),(.74,.49,b)]]
        item('Dovela refractaria','soot' if j in (5,6,7) else 'firebrick',pts,[tuple(reversed(f)) for f in CUBE],2)
    # Infill follows the outside of the arch, making a continuous wall in front of the vault.
    for j in range(13):
        a,b=[math.pi*q/13 for q in (j,j+1)]
        x1=x+1.095*math.cos(b); x2=x+1.095*math.cos(a)
        z1=.92+.84*math.sin(b); z2=.92+.84*math.sin(a)
        prism('Fábrica de enjuta','brick',x1,-4.75,x2,-4.20,[z1,z2,z2,z1],[2.603,2.603,2.734,2.734])
        soot='plumel' if x< -5.75 else 'plumer'
        item('Depósito de humos',soot,[(x1,-4.753,z1),(x2,-4.753,z2),(x2,-4.753,2.602),(x1,-4.753,2.602)],[(0,1,2,3)],2)
    for s in (-1,1):
        box('Lateral de hornada','brick',x+s*1.25,-4.48,-.10,.312,.54,2.704)
        box('Hoja de registro','iron',x+s*.327,-4.29,.17,.638,.105,.76,2)
        for h in (.35,.74):
            box('Bisagra','rust',x+s*.34,-4.36,h,.47,.042,.058,1)
    box('Pasador','iron',x,-4.39,.62,.35,.07,.07,1)
    box('Umbral quemado','soot',x,-4.47,.05,1.5,.75,.11,2)
    for sx in (-1,1):
        for h in (.38,.77):
            for xx in (.16,.51):
                stick('Remache martillado','iron',(x+sx*xx,-4.38,h),(x+sx*xx,-4.402,h),.025,7,1)
prism('Alero de protección del hogar','rust',-8.72,-5.18,-2.81,-.74,[2.50,2.50,3.55,3.55],[2.60,2.60,3.65,3.65],solid=True)
for x in (-8.38,-5.68,-3.11):
    box('Anclaje de la ménsula','iron',x,-4.775,2.16,.135,.075,.29,2)
    stick('Ménsula del alero','iron',(x,-4.79,2.24),(x,-5.095,2.53),.046,6,2)
    box('Asiento del vuelo','iron',x,-5.09,2.50,.14,.12,.064,2)
box('Defensa del pasillo','worn',-4.9,-.60,-.04,3.5,.30,.76,c=True)
# Tapered chimney, open flue and individually flared crown.
cx,cy=-7.55,-2.05
box('Pedestal cuadrado','worn',cx,cy,2.42,2.37,2.38,1.83,c=True)
def sleeve(label,mat,z1,z2,r1,r2,sides=28,solid=False):
    vs=[(cx+r*math.cos(j*math.tau/sides),cy+r*math.sin(j*math.tau/sides),z) for z,r in [(z1,r1),(z2,r2)] for j in range(sides)]
    faces=[tuple(reversed(range(sides))),tuple(range(sides,2*sides))]+[(j,(j+1)%sides,(j+1)%sides+sides,j+sides) for j in range(sides)]
    item(label,mat,vs,faces,3,solid)
sleeve('Fuste troncocónico','brick',4.23,13.16,1.075,.545,32,True)
# Stepped sheet-metal apron laps the square kiln plinth where it passes the low roof.
for dx,dy,w,deep in [(0,-1.23,2.57,.14),(0,1.23,2.57,.14),(-1.23,0,.14,2.45),(1.23,0,.14,2.45)]:
    y1=cy+dy-deep/2;y2=cy+dy+deep/2;z1=2.60+(y1+5.18)*1.05/4.44;z2=2.60+(y2+5.18)*1.05/4.44
    prism('Babero de chapa','iron',cx+dx-w/2,y1,cx+dx+w/2,y2,[z1,z1,z2,z2],[z1+.13,z1+.13,z2+.13,z2+.13],2)
for z in [4.39,5.80,7.44,9.17,10.92,12.55]:
    r=1.075-(z-4.23)*.53/8.93
    sleeve('Cincho de unión','iron',z,z+.074,r+.024,r+.021,32)
    box('Tornillo de apriete','rust',cx,cy-r-.026,z-.013,.115,.056,.084,1)
sleeve('Hilada volada','worn',13.14,13.30,.55,.64,32)
sleeve('Remate ennegrecido','soot',13.30,13.39,.64,.622,32)
# Raised circular rim masks the top cap with a recessed soot-black flue at its centre.
for j in range(32):
    a=j*math.tau/32;b=(j+1)*math.tau/32
    v=[(cx+r*math.cos(t),cy+r*math.sin(t),z) for z in (13.39,13.5) for r,t in ((.475,a),(.628,a),(.628,b),(.475,b))]
    item('Anillo cerámico de remate','firebrick',v,CUBE,2)
for side,ys in [(1,[-3.63,.67,3.35]),(-1,[2.53])]:
    for row,y in enumerate(ys):
        x=6.68 if side==1 else -6.73
        for sx in (-1,0,1):
            for sy in (-1,1):box('Montante de secado','pine',x+sx*1.39,y+sy*.49,0,.10,.12,2.44,2,c=True)
        for lev,z in enumerate([.31,.91,1.52,2.12]):
            box('Bandeja de secadero','wood',x,y,z,2.95,1.05,.085,2,c=True)
            if (lev+row)%4==0:continue
            for i in range(rng.randint(5,9)):
                for j in range(rng.randint(1,3)):
                    xx=x-1.28+.28*i+rng.uniform(-.015,.015)
                    box('Ladrillo crudo','clay',xx,y-.37+j*.25,z+.086,.245,.146,.094,1)
                    if i%3==0:box('Segunda tongada','firebrick',xx+.012,y-.37+j*.25,z+.18,.245,.146,.084,1)
box('Placa del horno','sign',-5.73,-4.795,1.83,.77,.055,.38,2)

# Ejes pasantes, llantas huecas y radios de los carros de bandejas.
def wheel(x,y,r):
    n=16
    for j in range(n):
        a,b=[j*math.tau/n,(j+1)*math.tau/n]
        v=[(x+rr*math.cos(th),yy,r+rr*math.sin(th)) for yy in (y-.04,y+.04) for rr,th in ((r-.038,a),(r,a),(r,b),(r-.038,b))]
        item('Llanta de carro','iron',v,[tuple(reversed(f)) for f in CUBE],1)
    for j in range(6):
        a=j*math.tau/6;stick('Radio de rueda','iron',(x,y,r),(x+(r-.02)*math.cos(a),y,r+(r-.02)*math.sin(a)),.015,5,1)
def loadcart(x,y):
    for dx in (-.68,.64):
        stick('Eje pasante','iron',(x+dx,y-.53,.23),(x+dx,y+.53,.23),.042,8,2)
        for sy in (-1,1):wheel(x+dx,y+.48*sy,.23)
    box('Plataforma de carro','pine',x,y,.34,1.93,.89,.105,2,True)
    for side in (-1,1):
        stick('Asa de tiro','iron',(x+.88,y+side*.39,.38),(x+1.42,y+side*.39,.93),.032,8,2)
    stick('Empuñadura','wood',(x+1.42,y-.39,.93),(x+1.42,y+.39,.93),.041,8,2)
    for k in range(3):
        for i in range(6-k):
            for j in range(3):
                box('Carga en vagoneta','clay' if (i+j+k)%4 else 'firebrick',x-.76+i*.269+.11*(k%2),y-.26+j*.204,.446+k*.093,.248,.17,.092,1)
loadcart(1.70,2.53)
# Pallet and individual pieces, short rake handles and moulds stay off the route.
for x in (-5.08,-4.52):box('Patín de palé','wood',x,-1.33,.01,.13,.86,.10,2)
for j in range(4):box('Tabla de palé','pine',-4.81,-1.65+j*.21,.108,.91,.16,.074,2)
for i in range(4):
    for j in range(3):
        for k in range(2+(i==2)):
            box('Ladrillo de recuperación','firebrick',-5.16+i*.233,-1.57+j*.212,.182+k*.086,.223,.176,.085,1)
for dx in range(3):
    x=-7.65+dx*.32
    stick('Mango de atizador','pine',(x,-.325,.12),(x+.19,-.66,1.77+dx*.14),.026,7,1)
    stick('Gancho de atizador','iron',(x,-.325,.12),(x+.12,-.325,.056),.03,7,1)
# Steel tie plates and rivets on the kingposts.
for x in (-4.85,-1.15,2.60,6.35):
    for s in (-1,1):
        box('Pletina de pendolón','rust',x+s*.111,0,3.54,.038,.24,.43,2)
        for h in (3.63,3.88):
            stick('Cabeza de perno','iron',(x+s*.13,0,h),(x+s*.16,0,h),.043,8,1)

