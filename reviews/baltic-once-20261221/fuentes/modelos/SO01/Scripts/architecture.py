"""Baña del pinar. Coordenadas de autor en metros, Z vertical."""
from formas import *
import numpy as np
import random
rng=random.Random(301)

def timber(n,m,a,b,w,h,tier=2):
    a,b=np.array(a),np.array(b)
    axis=(b-a)/np.linalg.norm(b-a)
    u=np.cross(axis,[0,0,1] if abs(axis[2])<.95 else [0,1,0])
    u=u/np.linalg.norm(u)*w/2
    v=np.cross(axis,u)*h/w
    item(n,m,[list(p+du*u+dv*v) for p in (a,b) for du,dv in [(-1,-1),(1,-1),(1,1),(-1,1)]],tier=tier)

def timber_screen(n,y,s,e):
    for x in (s,e):
        box('Pilar '+n,'beam',x,y,0,.16,.17,2.95,3,True)
        for dx in [-.54,.54]:
            if s<=x+dx<=e:timber('Tornapunta','beam',(x,y,2.30),(x+dx,y,2.89),.12,.13)
    for z in (.19,1.08):box(n,'beam',(s+e)/2,y,z,e-s,.115,.12)
    box('Antepecho '+n,'gray',(s+e)/2,y,.29,e-s,.068,.80,3,True)
    for x in np.arange(s+.13,e-.52,.245):
        timber('Entablado oblicuo','old',(x,y-.048,.30),(x+.46,y-.048,1.08),.088,.155)

survey=json.loads((R/'Scripts/Cotas.json').read_text(encoding='utf-8-sig'))
for offset in (0,32):
    grid=survey['vertices'][offset:offset+32]
    for i in range(3):
        for j in range(7):
            a,b,c,d=[grid[t] for t in (i*8+j,(i+1)*8+j,(i+1)*8+j+1,i*8+j+1)]
            if a[2]>d[2]:a,b,c,d=d,c,b,a
            pts=[(x,y,h) for x,h,y in (a,b,c,d)]
            item('Umbral','floor',[(x,y,-.19) for x,y,z in pts]+pts,solid=True,road=True)
prism('Tarima y cimentación','floor',-8.28,-4.85,8.28,4.85,-.24,0,solid=True,road=True)
F,B=-3.12,3.15
front=[(-6.9,-5.7,1.09,2.12),(-3.52,-2.16,1.07,2.16),(.05,1.95,0,2.43),(4.52,5.81,1.35,2.21)]
back=[(-6.84,-5.42,1.05,2.15),(-2.75,-1.25,0,2.42),(.18,1.42,1.14,2.18),(5.23,6.17,1.92,2.72)]
def facade(y,gaps):
    wall('Bastidor de madera','x',y,-8.13,8.13,0,3.48,gaps,'gray',.18)
    sign=1 if y>0 else -1
    for a,b,lo,hi in gaps:
        if lo:
            window('Ventana de doble batiente','x',y,a,b,lo,hi)
        else:
            for x in (a-.056,b+.056):box('Jamba rebajada','beam',x,y+.03*sign,.015,.11,.24,hi-.015)
            box('Dintel','gray',(a+b)/2,y,hi,b-a+.34,.29,.145)
            box('Hoja abierta','old',b+.08,y+sign*.55,0,.09,1.05,2.28,2,True)
            for z in (.35,1.82):box('Gozne','iron',b+.025,y+sign*.33,z,.022,.63,.055,1)
    # Backing weatherboards retain interior grain, seams mark individual exterior courses.
    for a,b in [(-8.14,gaps[2 if y<0 else 1][0]),(gaps[2 if y<0 else 1][1],8.14)]:
        box('Zócalo de mampuesto','masonry',(a+b)/2,y+.10*sign,-.115,b-a,.13,.37,2)
facade(F,front);facade(B,back)
for x in (-8.07,8.07):
    side_gaps=[(-1.35,-.28,1.28,2.16),(1.02,1.91,1.42,2.22)]
    if x>0:side_gaps[1]=(1.69,2.58,1.52,2.32)
    wall('Testero','y',x,F,B,0,3.48,side_gaps,'gray',.18)
    for a,b,lo,hi in side_gaps:window('Ventana de testero','y',x,a,b,lo,hi)
    # triangular attic panel closed at both ends
    pts=[(s,y,z) for s in (x-.087,x+.087) for y,z in [(F,3.45),(B,3.45),(0,4.92)]]
    item('Hastial entablado','gray',pts,[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)])
    xx=x+math.copysign(.10,x)
    box('Persiana de desván','iron',xx,0,3.69,.035,.92,.75)
    for i in range(7):box('Lama ventilación','beam',xx+math.copysign(.04,x),0,3.7+i*.105,.08,.91,.05,1)
