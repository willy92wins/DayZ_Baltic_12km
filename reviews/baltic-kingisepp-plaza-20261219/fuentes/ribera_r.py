"""Plaza de barrio, salida de reparto y paseo alto de ribera."""
from oficios_r import *
def banderola(m):
 # El larguero apoya en el paño de ladrillo x=-12 entre la hoja y la pilastra.
 f=m.en('Camino al almacén',-12.907,-4.422,2.087)
 f.box(.826,.936,-.124,.124,.063,.723,'verdeK','iron')
 f.box(-.803,.871,-.031,.037,.365,.437,'hierroK','iron')
 hierro(f,0,0.,1.372,.459,'salida',esp=.071)
 f.box(-.676,.676,-.027,.028,-.221,.221,None,'metalplate')
 for x in (-.486,.486):f.box(x-.018,x+.018,-.016,.016,.218,.38,'hierroK')
 if m.lod<=2:
  f.beam((.845,0.,.696),(.386,0.,.414),.044,.045,'colaK',ends=False)
  f.box(-.716,.716,-.089,.091,.231,.258,'cobreK')
  f.box(-.746,-.717,-.052,.051,.343,.464,'cobreK')
  for x in (-.608,.608):
   for j in (-1,1):f.box(x-.016,x+.016,-.048,-.034,j*.16-.017,j*.16+.017,'aceroK')
  # Refuerzos en el dorso, sin texto ni flechas invertidas.
  for x in (-.486,.486):f.box(x-.023,x+.023,.031,.064,-.198,.219,'colaK')
def preparar_mercado(m):
 # Un único sitio para el tablero de horarios, al lado del refugio y visible desde el camino bajo.
 f=senal(m,'Parada frente al quiosco',7.834,-18.685,184,2.531,.681,.872,'autobus',False)
 if m.lod<=2:
  hierro(f,0,1.421,.533,.626,'comarca','colaK')
  f.box(-.219,.221,.015,.077,1.236,1.535,'aceroK')
  f.box(-.365,.365,-.083,.095,1.743,1.769,'verdeK')
 if m.lod!=4:
  cajon_bajo(punto(m,'Pizarra del día',-6.434,-7.404,-11))
  bicicleta(punto(m,'Bicicleta de paseo',9.475,-7.057,-1.7))
 macetero(punto(m,'Jardinera de la esquina',-10.539,-6.99,1.15))
 macetero(punto(m,'Jardinera del quiosco',1.281,-20.202,88.7),1.964,.751,.409,693)
 carro(punto(m,'Carro del tendero',-13.134,-5.248,-112.0))
 # El sentido de la flecha se ve desde la acera, de frente al mercado.
 banderola(m)
 from contencion_r import rematar
 rematar(m)
 if m.lod<=2:
  # Postigos y tablillas resguardadas de la lluvia, fuera del eje de los portales.
  f=punto(m,'Retorno de cajas de la tienda',-2.743,-18.594,178)
  for a,h in [(-.339,.321),(.335,.285)]:caja(f.sub(a,0,0,.029*a),.632,.434,h,True,True)
  caja(f.sub(.346,.01,.287,-.165),.528,.367,.326,False)
  f.box(.084,.586,-.188,.185,.282,.61,None,'wood')
  # Rampa lateral. Tabla de control de entregas en el costado ciego dejado por la hoja.
  f=punto(m,'Tarimas contra la rampa',-13.449,-2.541,-4)
  for i in range(3):
   a=f.sub(i*.057,.019*i,.151*i,.036*i)
   palet(a,1.233,.818)
  f.box(-.572,.568,-.404,.405,calce(f),.456,None,'wood',True)
  for i in (-1,1):
   x=i*.49
   f.beam((x,-.34,.46),(x-.097,.219,1.306),.079,.057,'verdeK')
  v=f.p([[-.519,-.347,.456],[.517,-.347,.456],[.423,.201,1.246],[-.616,.201,1.246]])
  m.prism(v,f.v*.023,'maderaK')
  f.box(-.46,.416,-.221,.201,.456,1.151,None,'wood')
  # Pequeña caseta de intercambio de libros en un pie con techo de cinc.
  f=punto(m,'Tablón de la ribera',-3.417,7.846,187.4)
  f.box(-.071,.071,-.06,.06,-.214,1.472,'verdeK','iron',True)
  f.box(-.517,.517,-.124,.086,.937,1.721,'colaK','wood',True)
  f.box(-.477,.477,-.145,-.113,.983,1.671,'maderaK')
  f.box(-.569,.569,-.172,.152,1.721,1.765,'cobreK')
  for x,t,h,a,w in [(-.271,'hoja',.274,1.464,.196),(-.035,'libro',.318,1.433,.236),(.234,'hoja',.253,1.532,.179),(.24,'etiqueta',.149,1.181,.312),(-.206,'ventana',.133,1.11,.321)]:
   poster(f,x,-.15,a,w,h,t)
  f.box(-.551,.55,-.181,.122,.911,.956,'verdeK')
 # El pozo de la casa y el refugio ya pertenecen al WRP. No duplicar agua ni mobiliario.
 if m.lod==1:
  for i,(x,y)in enumerate([(-9.958,-9.438),(-6.105,-16.313),(5.937,-16.616)]):
   rejilla(punto(m,'Imbornal '+str(i),x,y,1.24 if i!=2 else .2))
  for j,(x,y,g0)in enumerate([(-7.23,-6.87,14),(-7.316,-6.776,-15),(-4.11,-17.869,76),(6.443,-17.358,38),(11.421,-6.825,21),(-16.67,3.346,127)]):
   f=punto(m,'Recibos en las esquinas',x,y,g0,.009+.003*(j%2))
   papel(f,0,0,.0,.169,.217,j*3,'hoja'if j%3!=2 else 'etiqueta')
