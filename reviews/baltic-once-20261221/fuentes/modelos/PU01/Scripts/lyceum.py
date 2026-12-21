from architecture import *
import random
rng=random.Random(632)
def slab(n,xa,xb,ya,yb,zt,mat="linoleum",bottom=None):
    if bottom is None:bottom=zt-.18
    prism(n,mat,xa,ya,xb,yb,bottom,zt,solid=True,road=True)
# Main slab terminates exactly at each survey mesh. The back door recess crosses the end wall.
slab('Vestíbulo',-11.45,11.45,-4,2.7,0,bottom=-.39)
slab('Biblioteca',-11.45,4.9,2.7,4.45,0,bottom=-.39)
slab('Paso lateral',7.1,11.45,2.7,4.45,0,bottom=-.39)
slab('Base del pabellón',-11.45,-7.35,-5.24,-4,0,bottom=-.39)
survey=json.loads((R/'Scripts/Cotas.json').read_text(encoding='utf-8-sig'))
for off,count in ((0,40),(40,24)):
    grid=survey['vertices'][off:off+count]
    for i in range(count//8-1):
        for j in range(7):
            a,b,c,d=[grid[t] for t in (i*8+j,(i+1)*8+j,(i+1)*8+j+1,i*8+j+1)]
            if a[2]>d[2]:a,b,c,d=d,c,b,a
            pts=[(x,y,h) for x,h,y in (a,b,c,d)]
            item('Umbral','cement',[(x,y,-.39) for x,y,z in pts]+pts,tier=3,solid=True,road=True)
# School stair slab opens along full length of flight.
floor=3.60
slab('Aula superior',-8.3,11.45,-4,4.45,floor)
slab('Rellano alto',-11.45,-8.3,-5.24,-3.45,floor)
slab('Pabellón sobre porche',-8.3,-7.35,-5.24,-4,floor)

# The last metre is a lateral gallery allowing a turn out of the landing.
slab('Galería de ventanas',-11.45,-8.3,3.55,4.45,floor)
for i in range(21):
    y=3.27-(i+1)*.32;h=(i+1)*floor/21
    prism('Peldaño de piedra','cement',-11.22,y,-8.94,y+.32,max(-.15,h-.46),h,solid=True)
    box('Nariz gastada','base',-10.08,y+.306,h-.025,2.28,.028,.026,2)
# Ramp collision/walk top positioned on stair nosings. Drawn as thin structural carrier under treads.
prism('Losa de escalera','cement',-11.22,-3.45,-8.94,3.27,[3.32,3.32,-.28,-.28],[3.6,3.6,0,0],solid=False,road=True)
for x in (-11.24,-8.92):
    for i in range(0,22,2):
        y=3.27-i*.32;h=i*floor/21
        stick('Montante de baranda','metal',(x,y,h),(x,y,h+.87),.021,8,2)
    stick('Pasamanos pulido','floor',(x,3.27,.87),(x,-3.45,4.47),.043,10,3)
# Windows and doors are openings through the thickness of the enclosing walls.
def facade(n,axis,coord,lo,hi,win,door=None):
    for lev in (0,1):
        z=lev*3.6;bottom=z if lev else -.39;top=z+3.6
        gaps=[(c-.68,c+.68,z+.83,z+2.99) for c in win]
        if door:
            if lev==0:gaps.append((door[0],door[1],bottom,2.65))
            else:gaps.append((sum(door)/2-.68,sum(door)/2+.68,z+.83,z+2.99))
        wall(n,axis,coord,lo,hi,bottom,top,gaps,'limewash',.26)
        for a,b,wl,wh in gaps:
            if wl<0:continue
            window(n,axis,coord,a,b,wl,wh)
            if axis=='x':
                box('Lintel pétreo','cement',(a+b)/2,coord,wh,b-a+.22,.31,.095,2)
                for pos in (a+.34,b-.34):box('Junquillo','sash',pos,coord,wl,.031,.083,wh-wl,1)
    excludes=sorted([door] if door else [])
    cursor=lo
    for a,b in excludes+[(hi,hi)]:
        if a>cursor:
            if axis=='x':box('Sillería de arranque','base',(a+cursor)/2,coord,-.4,a-cursor,.295,.88)
            else:box('Sillería de arranque','base',coord,(a+cursor)/2,-.4,.295,a-cursor,.88)
        cursor=b
facade('Fachada jardín','x',-4,-7.35,11.45,[-5.65,-3.1,2.87,5.26,7.63,10],(-1.225,1.225))
facade('Patio','x',4.45,-11.45,11.45,[-10,-7.3,-4.75,-2.16,.45,3.05,9.45],(4.9,7.1))
facade('Testero de aulas','y',11.45,-4,4.45,[-3.08,2.75])
facade('Testero biblioteca','y',-11.45,-5.24,4.45,[-2.65,.35,2.8])
facade('Torre de escalera','x',-5.24,-11.45,-7.35,[-10.35,-8.45])
wall('Costado del pabellón','y',-7.35,-5.24,-4,-.39,7.2,[],'limewash')
# Gabled roof laid in two independent pitches, roof lips, standing seams and ridge.
def pitch(n,x1,x2,y1,y2,eave,rise,along_x=True):
    mid=(y1+y2)/2 if along_x else (x1+x2)/2
    for k in (0,1):
        h=[eave,eave,eave+rise,eave+rise] if along_x else [eave,eave+rise,eave+rise,eave]
        if k:h=[2*eave+rise-i for i in h]
        xa,xb,ya,yb=x1,x2,y1,y2
        if along_x:ya,yb=((y1,mid),(mid,y2))[k]
        else:xa,xb=((x1,mid),(mid,x2))[k]
        prism(n,'roof',xa,ya,xb,yb,h,[i+.13 for i in h],solid=True)
    if along_x:
        for i in range(int((x2-x1)/.58)):
            x=x1+.33+i*.58
            for y in (y1,y2):stick('Junta de chapa','metal',(x,y,eave+.14),(x,mid,eave+rise+.14),.016,5,1)
    else:
        for y in [y1+.38+i*.63 for i in range(int((y2-y1)/.63))]:
            for x in (x1,x2):stick('Junta de chapa','metal',(x,y,eave+.14),(mid,y,eave+rise+.14),.016,5,1)
def gable(n,axis,coord,lo,hi,eave,rise,mat):
    V=[(lo,eave),(hi,eave),((lo+hi)/2,eave+rise)]
    pts=[(a,b,c) if axis=='x' else (b,a,c) for b in (coord-.115,coord+.115) for a,c in V]
    ff=[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)]
    if axis=='y':ff=[f[::-1] for f in ff]
    item(n,mat,pts,ff,3,True)
