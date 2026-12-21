def refine(parts,box,stick,prism,item):
    import math, random
    # The wash station moved to the far wall opposite the observation position.
    parts[:]=[p for p in parts if p['n'] not in ('Lavamanos','Borde porcelana','Grifo','Caño')]
    for p in parts:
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
    stick('Desagüe','metal',(x,y,.75),(x,y,.76),.051,12)
    stick('Sifón','metal',(x,y,.39),(x,y,.75),.032)
    stick('Retorno de sifón','metal',(x-.4,y,.39),(x,y,.39),.032)
    for dy in (-.18,.18):
        stick('Tubería a la vista','metal',(-8.88,y+dy,.08),(-8.88,y+dy,1.15),.017)
        stick('Grifería','metal',(-8.88,y+dy,1.05),(-8.68,y+dy,1.05),.027)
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
    for x,y,z in [(4.76,2,4.56),(2.24,2.1,4.09)]:
        box('Caja archivo','floor',x,y,z,.42,.33,.31,2)


