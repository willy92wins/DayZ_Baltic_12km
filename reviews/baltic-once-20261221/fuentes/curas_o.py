"""Tosno. Mantener el volumen y la huella de los muebles al sustituir la silueta y los acabados."""
from acabado_o import cambio,cara,nativos
import json
EQUIPO="""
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
"""
def clinica(r):
 s=r/'Scripts'
 reg=dict(parquet=('floor/wood_floor/floor_wood_tb',3.65),tiles=('floor/tiles/tilesbluebadroom_01',1.0),enamel=('metal/metal_white_lightrust',1.86),hardwood=('wood/wood_brown',1.14))
 nativos(s,reg)
 cara(s,('parquet',))
 cambio(s/'materials.py',("        shiny=n in", """        if n=='enamel':
            stages[4]='#(argb,8,8,3)color(1,0.12,0.55,1,SMDI)'
        shiny=n in"""),
 ("        for i,t in enumerate(stages,1):","""        if n=='enamel':body=body.replace('diffuse[]={1,1,1,1}','diffuse[]={0.70,0.83,0.77,1}')
        for i,t in enumerate(stages,1):"""))
 cambio(s/'studio.py',("    lk(t.outputs['Color'],bs.inputs['Base Color'])\n    bump=", """    if n=='enamel':
        mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.70,.83,.77,1)
        lk(t.outputs['Color'],mix.inputs[1]);lk(mix.outputs[0],bs.inputs['Base Color'])
    else:lk(t.outputs['Color'],bs.inputs['Base Color'])
    bump="""))
 cambio(s/'export.py',("            else:solids.append(p)","""            elif res>=10000 and 'fisico' in p:
                vv,ff=p['fisico']
                solids.append(p|dict(v=vv,f=ff))
            else:solids.append(p)"""))
 cambio(s/'palette.py',('tiles=1.2','tiles=1.0,enamel=1.86,parquet=3.65,hardwood=1.14'))
 p=s/'materiales-vanilla.json';t=json.loads(p.read_bytes())
 assert not {x['nombre']for x in t}.intersection(reg)
 t.extend(dict(nombre=n,ruta='dz/structures/data/'+v[0]+'_co.paa')for n,v in reg.items())
 p.write_text(json.dumps(t,indent=2),'utf8')
 p=s/'architecture.py';t=p.read_text('utf8')
 a=t.index('for x in (-7.36,');b=t.index("furniture('Mesa",a)
 cambio(p,(t[a:b],''),
 ("('Foyer','floor'","('Foyer','parquet'"),
 ("(x+dx,y+dy,.035)","(x+dx,y+dy,.225 if n=='Camilla' else .0)"),
 ("-6.98,2.9,2.1,.68,.78,'floor'","-6.98,2.9,2.1,.68,.78,'hardwood'"),
 ("2.9,.75,.98,'floor'","2.9,.75,.98,'hardwood'"),("2.9,.51,.44,'floor'","2.9,.51,.44,'hardwood'"),
 ("'Vitrina esmaltada','tiles',x,.26,.02,1.04,.55,1.65","'Vitrina esmaltada','enamel',x,.26,.0,1.04,.55,1.67"),
 ("x,-.052,.94+j*.22,.89,.02,.018","x,-.079,.94+j*.22,.89,.148,.018"),
 ("'Peldaño archivo','floor'","'Peldaño archivo','hardwood'"),
 ("level+h+.057","level+h+.055"))
 # Se conserva la geometría de la vitrina, su apoyo se completa con un zócalo dibujado.
 cambio(p,("'Vitrina esmaltada','enamel',x,.26,.0,1.04,.55,1.67,2,True)","""'Vitrina esmaltada','enamel',x,.26,.02,1.04,.55,1.65,2,True)
    box('Zócalo de armario','metal',x,.26,0.,1.02,.52,.021,2)"""))
 p=s/'fittings.py'
 cambio(p,("for x in (-7.42,-5.58):","for x in (-7.4202,-5.5798):"),
 ("for y in (-3.01,-2.43):stick('Rueda de camilla','sash',(x,y-.025,.115),(x,y+.025,.115),.098,10)","for y in (-3.0202,-2.4198):stick('Rueda de camilla','sash',(x,y-.025,.109),(x,y+.025,.109),.098,16)"),
 ("(x,-.08,1.175)","(x,-.101,1.178)"),("(x,-.08,1.175+h),.038","(x,-.101,1.178+h),.038"),
 ("(x,-.08,1.175+h),(x,-.08,1.197+h)","(x,-.101,1.178+h),(x,-.101,1.200+h)"))
 p=s/'clinic.py'
 cambio(p,("x,y,.76),.051,12","x,y,.76),.058,16"),
 ("(-8.88,y+dy,.08),(-8.88,y+dy,1.15)","(-8.85,y+dy,.13),(-8.85,y+dy,1.05)"),
 ("(-8.88,y+dy,1.05)","(-8.85,y+dy,1.05)"),
 ("[(4.76,2,4.56),(2.24,2.1,4.09)]","[(4.76,1.56,3.47),(2.24,1.49,3.47)]"),
 ("if p['n']=='Pavimento de curas':","if p['n']=='Archivo suelo':p['m']='parquet'\n        if p['n']=='Pavimento de curas':"),
 ("box('Caja archivo','floor',x,y,z,.42,.33,.31,2)","box('Caja archivo','floor',x,y,z,.42,.33,.31,2)"+EQUIPO))
 cambio(s/'package.py',("solado diagonal, tarima, cristal","solado diagonal, azulejo azul, acero esmaltado, parqué, tarima, cristal"),("pavés, azulejo verde, esmalte","pavés, esmalte"))