pitch('Faldón de chapa',-11.8,11.8,-4.34,4.8,7.2,2.46)
for x in (-11.45,11.45):gable('Hastial principal','y',x,-4.34,4.8,7.2,2.46,'limewash')
pitch('Techo de pabellón',-11.76,-7.04,-5.55,.3,7.42,2.52,False)
gable('Hastial rehecho en ladrillo','x',-5.24,-11.76,-7.04,7.24,2.67,'brick')
for x in (-11.45,-7.35):box('Faja del pabellón','cement',x,-4.64,7.17,.29,1.35,.27)
pitch('Porche de doble hoja',-1.74,1.74,-5.86,-3.83,2.9,.7,False)
gable('Frontón','x',-5.71,-1.7,1.7,2.90,.69,'sash')
for x in (-1.51,1.51):
    box('Basa del porche','base',x,-5.61,-.3,.39,.39,.76,3,True)
    box('Pilar de pino','sash',x,-5.61,.46,.19,.2,2.45,3,True)
    stick('Tornapunta','wood',(x,-5.59,2.23),(x,-4.9,2.88),.073,6,2)
for y,xc,w,si in [(-4,0,2.45,1),(4.45,6,2.2,-1)]:
    for side in (-1,1):
        x=xc+side*(w/2+.065)
        box('Hoja abierta','sash',x,y+si*.53,.02,.08,1.03,2.52,2,True)
        for z in (.22,.96,1.71):box('Panel moldurado','wood',x-side*.044,y+si*.54,z,.022,.79,.53,1)
        stick('Manilla','metal',(x-side*.057,y+si*.86,1.1),(x-side*.105,y+si*.86,1.1),.019)