for y in (-4.89,4.89):
    side=1 if y>0 else -1
    if y<0:
        timber_screen('Cortavientos izquierdo',y,-4.76,-.035)
        box('Pie de esquina','beam',-8.08,y,-.15,.16,.17,3.04,3,True)
        timber('Riostra de esquina','beam',(-8.08,y,2.25),(-7.53,y,2.79),.13,.14)
        timber_screen('Cortavientos derecho',y,2.035,8.08)
        posts=(-5.38,-2.83,5.05)
    else:posts=(-8.08,-5.23,-2.84,-1.16,2.06,5.2,8.08)
    for x in posts:
        box('Pie derecho del porche','beam',x,y,-.12,.16,.18,2.99,3,True)
        for dx in [-.49,.49]:
            if -8.13<x+dx<8.13:timber('Riostra del porche','old',(x,y,2.24),(x+dx,y,2.8),.12,.12)
    box('Carrera de alero','beam',0,y,2.78,16.58,.23,.20)
    if side>0:
        for a,b in [(-8.04,-2.84),(-1.16,8.04)]:
            for h in (.79,1.52):stick('Barra secadero','beam',(a,y,h),(b,y,h),.055,8,2)
    for x in np.arange(-8.3,8.45,.71):
        timber('Cabio visto','beam',(x,y+side*.35,2.76),(x,0,4.88),.12,.14)
    y0,y1=sorted((0,side*5.31));z0,z1=(2.84,4.95) if side<0 else (4.95,2.84)
    prism('Faldón de chapa','roof',-8.67,y0,8.67,y1,[z0,z0,z1,z1],[z0+.10,z0+.10,z1+.10,z1+.10],solid=True)
    for x in np.arange(-8.55,8.59,.66):timber('Junta alzada','roof',(x,y0,z0+.11),(x,y1,z1+.11),.033,.036)
    stick('Canalón','metal',(-8.62,side*5.34,2.83),(8.62,side*5.34,2.83),.071,10,2)
    for x in (-7.92,7.94):
        for a,b in [((x,side*5.34,2.82),(x,side*5,2.55)),((x,side*5,2.55),(x,side*5,.22)),((x,side*5,.22),(x,side*5.27,.1))]:stick('Bajante de cinc','metal',a,b,.052,10)
for x in (-8.67,8.67):
    for side in (-1,1):timber('Remate de hastial','old',(x,0,5.05),(x,side*5.32,2.93),.095,.16)
stick('Cumbrera','roof',(-8.7,0,5.02),(8.7,0,5.02),.085,10,3)
# Fieldstone edges with blocks unevenly reset on damp sides.
for x in (-8.26,8.26):
    for j in range(16):
        box('Sillarejo','masonry',x,-4.5+j*.60,-.245,.23,.58,.25+rng.uniform(-.02,.04),2)
for y in (-4.82,4.82):
    for i in range(27):
        x=-7.94+i*.61
        if (y<0 and -.42<x<2.32) or (y>0 and -3.02<x<-1.01):continue
        box('Sillarejo','masonry',x,y,-.245,.6,.23,.25+rng.uniform(-.02,.04),2)
# Front log crib with crib rails and timber end grain, localized dark bark.
for x in (-7.59,-4.86):
    for y in (-4.48,-3.65):box('Montante leñera','beam',x,y,0,.13,.13,1.48)
