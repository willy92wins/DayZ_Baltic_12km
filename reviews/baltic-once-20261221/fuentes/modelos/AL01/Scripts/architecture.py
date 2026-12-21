"""Colmenar del sur. X hacia la derecha, Y hacia el fondo, Z arriba (Blender)."""
from formas import *
import numpy as np
rng=np.random.default_rng(140)
ground=[];faces=[]
for line in (R/'Scripts/Solar.obj').read_text().splitlines():
    if line.startswith('o ') and line!='o Terreno' and ground:break
    if line.startswith('v '):
        x,h,y=map(float,line.split()[1:]);ground.append([x,y,h])
    if line.startswith('f '):faces.append([int(i)-1 for i in line.split()[1:]])
def terrain(x,y):
    # Barycentric evaluation on the actual terrain triangles used by the template.
    for face in faces:
        a,b,c=np.array([ground[i] for i in face]);u,v=np.linalg.solve(np.stack([(b-a)[:2],(c-a)[:2]],axis=1),[x-a[0],y-a[1]])
        if min(u,v,1-u-v)>-1e-6:return float(a[2]+(b[2]-a[2])*u+(c[2]-a[2])*v)
    return -.03+.0038*x-.0032*y
def leg(x,y,dx,dy):
    # Flat sawn feet independently fitted at their four contact corners.
    v=[(x+sx*.047,y+sy*.052,terrain(x+sx*.047,y+sy*.052)) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    v += [(xx+dx,yy+dy,.395) for xx,yy,z in v]
    # Select the outer diagonal of each mildly twisted quadrilateral.
    fs=[]
    arr=np.array(v)
    for a,b,c,d in CUBE:
        first=np.cross(arr[b]-arr[a],arr[c]-arr[a])
        if np.dot(first,arr[d]-arr[a])>1e-12:fs.extend([(a,b,d),(b,c,d)])
        else:fs.extend([(a,b,c),(a,c,d)])
    item('Pata abierta de caballete','wood',v,fs,solid=True)
for xmin,xmax in [(-3.29,-.68),(.68,2.52)]:
    mid=(xmin+xmax)/2;wide=xmax-xmin
    for end in (-1,1):
        x=mid+end*(wide/2-.17)
        for side in (-1,1):
            y=side*.382;leg(x,y,-end*.07,-side*.126)
        box('Cabeza de caballete','grey',x-end*.07,0,.345,.115,.68,.088,c=True)
        for side in (-1,1):
            stick('Clavija antigua','iron',(x-end*.07,side*.341,.39),(x-end*.07,side*.35,.39),.015,8)
    for side in (-1,1):
        box('Carrera longitudinal','wood',mid,side*.235,.409,wide,.125,.095,c=True)
    for i in range(3):box('Tabla de bancada','grey',mid,(i-1)*.208,.502,wide-.012,.204,.043,c=True)
# Handholds have a real inset face and bevelled ends. Hue and grain continue across the routed opening.
def grip(x,y,z,w,h,m):
    recess=.020;yy=y+.034;dx=w/2;g=.101;k=.015;q=.031
    box('Tablero bajo el asa',m,x,y+.019,z,w,.038,h-q-.021)
    box('Canto superior de cajón',m,x,y+.019,z+h-.020,w,.038,.020)
    for sign in (-1,1):
        x1=x+sign*g;x2=x+sign*dx
        box('Hombro de la empuñadura',m,(x1+x2)/2,y+.019,z+h-q-.022,abs(x2-x1),.038,q+.003)
    z0=z+h-q-.021;z1=z+h-.020
    # Back and narrow brow of cut, with angled cheeks that catch skylight.
    box('Fondo tallado del asidero',m,x,yy+.001,z0,.202,.007,z1-z0)
    for sign in (-1,1):
        xx=x+sign*g
        pts=[(xx,y,z0),(xx,y,z1),(xx-sign*k,yy,z1-.004),(xx-sign*k,yy,z0+.005)]
        item('Bisel del asa','wood',pts,[(0,1,2,3) if sign>0 else (3,2,1,0)],1)
def hive(x,y,w,d,h,mat,index,angle):
    start=len(parts);bottom=.545
    box('Piso del nido','wood',x,y,bottom,w+.024,d+.024,.035,c=True)
    z=bottom+.035
    entry=.044
    box('Fondo de piquera','iron',x,y-d/2+.066,z,.223,.022,entry,2)
    for side in (-1,1):
        sw=(w-.223)/2
        box('Cierre lateral de piquera',mat,x+side*(.223+sw)/2,y,z,sw,d,entry,2)
    box('Taco posterior del piso',mat,x,y+.0385,z,.223,d-.077,entry,3)
    z+=entry
    # The recessed core carries simplified physical geometry; shell remains visible on lower LODs.
    box('Cuerpo estructural',mat,x,y+.002,z,w-.058,d-.082,h,c=True)
    courses=4 if index in (0,3) else 3; step=h/courses
    for j in range(courses):
        zz=z+j*step;mh=step-.0018
        if j==courses-1 or (j==1 and index in (0,3)):grip(x,y-d/2,zz,w,mh,mat)
        else:box('Tablón frontal',mat,x,y-d/2+.019,zz,w,.038,mh)
        box('Tablón trasero',mat,x,y+d/2-.018,zz,w,.036,mh)
        for side in (-1,1):
            box('Testero de duela',mat,x+side*(w/2-.014),y,zz,.029,d-.07,mh)
            for k in (0,1):
                # Alternating end-grain comb joints over each front corner.
                box('Diente de ensamble','wood',x+side*(w/2-.014),y-d/2-.001,zz+mh*(.18+.46*k),.029,.009,.028,1)
            stick('Clavo de testa','iron',(x+side*(w/2-.047),y-d/2+.003,zz+.044),(x+side*(w/2-.047),y-d/2-.004,zz+.044),.006,7,1)
    box('Tabla de vuelo','wood',x,y-d/2-.061,bottom+.024,.30,.156,.020,2)
    for side in (-1,1):box('Oreja de vuelo',mat,x+side*.151,y-d/2-.061,bottom+.025,.018,.152,.036,2)
    roof=z+h;rise=[.078,.034,.055,.070,.042][index];half=w/2+.039;front=y-d/2-.034;rear=y+d/2+.034
    for side in (-1,1):
        xx1,xx2=(x-half,x) if side<0 else (x,x+half)
        high=[roof,roof+rise,roof+rise,roof] if side<0 else [roof+rise,roof,roof,roof+rise]
        # Timber packing, folded metal pan and deep eave lip.
        prism('Falso faldón de madera','grey',xx1,front+.011,xx2,rear-.011,roof-.015,[v+.007 for v in high],solid=True)
        prism('Cubierta de cinc','tin',xx1,front,xx2,rear,[v+.007 for v in high],[v+.018 for v in high])
        box('Dobladillo de alero','tin',x+side*half,y,roof-.018,.012,rear-front,.037,2)
        for yy in (front,rear-.009):
            prism('Goterón de testero','tin',xx1,yy,xx2,yy+.010,[v-.008 for v in high],[v+.018 for v in high],2)
        for xx in (x+side*half*.24,x+side*half*.82):
            zz=roof+rise*(1-abs(xx-x)/half)
            stick('Clavo de zinc',( 'iron'),(xx,front+.003,zz+.002),(xx,front-.004,zz+.002),.008,8,1)
    stick('Pliegue de cumbrera','tin',(x,front,roof+rise+.018),(x,rear,roof+rise+.018),.009,7,2)
    if index==1:
        v=[];n=11
        radii=rng.uniform(.88,1.10,n)
        for lev,scale,shift in [(0,.75,0),(.044,1,.005),(.098,.86,.002),(.125,.48,-.032)]:
            for i,f in enumerate(radii):
                t=i*math.tau/n;v.append((x+shift+.162*scale*f*math.cos(t),y+.015+.115*scale*f*math.sin(t),roof+rise+.010+lev+(.008*math.sin(t*3)+.005*math.cos(t) if lev else -rise*abs(shift+.162*scale*f*math.cos(t))/half)))
        fs=[tuple(reversed(range(n))),tuple(range(3*n,4*n))]+[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(3) for i in range(n)]
        item('Lastra de granito','stone',v,fs,3)
    if index==4:
        box('Parche galvanizado','tin',x+.123,y-d/2-.003,roof-.188,.216,.009,.168,2)
        for dx in (-.089,.084):
            for dz in (.018,.143):
                stick('Remache de reparación','iron',(x+.123+dx,y-d/2-.001,roof-.188+dz),(x+.123+dx,y-d/2-.012,roof-.188+dz),.007,8)
    # The oil paint is a submillimetre cutout finish over the original vanilla board.
    # Only the outer elevations are coated, with the recess and cut edges left raw.
    if mat in ('blue','ochre','green'):
        for original in list(parts[start:]):
            if original['m']!=mat:continue
            original['m']='wood'
            if original['n'] in ('Cuerpo estructural','Fondo tallado del asidero'):continue
            for face in original['f']:
                vs=np.array([original['v'][j] for j in face])
                normal=np.cross(vs[1]-vs[0],vs[2]-vs[0]);normal/=np.linalg.norm(normal)
                center=vs.mean(axis=0)
                if (normal[1]<-.96 and center[1]<y-d/2+.011) or (normal[1]>.96 and center[1]>y+d/2-.011) or (abs(normal[0])>.96 and abs(center[0]-x)>w/2-.003):
                    item('Vestigios de pintura al aceite',mat,(vs+normal*.0009).tolist(),[tuple(range(len(vs)))],original['l'])
    ca,sa=math.cos(angle),math.sin(angle)
    for p in parts[start:]:
        p['v']=[(x+(a-x)*ca-(b-y)*sa,y+(a-x)*sa+(b-y)*ca,c) for a,b,c in p['v']]
for i,(x,y,w,d,h,m,ang) in enumerate([(-2.87,.012,.65,.59,.773,'grey',-.015),(-2.01,-.015,.65,.65,.65,'blue',.018),(-1.15,.016,.69,.60,.665,'ochre',-.027),(1.15,-.014,.68,.65,.73,'green',.021),(2.02,.024,.68,.595,.69,'grey',-.031)]):
    hive(x,y,w,d,h,m,i,ang)
