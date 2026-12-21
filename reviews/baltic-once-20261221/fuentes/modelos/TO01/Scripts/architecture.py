"""Architecture in Blender meters. Each convex solid carries its drawing and physical role."""
from pathlib import Path
import math,json
R=Path(__file__).resolve().parents[1]
parts=[]
CUBE=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def item(name,mat,v,f=CUBE,tier=3,solid=False,road=False):
    parts.append(dict(n=name,m=mat,v=v,f=f,l=tier,c=solid,r=road))
def prism(name,mat,x1,y1,x2,y2,bottom,top,tier=3,solid=False,road=False):
    xy=[(x1,y1),(x2,y1),(x2,y2),(x1,y2)]
    def value(z,i):return z[i] if isinstance(z,(tuple,list)) else z
    item(name,mat,[(x,y,value(z,i)) for z in (bottom,top) for i,(x,y) in enumerate(xy)],tier=tier,solid=solid,road=road)
def box(n,m,x,y,z,w,d,h,l=3,c=False,r=False):
    prism(n,m,x-w/2,y-d/2,x+w/2,y+d/2,z,z+h,l,c,r)
def stick(n,m,a,b,r=.04,k=8,tier=1):
    import numpy as np
    a,b=np.array(a),np.array(b);axis=b-a;axis=axis/np.linalg.norm(axis)
    s=np.cross(axis,[1,0,0] if abs(axis[0])<.8 else [0,1,0]);s/=np.linalg.norm(s);t=np.cross(axis,s)
    pts=[list(p+r*(s*math.cos(j*2*math.pi/k)+t*math.sin(j*2*math.pi/k))) for p in (a,b) for j in range(k)]
    fs=[(0,j+1,j) for j in range(1,k-1)]+[(k,k+j,k+j+1) for j in range(1,k-1)]+[(j,(j+1)%k,(j+1)%k+k,j+k) for j in range(k)]
    item(n,m,pts,fs,tier)
def wall(n,axis,fixed,start,end,z1,z2,gaps,material='stucco',depth=.27):
    def seg(a,b,z,h):
        if b-a<.0001 or h-z<.0001:return
        if axis=='x':box(n,material,(a+b)/2,fixed,z,b-a,depth,h-z,c=True)
        else:box(n,material,fixed,(a+b)/2,z,depth,b-a,h-z,c=True)
    cursor=start
    for a,b,lo,hi in sorted(gaps):
        seg(cursor,a,z1,z2);seg(a,b,z1,lo);seg(a,b,hi,z2);cursor=b
    seg(cursor,end,z1,z2)
def window(n,axis,fixed,a,b,lo,hi,blocks=False):
    def beam(m,t,z,w,h,depth,tier=2):
        if axis=='x':box(n,m,t,fixed,z,w,depth,h,tier)
        else:box(n,m,fixed,t,z,depth,w,h,tier)
    beam('block' if blocks else 'glass',(a+b)/2,lo,b-a,hi-lo,.055,3)
    if blocks:
        beam('cement',(a+b)/2,lo-.075,b-a+.18,.075,.39)
        for t in (a,b):beam('sash',t,lo,.05,hi-lo,.12)
    else:
        for t in (a,(a+b)/2,b):beam('wood',t,lo,.066,hi-lo,.125)
        for h in (lo,lo+(hi-lo)*.62,hi-.07):beam('wood',(a+b)/2,h,b-a,.07,.125)
        beam('cement',(a+b)/2,lo-.08,b-a+.24,.08,.42)
# Ground footprints and ramps matching the triangulated survey surface.
for n,m,x1,x2,y1,y2 in [('Foyer','parquet',-9.16,9.16,-3.86,3.95),('Service slab left','cement',-9.16,3.1,3.95,4.55),('Service slab right','cement',4.9,9.16,3.95,4.55),('Entrance bridge','cement',-2.05,.05,-5.2,-3.86)]:
    prism(n,m,x1,y1,x2,y2,-.37,0,solid=True,road=True)
survey=json.loads((R/'Scripts'/'Cotas.json').read_text(encoding='utf-8-sig'))
for i0 in (0,32):
    grid=survey['vertices'][i0:i0+32]
    for i in range(3):
        for j in range(7):
            a,b,c,d=[grid[t] for t in (i*8+j,(i+1)*8+j,(i+1)*8+j+1,i*8+j+1)]
            if a[2]>d[2]:a,b,c,d=d,c,b,a
            pts=[(x,y,h) for x,h,y in (a,b,c,d)]
            item('Umbral','cement',[(x,y,-.37) for x,y,z in pts]+pts,tier=3,solid=True,road=True)