box('Placa del liceo','sign',1.91,-4.157,1.64,.94,.045,.36,2)
# School room partitions and fittings. Both storeys maintain an east-west corridor.
for z in (0,3.60):
    wall('Aula abierta','y',1.13,-3.86,1.48,z,z+3.45,[(-.95,.49,z,z+2.55)],'lime',.16)
    wall('Biblioteca','y',-3.68,-3.87,1.55,z,z+3.45,[(-1.5,.1,z,z+2.52)],'lime',.16)
    wall('Tabique de lectura','x',1.55,-8.27,-3.68,z,z+3.45,[(-5.65,-4.02,z,z+2.49)],'lime',.16)
    box('Pizarra','chalk',11.21,-.38,z+.98,.12,3.25,1.28)
    for yy in (-2.03,1.27):box('Marco pizarra','floor',11.14,yy,z+.92,.07,.07,1.43,2)
    for zz in (.92,2.29):box('Bandeja de tiza','floor',11.14,-.38,z+zz,.12,3.36,.055,2)
    for k in range(0):
        yy=-1.85+rng.random()*2.75;zz=z+1.23+rng.random()*.78
        stick('Trazo de tiza','paper',(11.142,yy,zz),(11.142,yy+.08+rng.random()*.22,zz+rng.uniform(-.11,.11)),.006,5,1)
    for x in (3.4,5.75,8.1):
        for y in (-2.63,-.52):
            start=len(parts)
            box('Pupitre doble','floor',x,y,z+.77,.62,1.40,.041,2,True)
            box('Faldón pupitre','sash',x+.19,y,z+.56,.065,1.31,.21,2)
            for dx in (-.22,.22):
                for dy in (-.56,.56):stick('Pata tubular','metal',(x+dx*1.17,y+dy*1.05,z+.012),(x+dx,y+dy,z+.77),.022,6)
            for dy in (-.35,.35):
                chair_start=len(parts)
                box('Asiento','floor',x-.61,y+dy,z+.42,.36,.38,.06,2)
                box('Respaldo','floor',x-.78,y+dy,z+.6,.055,.38,.17,2)
                for sy in (-.14,.14):
                    stick('Armazón silla','metal',(x-.79,y+dy+sy,z+.02),(x-.77,y+dy+sy,z+.75),.017,6)
                    stick('Armazón silla','metal',(x-.46,y+dy+sy,z+.02),(x-.46,y+dy+sy,z+.42),.017,6)
                if x==5.75 and y< -2 and dy<0:
                    pivotx,pivoty=x-.61,y+dy
                    for part in parts[chair_start:]:
                        part['v']=[(pivotx+.78*(px-pivotx)-.626*(py-pivoty)-.44,pivoty+.626*(px-pivotx)+.78*(py-pivoty)+.18,pz) for px,py,pz in part['v']]
            shift=rng.uniform(-.13,.14);ang=rng.uniform(-.105,.075)
            for part in parts[start:]:
                part['v']=[(x+(px-x)*math.cos(ang)-(py-y)*math.sin(ang)+shift,y+(px-x)*math.sin(ang)+(py-y)*math.cos(ang),pz) for px,py,pz in part['v']]
    for x in (-7.62,-6.27,-4.92):
        box('Biblioteca trasera','floor',x,-3.65,z+.06,1.28,.13,2.35,2)
        for dx in (-.61,.61):box('Costado estante','floor',x+dx,-3.49,z+.06,.07,.4,2.35,2)
        for j in range(5):
            h=z+.08+j*.49;box('Estante','floor',x,-3.48,h,1.2,.43,.045,2)
            for k in range(rng.randint(2,7)):
                box('Volumen encuadernado',rng.choice(('book','sash','board')),x-.5+k*.12,-3.43,h+.047,.10,.27,rng.uniform(.25,.36),1)
