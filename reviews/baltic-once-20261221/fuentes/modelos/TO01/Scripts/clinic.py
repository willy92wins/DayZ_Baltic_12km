def refine(parts,box,stick,prism,item):
    import math, random
    # The wash station moved to the far wall opposite the observation position.
    parts[:]=[p for p in parts if p['n'] not in ('Lavamanos','Borde porcelana','Grifo','Caño')]
    for p in parts:
        if p['n']=='Archivo suelo':p['m']='parquet'
        if p['n']=='Pavimento de curas':p['m']='ceramic'
        if 'zócalo' in p['n'].lower():p['m']='base'
        if p['n']=='Reparación silicato':
            p['m']='cement' if p['v'][0][0]<-.5 else 'brick'
            p['v']=[(x,y-.025,z+.38) for x,y,z in p['v']]
        if p['n']=='Hoja abierta Plaza':
            # Leave clearance and expose raised panels on the inner face.
            pass
    x,y=-8.55,-.77
    profiles=[(.13,.21,.69),(.225,.335,.73),(.32,.43,.86),(.32,.43,.906),(.293,.4,.915),(.265,.362,.873),(.19,.27,.785),(.055,.055,.756)]
    k=24
    vv=[(x+rx*math.cos(j*2*math.pi/k),y+ry*math.sin(j*2*math.pi/k),z) for rx,ry,z in profiles for j in range(k)]
    ff=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(profiles)-1) for j in range(k)]
    item('Lavabo de porcelana','porcelain',vv,ff,2)
    stick('Desagüe','metal',(x,y,.75),(x,y,.76),.058,16)
    stick('Sifón','metal',(x,y,.39),(x,y,.75),.032)
    stick('Retorno de sifón','metal',(x-.4,y,.39),(x,y,.39),.032)
    for dy in (-.18,.18):
        stick('Tubería a la vista','metal',(-8.85,y+dy,.13),(-8.85,y+dy,1.05),.017)
        stick('Grifería','metal',(-8.85,y+dy,1.05),(-8.68,y+dy,1.05),.027)
        stick('Palomilla','sash',(-8.68,y+dy-.054,1.06),(-8.68,y+dy+.054,1.06),.012)
    stick('Mezclador','metal',(-8.70,y-.18,1.06),(-8.70,y+.18,1.06),.023)
    stick('Salida curva','metal',(-8.70,y,1.06),(-8.48,y,1.08),.018)
    stick('Salida curva','metal',(-8.48,y,1.08),(-8.45,y,1.015),.018)
    # First aid wall box, cream door panel, painted medical insignia.
    bx,by=-8.82,-1.23
    box('Botiquín','wood',bx,by,1.41,.2,.61,.58,2)
    box('Tapa botiquín','porcelain',bx+.12,by,1.44,.032,.55,.51,2)
    box('Insignia vertical','red',bx+.14,by,1.55,.006,.071,.26,2)
    box('Insignia horizontal','red',bx+.141,by,1.645,.007,.255,.073,2)
    stick('Cerrojo botiquín','metal',(bx+.149,by-.21,1.65),(bx+.17,by-.21,1.65),.023)
    # Two strips of parquet are used to board a damaged window.
    for z,sl in ((1.38,.14),(1.72,-.09)):
        y=4.72;ax,bx=-4.04,-2.36
        verts=[(x,yy,zz) for yy in (y-.024,y+.024) for x,zz in ((ax,z),(bx,z+sl),(bx,z+sl+.145),(ax,z+.145))]
        item('Ventana condenada','floor',verts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],2)
    # Tie the two render levels through a cast belt and corner masonry.
    for x in (1.02,9.05):
        box('Encuentro del archivo','stucco',x,-.60,3.54,.32,6.53,.27,3,True)
    for x in (-9.05,9.05):
        for y in (-3.86,4.53):box('Guardacanto de esquina','cement',x,y,-.35,.35,.35,.79,3,True)
    for n,c,y,sgn in [('Plaza',-1,-3.86,1),('Servicio',4,4.53,-1)]:
        xx=c-(1.05 if n=='Plaza' else .9)-.055
        for z in (.3,1.25):
            for dz in (0,.74):box('Travesaño hoja','floor',xx+.061,y+sgn*.64,z+dz,.032,1.02,.054,2)
            for dy in (-.505,.505):box('Montante hoja','floor',xx+.062,y+sgn*.64+dy,z,.031,.042,.8,2)
        stick('Manilla','metal',(xx+.08,y+sgn*1.11,1.06),(xx+.15,y+sgn*1.11,1.06),.021)
    for x in (-7.81,-7.42):
        stick('Desagüe radiador','metal',(x,-3.53,.1),(x,-3.53,.25),.027)
    # Ramp porch has a narrow section of wall under the paper archive.
    for x,y,z in [(4.76,1.56,3.47),(2.24,1.49,3.47)]:
        box('Caja archivo','floor',x,y,z,.42,.33,.31,2)
    # Las almohadillas tienen borde curvo sólo en el dibujo. El casco de la camilla mantiene su caja de choque.
    for p in parts:
        if p['n'] not in ('Camilla','Almohadilla'):continue
        xa,ya,za=p['v'][0]
        xb,yb,zb=p['v'][6]
        radio=.056 if p['n']=='Camilla' else .082
        if p['c']:p['fisico']=(p['v'],p['f'])
        vv=[]
        for m,h in [(.016,za),(0.,za+.022),(0.,zb-.023),(.021,zb)]:
            for i,(xx,yy) in enumerate(((xb-radio,yb-radio),(xa+radio,yb-radio),(xa+radio,ya+radio),(xb-radio,ya+radio))):
                for j in range(3):
                    a=i*math.pi/2+j*math.pi/4
                    vv.append((xx+(radio-m)*math.cos(a),yy+(radio-m)*math.sin(a),h))
        ff=[tuple(range(11,-1,-1)),tuple(range(36,48))]
        for i in range(3):
            for j in range(12):
                a=i*12+j
                b=i*12+(j+1)%12
                ff.append((a,b,b+12,a+12))
        p.update(v=vv,f=ff)
    for x in (-7.4202,-5.5798):
        stick('Riostra tubular','metal',(x,-3.0202,.29),(x,-2.4198,.29),.021,8,2)
        for lado in (-1,1):
            y=-2.72+lado*.3002
            stick('Eje de horquilla','metal',(x,y-.041,.109),(x,y+.041,.109),.031,10)
            for s in (-1,1):
                box('Horquilla','metal',x,y+s*.031,.102,.044,.011,.133,1)
            stick('Cuello','metal',(x,y,.224),(x,y,.257),.043,10)
            stick('Anclaje de defensa','metal',(x,y,.674),(x,-2.72+lado*.371,.84),.018,8,2)
    for y in (-3.05,-2.39):
        box('Larguero de bastidor','metal',-6.50,y,.647,2.095,.035,.047,2)
    # Las tomas llegan al zócalo por detrás. Consola del lavabo empotrada en el paramento.
    for dy in (-.18,.18):
        yy=-.77+dy
        stick('Codo del agua','metal',(-8.975,yy,.13),(-8.85,yy,.13),.017,8,2)
        stick('Florón','metal',(-8.88,yy,.13),(-8.835,yy,.13),.041,12)
        box('Escuadra','metal',-8.705,yy,.675,.434,.039,.043,2)
        stick('Tornapunta','metal',(-8.94,yy,.43),(-8.62,yy,.69),.014,8,2)
    stick('Embellecedor','metal',(-8.879,-.77,.39),(-8.84,-.77,.39),.063,12)
    # Ruedas y casquillos del carrito de curas.
    for x in (-8.60,-8.04):
        for y in (-1.65,-1.29):
            stick('Ruedín de carro','sash',(x,y-.018,.061),(x,y+.018,.061),.05,12)
            stick('Cubo de carro','metal',(x,y-.023,.061),(x,y+.023,.061),.018,8)
    for x in (-8.13,-5.75):
        for dx in (-.233,.233):
            box('Puerta de acero lacado','enamel',x+dx,-.024,.095,.452,.024,.685,2)
            side=x+math.copysign(.051,dx)
            box('Tirador','metal',side,-.049,.5,.027,.039,.18,1)
            box('Tirador vitrina','metal',side,-.07,1.04,.02,.061,.16,1)
        for j in range(3):
            box('Faldón de bandeja','enamel',x,-.154,.94+j*.22,.89,.018,.038,1)
    # Expedientes y bandeja del puesto de admisión, fuera de la banda de circulación.
    box('Carpeta de admisión','leather',2.24,-1.39,1.09,.34,.247,.026,1)
    box('Fichas','porcelain',2.245,-1.39,1.116,.324,.233,.021,1)
    box('Tapa','sash',2.24,-1.387,1.137,.338,.246,.005,1)
    box('Etiqueta de lomo','porcelain',2.18,-1.37,1.142,.1,.049,.001,1)
    box('Bandeja de mesa','metal',2.8,-1.3,1.09,.327,.265,.012,1)
    for i in (-1,1):
        box('Testero','metal',2.8+i*.159,-1.3,1.101,.01,.265,.04,1)
    box('Trasera','metal',2.8,-1.17,1.1,.31,.008,.04,1)