for j in range(7):
    for i in range(12-j//3):
        x=-7.45+i*.213+(j%2)*.103+j//3*.08
        y=-4.79+rng.uniform(-.15,.095);z=.12+j*.173
        stick('Leña de abedul','bark',(x,y,z),(x+.025,y+.78,z+.015),rng.uniform(.087,.113),7)
        stick('Testa hendida','split',(x,y-.009,z),(x,y+.005,z),.086,7)
# Changing room occupies west, washing bay before side door to steam chamber.
wall('Tabique de lavado','y',2.93,F,B,0,3.02,[(-1.89,-.62,0,2.21)],'dry',.15)
wall('Tabique de vapor','x',-.3,2.94,8.08,0,3.12,[(3.35,4.60,0,2.18)],'dry',.15)
for x in np.arange(-7.79,8.12,1.27):
    box('Viga de cielo','beam',x,0,2.99,.16,6.29,.19)
box('Cielo de madera','dry',0,0,3.18,16.22,6.34,.14)
def bench(x,y,length,z,m,d=.49):
    for shift in (-length*.39,length*.39):
        for v in (-d*.35,d*.35):box('Pata','beam',x+shift,y+v,0,.11,.075,z)
    for v in (-.17,0,.17):box('Listón de asiento',m,x,y+v,z,length,d/3-.01,.075)
for x,y,l in [(-5.4,2.67,3.65),(-5.39,-2.7,4.05),(.48,2.69,2.27)]:
    bench(x,y,l,.44,'wood')
    # Position racks between reveals, independently of the longer seat below them.
    x,l=((-4.18,2.12) if x<0 and y>0 else (-4.61,1.76) if x<0 else (-.58,.85))
    box('Perchero sobre banco' ,'beam',x,y+(.28 if y>0 else -.28),1.71,l,.075,.15)
    for j in range(6):
        xx=x-l*.42+j*l*.16;sg=1 if y>0 else -1
        stick('Clavija torneada','end',(xx,y+sg*.23,1.73),(xx,y+sg*.07,1.84),.034,9)
        if j in ((1,4) if l>2 else (2,)):
            # A folded towel has front, return and hem. A solid silhouette reads from either aisle.
            cols,rows=8,6
            seed=xx*.68
            verts=[];fs=[]
            for side in (-1,1):
                for row in range(rows):
                    v=row/(rows-1)
                    for i in range(cols):
                        u=i/(cols-1)-.5
                        width=.105+.395*(math.sin(v*1.52)**.59)
                        zz=1.835-(.61+.16*math.cos(seed))*v-.065*abs(u)+.081*math.sin(4*u+seed)*v*v+.013*math.cos(i*1.61)*v
                        fold=.053*math.sin(i*1.53+seed+.48*v)+.013*math.cos(i*.85-2.8*v)
                        xxv=xx+width*u+.042*v*math.sin(seed+v*2.7)
                        yy=y+sg*(.068+fold*(.38+.72*v)-.020*math.sin(v*3)+side*(.018+.016*(1-v)))
                        verts.append((xxv,yy,zz))
            size=rows*cols
            for row in range(rows-1):
                for i in range(cols-1):
                    a=row*cols+i
                    fs.extend([(a,a+1,a+1+cols),(a,a+1+cols,a+cols)])
            front=fs[:]
            fs.extend([tuple(size+j for j in reversed(face)) for face in front])
            loop=list(range(cols))+list(range(2*cols-1,size,cols))+list(range(size-2,size-cols-1,-1))+list(range(size-2*cols,0,-cols))
            for a,b in zip(loop,loop[1:]+loop[:1]):fs.extend([(a,size+a,size+b),(a,size+b,b)])
            if sg>0:fs=[tuple(reversed(f)) for f in fs]
            item('Toalla de lino','linen',verts,fs,2)
            half=(1 if j==4 or xx>0 else 0)*.5
            parts[-1]['cloth_uv']=[(half+.016+.465*i/(cols-1),.98-.95*row/(rows-1)) for _ in range(2) for row in range(rows) for i in range(cols)]
for x in [4.67,6.42]:
    for k in range(2):bench(x,2.05+k*.55,1.72,.47+k*.44,'pale')
for z in (1.41,1.68):box('Respaldo de álamo','pale',5.55,2.93,z,3.54,.12,.17)
# Heater, brick cheeks, riveted ash door, stones resting inside basket, chimney through roof.
heater_start=len(parts)
x,y=7.21,.80
box('Hogar','brick',x,y,0,1.32,1.28,.19,3,True)
box('Estufa de fundición','cast',x,y,.18,1.10,.96,.96,3,True)
for xx in (x-.61,x+.61):box('Carrillo del hogar','brick',xx,y,.17,.19,1.14,.91,3,True)
box('Trasdós de refractario','brick',x,y+.55,.18,1.32,.19,1.46)
box('Registro con cenicero','cast',x,y-.51,.33,.62,.085,.48)
for z in (.38,.72):box('Bisagra de estufa','metal',x-.28,y-.565,z,.135,.06,.045,1)
stick('Maneta del registro','metal',(x+.13,y-.60,.63),(x+.32,y-.60,.63),.028,9)
for i in range(4):
    for j in range(3):
        xx=x-.38+i*.24+rng.uniform(-.04,.04);yy=y-.30+j*.25
        base=rng.uniform(.135,.173)
        v=[];f=[]
        for k,(rr,h) in enumerate([(.66,1.11),(1,1.21),(.68,1.31)]):
            for j in range(7):
                ang=(j+.21*k)*math.tau/7
                v.append((xx+base*rr*math.cos(ang),yy+base*rr*.83*math.sin(ang),h+.025*math.cos(ang+.31)))
        f += [tuple(reversed(range(7))),tuple(range(14,21))]
        for k in range(2):
            for j in range(7):a=k*7+j;b=k*7+(j+1)%7;f+=[(a,b,b+7),(a,b+7,a+7)]
        item('Canto de sauna','stone',v,f,1)
stick('Tubo de humos','cast',(x,y+.28,1.2),(x,y+.28,3.35),.17,14,2)
for zz in (1.55,2.38,3.11):
    stick('Collar del tubo','iron',(x,y+.28,zz),(x,y+.28,zz+.05),.185,12,2)
for dx in (-.35,.35):box('Cerco de puerta','cast',x+dx,y-.53,.31,.043,.082,.55,2)
for zz in (.31,.835):box('Cerco de puerta','cast',x,y-.53,zz,.73,.081,.044,2)
for dx in (-.18,-.07,.04,.15):
    box('Tiro inferior','cast',x+dx,y-.502,.235,.07,.057,.058,2)
stick('Roseta de tiro','iron',(x-.04,y-.572,.58),(x-.04,y-.59,.58),.077,12,2)
box('Chimenea de ladrillo','brick',x,y+.28,3.14,.68,.78,3.35,3,True)
for z in (6.14,6.37):box('Cornisa de chimenea','brick',x,y+.28,z,.82,.92,.115,3)
box('Boca negra','iron',x,y+.28,6.485,.51,.61,.025)
for xx in (x-.32,x+.32):box('Pata de sombrerete','iron',xx,y+.28,6.46,.04,.47,.23)
box('Sombrerete','metal',x,y+.28,6.68,.96,.99,.06)
# Turn firebox toward the aisle between the wash door and the vapor benches.
for part in parts[heater_start:]:
    part['v']=[(x+(vy-y),y-(vx-x),vz) for vx,vy,vz in part['v']]
def pail(x,y,z,r):
    n=14;pts=[]
    for rr,h in [(r*.77,0),(r,.34),(r-.018,.34),(r*.72,.025)]:
        pts += [(x+rr*math.cos(i*2*math.pi/n),y+rr*math.sin(i*2*math.pi/n),z+h) for i in range(n)]
    faces=[(i+j*n,(i+1)%n+j*n,(i+1)%n+(j+1)*n,i+(j+1)*n) for j in range(3) for i in range(n)]
    faces+=[tuple(reversed(range(n))),tuple(range(3*n,4*n))]
    item('Cubo de cinc abocardado','metal',pts,faces,2)
    for i in range(10):
        a,b=[j*math.pi/10 for j in (i,i+1)]
        stick('Asa de alambre','iron',(x+r*math.cos(a),y,z+.31+.21*math.sin(a)),(x+r*math.cos(b),y,z+.31+.21*math.sin(b)),.008,6)
pail(4.21,2.01,.545,.155);pail(5.31,1.7,0,.20);pail(6.78,-1.7,0,.185)
bench(6.26,-2.59,2.5,.51,'old')
for x in (5.24,6.76):
    stick('Tubería a lavamanos','metal',(x,-2.94,.16),(x,-2.94,1.41),.035,9)
    stick('Grifo','metal',(x,-2.94,1.39),(x,-2.68,1.39),.035,9)
    pail(x,-2.57,.585,.234)
box('Placa de la baña','sign',2.88,F-.12,1.65,1.35,.055,.46,2)
# End boards of a slatted duckboard and two folded towels on the changing bench.
for k in range(2):
    for j in range(3):
        box('Toalla doblada','linen',-4.57+k*.43,2.67,.51+j*.037,.40-j*.02,.32,.034,1)
for x in (4.11,4.24,4.37,4.50,4.63,4.76,4.89):
    box('Entarimado de lavado','pale',x,-1.47,.007,.115,.85,.037,1)
for xx in (2.27,3.49):
    for zz in (1.69,2.07):stick('Tornillo de placa','iron',(xx,F-.16,zz),(xx,F-.14,zz),.013,8)


from carpentry import finish
finish(parts)