# Separate canopies, localized repair, utility details.
for y in (-4.30,4.74):
    stick('Canalón','metal',(-7.07 if y<0 else -11.64,y,7.19),(11.73,y,7.19),.078,10,2)
    for x in ((-6.94,11.13) if y<0 else (-11.16,10.94)):
        yy=-4.22 if y<0 else 4.64
        stick('Bajante','metal',(x,yy,.29),(x,yy,7.18),.064,10,2)
        for h in (.75,3.3,6.53):box('Collarín','metal',x,yy,h,.15,.15,.024,1)
for k in range(4):box('Ventana tapiada','floor',-7.3,4.62,.92+k*.47,1.35,.052,.28,2)
for x in (-3.04,-2.40,-1.76):
    box('Trasera guardarropa','sash',x,3.95,.15,.55,.42,1.95,2,True)
    for j in range(4):box('Ranura superior','metal',x,3.729,1.77+j*.047,.32,.014,.014,1)
box('Tablón incompleto','floor',-3.793,.76,1.10,.046,1.18,.79,2)
for yy,zz in ((.42,1.31),(.68,1.22),(1.05,1.36)):
    box('Hoja de aviso','paper',-3.825,yy,zz,.009,.22,.29,1)
    stick('Chincheta','metal',(-3.832,yy,zz+.27),(-3.84,yy,zz+.27),.011)
for x in (-5.85,8.45):
    box('Chimenea de ladrillo','brick',x,.95,8.97,.59,.65,1.60,3,True)
    box('Sombrerete','cement',x,.95,10.56,.74,.8,.14,3)



# Low-relief patches of exposed aggregate and masonry along the rainward front.
for x,y,z,width,height in [(-9.45,-5.375,6.52,.62,.48),(-7.12,-4.136,1.04,.56,.63),(3.93,-4.136,.66,.68,.28),(7.96,4.586,2.81,.51,.28),(-6.19,4.586,5.67,.43,.72)]:
    poly=[(-.5,-.32),(-.32,-.47),(-.12,-.29),(.12,-.46),(.37,-.3),(.48,.04),(.28,.11),(.37,.34),(.21,.45),(-.02,.37),(-.16,.5),(-.43,.22)]
    for i in range(len(poly)):
        a,b=poly[i],poly[(i+1)%len(poly)]
        vs=[(x,y,z),(x+a[0]*width,y,z+a[1]*height),(x+b[0]*width,y,z+b[1]*height)]
        item('Desconchado de enfoscado','cement',vs,[(0,1,2) if y<0 else (0,2,1)],1)
# A shallow ceiling between the upper room and the roof keeps the classroom at civil scale.
box('Cielo raso','lime',0,.22,7.16,22.64,8.29,.10)
# Service shelter on wall brackets.
prism('Visera del patio','roof',4.55,4.51,7.45,5.52,[2.94,2.94,2.72,2.72],[3.02,3.02,2.8,2.8],2)
for x in (4.65,7.35):
    stick('Ménsula patio','metal',(x,4.61,2.26),(x,5.43,2.76),.036,6,2)

# Dusty doors and windows with missing panes, actual voids visible in the game and render.
for p in parts[:]:
    if p['m']!='glass':continue
    a,b=p['v'][0],p['v'][6]
    if (round((a[0]+b[0])*2)+round((a[1]+b[1])*2)+int(a[2]))%3:continue
    p['v']=[(x,y,(.63*(b[2]-a[2])+a[2]) if abs(z-a[2])<.001 else z) for x,y,z in p['v']]