# Building enclosure
front=-3.86;back=4.53;west=-9.05;east=9.05
wall('Calle','x',front,west,east,-.35,3.65,[(-8.57,-3.25,1.05,2.77),(-2.05,.05,0,2.55),(2,3.3,1,2.63),(5.15,6.45,1,2.63)])
window('Cristalera','x',front,-8.57,-3.25,1.05,2.77,True)
for a in (2,5.15):window('Espera','x',front,a,a+1.3,1,2.63)
wg=[(-2.9,-1.62,1.05,2.64),(.55,2.15,1.05,2.64)]
for x in (west,east):
    wall('Testero','y',x,front,back,-.36,3.65,wg)
    for a,b,l,h in wg:window('Testero','y',x,a,b,l,h)
bg=[(-7.15,-5.7,1,2.65),(-3.9,-2.45,1,2.65),(-.7,.8,1,2.65),(3.1,4.9,-.35,2.55),(6.1,7.44,1,2.65)]
wall('Patio','x',back,west,east,-.35,3.65,bg)
for a,b,l,h in bg:
    if l>0:window('Patio','x',back,a,b,l,h)
# The wing, two treatment rooms opening onto lobby and north corridor.
wall('Separación curas','y',-3.04,front,back,0,3.55,[(-1.48,-.25,0,2.3),(2.03,3.22,0,2.3)],'lime',.15)
wall('Consultas','x',.7,west,-3.04,0,3.55,[],'lime',.16)
for k in [(west+.16,(front+.7)/2, .045,4.29),(-6.07,.59,5.9,.05),(-6.03,front+.16,5.97,.04)]:
    x,y,w,d=k;box('Alicatado','tiles',x,y,.04,w,d,1,2)
box('Pavimento de curas','tiles',-6.02,-1.51,.002,5.82,4.37,.009,3)
# Treatment table and clinical equipment
def furniture(n,x,y,w,d,h,mat):
    box(n,mat,x,y,h,w,d,.11,2,True)
    for dx in (-w*.43,w*.43):
        for dy in (-d*.38,d*.38):stick('Patas','metal',(x+dx,y+dy,.225 if n=='Camilla' else .0),(x+dx,y+dy,h),.033)
furniture('Camilla',-6.5,-2.72,2.14,.79,.69,'leather')
for dy in (-.37,.37):stick('Barandilla camilla','metal',(-7.63,-2.72+dy,.84),(-5.38,-2.72+dy,.84),.025)
furniture('Mesa de consulta',-6.98,2.9,2.1,.68,.78,'hardwood')
for x in (-8.13,-5.75):
    box('Vitrina esmaltada','enamel',x,.26,.02,1.04,.55,1.65,2,True)
    box('Zócalo de armario','metal',x,.26,0.,1.02,.52,.021,2)
    box('Vitrina puertas','sash',x,-.029,.86,.91,.03,.69,1)
    for j in range(3):box('Bandeja','metal',x,-.079,.94+j*.22,.89,.148,.018,1)
box('Lavamanos','tiles',-3.51,-3.22,.74,.72,.64,.19,2,True)
for x in (-3.81,-3.21):box('Borde porcelana','lime',x,-3.22,.93,.055,.6,.07,1)
stick('Grifo','metal',(-3.48,-3.48,.93),(-3.48,-3.48,1.23),.022)
stick('Caño','metal',(-3.48,-3.48,1.22),(-3.48,-3.27,1.22),.022)
for x in [-8.35+i*.16 for i in range(8)]:box('Radiador','wood',x,-3.64,.15,.09,.16,.63,1)
furniture('Mostrador de admisión',1.8,-1.4,2.9,.75,.98,'hardwood')
box('Frente recepción','wood',1.8,-1.76,.05,2.8,.06,.93,2)
for y in (1.55,2.73):
    furniture('Banco de espera',-.83,y,2.9,.51,.44,'hardwood')
    box('Respaldo banco','wood',-.83,y+.24,.52,2.83,.07,.32,2)
# Archive tower at east; stairs against east side climb south to upper landing
L=1.02;right=9.05;fy=-3.86;by=2.65;level=3.47
prism('Archivo suelo','floor',L,fy,right,-2.04,level-.18,level,solid=True,road=True)
prism('Archivo suelo','floor',L,-2.04,7.26,by,level-.18,level,solid=True,road=True)
wg=[(2.15,3.13,4.08,6.22),(4.5,5.48,4.08,6.22),(6.85,7.83,4.08,6.22)]
wall('Archivo fachada','x',fy,L,right,3.65,6.86,wg)
for a,b,l,h in wg:window('Ventana de archivo','x',fy,a,b,l,h)
for x in (L,right):
    gaps=[(-1.3,-.05,4.16,6.11)]
    wall('Archivo testero','y',x,fy,by,3.62,6.86,gaps)
    window('Ventana lateral','y',x,-1.3,-.05,4.16,6.11)
wall('Archivo patio','x',by,L,right,3.62,6.86,[(2,3.55,4.2,6.1)])
window('Archivo patio','x',by,2,3.55,4.2,6.1)
for i in range(20):
    y=3.66-i*.295;h=(i+1)*level/20
    prism('Peldaño archivo','hardwood',7.46,y-.295,8.85,y,0,h,solid=True,road=True)
    if i%4==0:stick('Balaustre','metal',(7.39,y,h),(7.39,y,h+.87),.024)