def rastros(m):
 if m.lod>2:return
 # La sombra de la base se corta sobre el pavimento, incluso al doblar por las esquinas.
 for j,(x,y,w,h)in enumerate([
  (-10.512,-6.92,1.837,1.123),(-4.763,-7.135,2.848,1.343),(-8.38,-7.051,2.471,.93),
  (6.62,-7.037,2.56,.95),(8.032,-7.16,.862,.721),(9.566,-7.011,2.261,.735),
  (-13.166,-5.41,1.753,2.423),(1.282,-20.162,1.293,2.327),(5.36,8.52,2.42,.938),
  (-6.5,8.66,2.36,.974),(-4.818,-17.64,2.35,.86),(7.28,-17.7,.854,.823)]):
  huella_en(m,'baldosa','sombra',x,y,w,h,j%3-1,.006,2)
 for j,(x,y,w,h,g)in enumerate([
  (-11.985,-6.371,3.61,.91,0),(-8.192,-6.369,5.2,.771,0),(7.784,-6.492,4.87,.913,0),
  (11.647,-6.32,3.23,1.732,0),(-9.767,-9.708,5.473,.827,183),(-13.755,-9.733,3.94,.923,181),
  (-8.988,-16.126,6.617,1.063,1),(9.745,-16.113,5.162,1.109,2),(4.377,-22.352,6.989,1.66,182),
  (6.112,8.174,3.367,.717,181),(-5.372,8.187,4.31,.863,172),(-1.99,11.331,2.63,1.22,54)]):
  huella_en(m,'baldosa','vertedero',x,y,w,h,g,.009,2)
 for j,(x,y,l,a,g)in enumerate([(-10.14,-9.487,1.621,.721,5),(-12.031,-7.202,2.62,1.215,17),(-6.841,-6.654,1.365,.831,0),(8.191,-7.178,2.21,1.08,-7),(12.47,-8.554,3.162,1.411,24),(-15.354,-17.567,2.4,1.683,34),(-7.091,-18.253,2.283,1.093,6),(-3.16,-18.174,2.051,.895,-11),(2.442,-20.842,1.539,1.174,-64),(-3.192,10.258,2.351,1.132,51),(2.825,10.44,2.08,1.548,-63),(6.867,8.645,1.82,.972,7)]):
  huella_en(m,'baldosa','otoño',x,y,l,a,g,.014,1)
 for x,y,w,a,g in [(-14.86,-8.147,2.242,1.85,4),(-12.47,-16.606,2.258,1.39,17),(-1.43,-17.119,2.57,1.96,48),(10.844,-7.965,2.313,2.061,-5),(.92,11.608,3.017,1.315,32),(-5.268,8.55,2.321,.962,-6)]:
  huella_en(m,'baldosa','rotoK',x,y,w,a,g,.011,1)
 huella_en(m,'rampa','carril',-15.48,-.012,5.73,2.349,1.7,.012)
 huella_en(m,'rampa','grava',-17.942,.01,2.652,3.961,0.,.016)
 huella_en(m,'rampa','grava',-.203,-9.582,4.34,1.51,-3.3,.011)
 huella_en(m,'rampa','otoño',1.752,-7.483,2.643,1.027,-87.,.009,1)
 huella_en(m,'baldosa','grava',-13.546,-17.4,3.684,2.64,-11,.011)
 huella_en(m,'baldosa','grava',.156,11.959,3.722,2.388,92,.012)
 huella_en(m,'tierra','grava',.336,12.443,5.416,3.731,25,.011)
 huella_en(m,'tierra','grava',-15.18,-17.54,4.653,3.278,24,.009)
 sembrar(m,[
  (-11.413,-6.535,.788,.223,.13,5,.181),(-14.372,-3.639,.443,.481,.21,8,.292),
  (-15.473,-5.431,1.733,.49,1.216,7,.411),(-15.143,-17.048,2.286,.48,1.,11,.332),
  (-6.911,-19.131,.921,.286,.07,6,.228),(-1.343,-20.643,2.465,.714,-1.391,10,.452),
  (7.432,-21.849,1.122,.574,1.31,7,.212),(13.822,-17.351,.542,.346,.74,6,.185),
  (-6.629,7.461,3.6,.529,.19,11,.273),(4.914,7.529,3.861,.531,.017,13,.346),
  (8.436,9.331,2.76,.7,.11,12,.441),(-2.506,9.171,1.62,.534,1.486,8,.286),
  (14.041,-5.863,.502,.221,1.491,5,.221)],4465)