for z in (0,3.6):
    for x in (2.87,7.63):
        # Wall radiator with eight deep iron fins and connected valve.
        for j in range(8):
            box('Aleta de radiador','sash',x-.39+j*.115,-3.69,z+.17,.077,.21,.53,2)
        for h in (.24,.64):
            stick('Colector','metal',(x-.55,-3.70,z+h),(x+.54,-3.70,z+h),.041,6,2)
        box('Válvula','metal',x+.57,-3.70,z+.57,.065,.09,.16,2)
    for x in (4.38,8.52):
        box('Reflector de aula','lime',x,-.69,z+3.12,.28,1.42,.09,2)
        for dy in (-.48,.48):
            stick('Suspensión','metal',(x,-.69+dy,z+3.21),(x,-.69+dy,z+3.56),.012,5)
        for dx in (-.067,.067):stick('Tubo fluorescente','paper',(x+dx,-1.34,z+3.107),(x+dx,-.04,z+3.107),.031,8,2)
    for x,y,w,d in ((6.2,-3.853,9.95,.016),(11.309,.22,.022,8.29)):
        box('Zócalo de pino pintado','sash',x,y,z+.04,w,d,.73,2)
        box('Moldura guardasillas','wood',x,y,z+.77,w+.011,d+.019,.047,2)
        box('Rodapié','floor',x,y,z+.01,w+.014,d+.023,.095,2)
    for x,y in ((3.45,-2.61),(5.72,-.54),(8.05,-2.51)):
        box('Cuaderno de problemas','book',x,y,z+.816,.23,.32,.034,1)
        box('Canto de hojas','paper',x-.002,y,z+.826,.224,.315,.019,1)
    box('Tiza sobre repisa','paper',11.10,-1.26,z+.978,.031,.13,.021,1)
    for i in range(3):box('Ejercicio abandonado','paper',4.72+i*.25,-2.25+i*.08,z+.005,.195,.275,.005,1)
# Quoins close the outline of the foundation at every exposed wall intersection.
for x,y in ((-11.45,-5.24),(-7.35,-5.24),(-7.35,-4),(11.45,-4),(-11.45,4.45),(11.45,4.45)):
    box('Encuentro de sillería','base',x,y,-.4,.33,.33,.88,2)
# Irregular retained render at the edges of the brick triangle.
for a,b,c in [[(-11.54,7.3),(-10.2,7.3),(-10.91,7.97)],[(-10.91,7.97),(-10.2,7.3),(-10.63,7.86)],[(-8.01,7.30),(-7.26,7.30),(-7.68,7.57)],[(-7.68,7.57),(-8.01,7.30),(-7.97,7.49)]]:
    item('Enfoscado conservado en el hastial','limewash',[(x,-5.357,z) for x,z in (a,b,c)],[(0,1,2)],2)
# Glass panels have two faces. Remove the hidden edge faces buried in the wooden rebates.
for panel in parts:
    if panel['m']=='glass':
        v=panel['v']
        panel['f']=[CUBE[i] for i in ((2,4) if abs(v[1][0]-v[0][0])>.2 else (3,5))]

# The wet course follows runoff from downpipes and raised snow on the courtyard side.
for ya,intervals in [(-4.149,[(-7.32,-1.23),(1.23,11.44)]),(4.599,[(-11.44,4.89),(7.11,11.44)]),(-5.389,[(-11.44,-7.36)])]:
    for left,right in intervals:
        x=left;h=-.12
        while x<right-.001:
            nx=min(right,x+rng.uniform(.39,1.35));nh=rng.uniform(-.17,.13)
            vv=[(x,ya,-.4),(nx,ya,-.4),(nx,ya,nh),(x,ya,h)]
            item('Pátina por humedad','wetbase',vv,[(0,1,2,3) if ya<0 else (3,2,1,0)],2)
            x,h=nx,nh
for side in (-1,1):
    box('Retorno de sillería', 'base',side*(1.225+.042),-4.002,-.37,.083,.30,.83,2)
v=[(-8.03,4.664,1.04),(-6.57,4.664,2.50),(-6.57,4.664,2.66),(-8.03,4.664,1.20)]
item('Travesaño diagonal sobre ventana tapiada','floor',v,[(3,2,1,0)],2)
for volume in parts:
    if volume['n']=='Volumen encuadernado':
        volume['f']=[CUBE[i] for i in (1,3,4,5)]
