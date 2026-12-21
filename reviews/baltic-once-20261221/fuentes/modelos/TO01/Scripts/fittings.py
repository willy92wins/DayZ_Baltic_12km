# Finishing work in model coordinates, appended to the architecture mesh list.
def finish(box,stick,prism,item):
    import math
    # Damp plinth courses stop at each entry. A shadow line above the concrete base.
    for y,runs in ((-4.01,[(-9.13,-2.14),(.14,9.13)]),(4.675,[(-9.13,3.01),(4.99,9.13)])):
        for a,b in runs:
            box('Bandó zócalo','cement',(a+b)/2,y,-.35,b-a,.047,.73,3)
            box('Albardilla del zócalo','cement',(a+b)/2,y,.38,b-a,.065,.038,2)
    for x in (-9.20,9.20):
        box('Zócalo testero','cement',x,.34,-.35,.043,8.52,.73,3)
    for x,y,z in [(-7.12,.31,4.14),(4.85,-2.62,7.0)]:
        box('Ventilación','brick',x,y,z,.47,.42,.71,2)
        box('Collarín','metal',x,y,z+.12,.70,.64,.06,2)
        box('Remate de ventilación','metal',x,y,z+.67,.60,.56,.054,2)
        for dx in (-.18,.18):
            stick('Pletina','metal',(x+dx,y,z+.72),(x+dx,y,z+.83),.016)
        prism('Sombrerete','metal',x-.39,y-.32,x+.39,y+.32,[z+.84,z+.84,z+.79,z+.79],[z+.88,z+.88,z+.83,z+.83],2)
    for x,y in [(-6.02,-1.13),(-4.86,2.4),(-1.35,-1.4)]:
        stick('Cable lámpara','sash',(x,y,3.9),(x,y,2.98),.009,6)
        stick('Portalámparas','cement',(x,y,2.99),(x,y,2.86),.058,10)
        seg=16
        verts=[(x+r*math.cos(j*2*math.pi/seg),y+r*math.sin(j*2*math.pi/seg),z) for r,z in [(.041,2.88),(.175,2.81),(.25,2.74),(.246,2.72),(.055,2.79)] for j in range(seg)]
        faces=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(4) for j in range(seg)]
        item('Pantalla esmaltada','sash',verts,faces,2)
        stick('Difusor','lime',(x,y,2.735),(x,y,2.78),.083,12)
    for x in (-7.4202,-5.5798):
        for y in (-3.0202,-2.4198):stick('Rueda de camilla','sash',(x,y-.025,.109),(x,y+.025,.109),.098,16)
    box('Almohadilla','leather',-7.22,-2.72,.80,.46,.64,.10,2)
    for dx in (-.51,.51):box('Cincha','sash',-6.46+dx,-2.72,.803,.055,.78,.019,1)
    for i in range(5):
        h=.19+(i%3)*.035
        x=-5.99+i*.12
        stick('Frasco','leather',(x,-.101,1.178),(x,-.101,1.178+h),.038,8)
        stick('Tapón','cement',(x,-.101,1.178+h),(x,-.101,1.200+h),.027,8)
    for h in (.24,.77):
        box('Carro de instrumental','metal',-8.32,-1.47,h,.65,.46,.035,2)
    for dx in (-.28,.28):
        for dy in (-.18,.18):stick('Pie del carro','metal',(-8.32+dx,-1.47+dy,.06),(-8.32+dx,-1.47+dy,.86),.015)
    # Rain streaking beside the downpipe, chipped edges.
    import random
    gen=random.Random(67)
    for x0 in (-8.93,8.68):
        for j in range(12):
            x=x0+gen.uniform(-.135,.13);z=gen.uniform(.26,.65);width=gen.uniform(.009,.051)
            item('Coulure du zinc','cement',[(x-width,-4.005,z),(x+width,-4.005,z),(x+width*.5,-4.005,z+gen.uniform(.22,.85))],[(0,1,2)],1)



