from oficio_v import *
def editar(d,cut,swap):
 p=d/'lyceum.py'
 swap(p,
 ("-5.24,-3.45,floor","-5.24,-3.03,floor"),
 ("3.55,4.45,floor","3.27,4.45,floor"),
 ("3.27-(i+1)*.32","3.27-(i+1)*.30"),
 ("-8.94,y+.32","-8.94,y+.30"),
 ("-10.08,y+.301","-10.08,y+.281"),
 ("-11.22,-3.45,-8.94","-11.22,-3.03,-8.94"),
 ("'y',1.13,-3.86,1.48","'y',1.305,-3.87,1.48"),
 ("'y',-3.68,-3.87,1.55","'y',-4.135,-3.87,1.55"),
 ("'x',1.55,-8.27,-3.68","'x',1.55,-8.27,-4.135"),
 ("(-5.65,-4.02","(-6.11,-4.56"),
 ("(6.2,-3.853,9.95","(6.28,-3.853,9.78"),
 ("        if door:\n","        if n=='Testero biblioteca' and lev==0:gaps=[(-.36,1.03,2.38,3.148),(2.12,3.48,.96,2.99)]\n        if door:\n"))
 # Dejamos el agujero únicamente donde sube el tramo. El borde de la galería queda tras el peto.
 cut(p,'for x in (-11.24,-8.92):','# Windows and doors',"slab('Faja de galería',-8.94,-8.3,-3.03,3.27,floor)\n")
 cut(p,"    box('Pizarra'","# Separate canopies")
 cut(p,'for x in (-3.04,-2.40,-1.76):','for x in (-5.85,8.45):')
 cut(p,'    for x in (2.87,7.63):','    for x,y,w,d in ((6.28')
 cut(p,'    for x,y in ((3.45,-2.61)','\n# Quoins close')
def filtrar(n,q):
 return n not in ('Hoja abierta','Panel moldurado','Manilla')
def detalle(t):
 paso(t,'Jardín','x',-4,-1.225,1.225,2.65,'paint',-1)
 paso(t,'Patio','x',4.45,4.9,7.1,2.65,'paint',1)
 for x in (-11.202,-8.987):baranda(t,(x,3.24,.14),(x,-3.03,3.60),pas='oak')
 baranda(t,(-8.865,-3.008,3.60),(-8.865,3.30,3.60),1.061,pas='oak')
 baranda(t,(-11.319,3.317,3.60),(-8.865,3.317,3.60),1.061,pas='oak')
 # Cubre el encuentro del escalón con el muro sin tapar la ventana. No cerrar el giro superior.
 t.box('Rodapié de rellano','oak',(-8.87,.13,3.682),(.1,6.248,.164),solid=True)
 t.box('Rodapié de galería','oak',(-10.09,3.33,3.682),(2.43,.104,.164),solid=True)
 # Dos aulas. Los libros originales están verticales en el P3D. La tapa con el título mira a Z+ del motor.
 p=t.prop
 for l,z in enumerate((0.,3.60)):
  p('blackboard',11.191,-.61,z,90)
  p('school_clock',11.298,-.47,z+2.55,90)
  p('school_map',11.30,1.139,z+1.013,90)
  p('wall_board_02' if l==0 else 'wall_board_03',-4.255,.821,z+1.133,-90)
  p('radiator',2.915,-3.697,z+.095,180)
  p('radiator',7.61,-3.697,z+.095,180)
  for j,(x,y)in enumerate(((3.84,-2.474),(3.84,-.193),(5.925,-2.474),(5.925,-.193),(8.031,-2.474),(8.031,-.193))):
   dx=.051*sin(14*j+l*1.832)
   h=p('student_desk',x+dx,y,z,-90+2.7*sin(j*4+l))
   for side in (-1,1):
    if (j,l,side)in ((0,0,-1),(3,1,1)):continue
    corr=.157 if j==3 and side==1 else 0
    p('student_chair',x+dx-.768-corr,y+side*.407+.018*cos(j+l),z,-90+4*sin(j+l+side)+corr*117)
   if (j+l)%2==0:
    p('dz/gear/books/book_kniga.p3d',x+dx+.017,y+(.355 if j!=4 else -.354),h,(-80-11*j+l*57)%360,pitch=-90,tier=2)
  h=p('teacher_desk',9.416,2.401,z,90)
  p('office_chair',10.336,2.354,z,84)
  if l:p('desk_globe',9.485,2.989,h,31)
  else:p('dz/gear/books/book_kniga.p3d',9.349,2.829,h,94,pitch=-90)
  # Las librerías miran hacia el lector. Puertas contra el lateral ciego, fuera de la llegada.
  for x in (-7.705,-6.719):p('library_a',x,1.301,z,180)
  p('library_a',-4.388,-2.934,z,-90)
  p('desk_office',-6.282,-2.422,z,0)
  p('office_chair',-6.149,-1.653,z,8)
  for x in (4.38,8.52):
   p('fluor_lamp',x,-.69,z+3.095)
   for yy in (-1.327,-.143):t.rod('Suspensor de tubo','iron',(x,yy,z+3.2),(x,yy,z+(3.42 if not l else 3.58)),.012,8,tier=2)
 for j,x in enumerate((-1.264,-.855,-.446)):p('locker_closed_blue_v'+str(j+1),x,4.012,0)
 t.datos.append(dict(derrame_pasillo_antes=.64,desembarco=5.24-.13-3.03,tabique=1.305-.08,jamba=1.225))