stick('Pasamanos','wood',(7.39,3.66,1.04),(7.39,-2.18,4.35),.043,tier=2)
for x in (2.12,4.51,6.14):
    for h in (.18,.72,1.25,1.8):
        box('Estante archivo','floor',x,2.18,level+h,1.47,.54,.055,2)
        for j in range(7):box('Expedientes','leather' if j%3 else 'cement',x-.57+j*.17,2.14,level+h+.055,.13,.34,.31+.02*(j%3),1)
    for dx in (-.71,.71):box('Pie archivador','metal',x+dx,2.17,level,.045,.51,2,2)
# Sheet roofs incl separate ridge seam and verge
def roof(n,x1,x2,y1,y2,h,rise):
    ym=(y1+y2)/2
    for a,b,h1,h2 in ((y1,ym,h,h+rise),(ym,y2,h+rise,h)):
        base=[h1,h1,h2,h2];prism(n,'roof',x1,a,x2,b,base,[q+.12 for q in base],solid=True)
        for i in range(round((x2-x1)/.61)):
            x=x1+.22+i*.61
            stick('Junta alzada','metal',(x,a,h1+.132),(x,b,h2+.132),.015,5)
    stick('Cumbrera','metal',(x1,ym,h+rise+.12),(x2,ym,h+rise+.12),.065,8,2)
    for y in (y1,y2):stick('Canalón','metal',(x1,y,h-.024),(x2,y,h-.024),.075,8,2)
roof('Cubierta curas',-9.43,1.1,-4.18,4.89,3.59,.66)
roof('Cubierta patio',1,9.38,2.67,4.86,3.55,.18)
roof('Cubierta archivo',.77,9.42,-4.12,2.98,6.78,.76)
# cover gable space by filling above wall slopes 
for x,y1,y2,h,peak in [(-9.055,-4.18,4.89,3.60,.66),(1.02,-4.12,2.98,6.78,.76),(9.05,-4.12,2.98,6.78,.76)]:
    for a,b,ha,hb in ((y1,(y1+y2)/2,h+.03,h+peak),((y1+y2)/2,y2,h+peak,h+.03)):
        prism('Faldón testero','stucco',x-.08,a,x+.08,b,h-.04,[ha,ha,hb,hb],solid=True)
# Plinth decay and brick repairs close to downspouts
for x in (-8.95,8.69):
    stick('Bajante','metal',(x,-4.055,.33),(x,-4.055,3.61),.077,10,2)
    stick('Codo','metal',(x,-4.055,.34),(x,-4.26,.19),.077,10,2)
    for z in (.85,2.7):box('Abrazadera','sash',x,-4.06,z,.202,.16,.04,1)
for start,rows in [(-8.85,[(0,4),(0,6),(1,5),(2,5),(2,3)]),(.45,[(0,4),(1,5),(1,3)]),(7.3,[(0,5),(0,7),(2,7),(3,6),(4,7),(5,6)])]:
    for i,(lo,hi) in enumerate(rows):
        for j in range(lo,hi):
            box('Reparación silicato','cement',start+j*.22+(i%2)*.07,-4.007,.06+i*.098,.21,.03,.089,1)
# porch and sign
for x in (-2.47,.48):box('Pilar marquesina','cement',x,-5.59,-.34,.235,.25,3.25,3,True)
prism('Marquesina','metal',-2.75,-5.92,.94,-3.77,[2.82,2.82,2.99,2.99],[2.94,2.94,3.11,3.11],solid=True)
for x in (-2.5,-1.45,-.4,.63):stick('Correa','wood',(x,-5.8,2.8),(x,-3.89,2.96),.072,4,2)
for x in (2.87,5.15):box('Poste servicio','wood',x,5.72,-.34,.14,.14,3.06,2,True)
prism('Velo de carga','metal',2.62,4.57,5.38,5.97,[2.89,2.89,2.66,2.66],[2.97,2.97,2.74,2.74])
for n,axis,c,y,w in [('Plaza','x',-1,front,2.1),('Carga','x',4,back,1.8)]:
    for dx in (-1,1):box('Jamba '+n,'wood',c+dx*(w/2+.065),y,-.12,.13,.35,2.64,3,True)
    box('Dintel '+n,'wood',c,y,2.52,w+.26,.35,.15,3,True)
    box('Hoja abierta '+n,'wood',c-w/2-.055,y+(.64 if n=='Plaza' else -.64),.02,.08,1.29,2.37,2,True)
box('Placa esmaltada','sign',.83,-4.033,1.91,1.22,.035,.305,3)
for dx in (-.53,.53):
    for z in (1.95,2.18):stick('Tornillo','metal',(.83+dx,-4.05,z),(.83+dx,-4.064,z),.012,8)


from fittings import finish
finish(box,stick,prism,item)
for p in parts:
    if p['m'] in ('glass','block'):p['c']=True
from clinic import refine
refine(parts,box,stick,prism,item)



