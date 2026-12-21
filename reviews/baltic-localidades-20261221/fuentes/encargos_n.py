"""Plantillas de encaje para modelar sin mover el barrio. Metros, Y vertical y frente en −Z."""
from obra_n import *
from xml.sax.saxutils import escape
TIT={
 'TO':('Dispensario del ferrocarril','Tosno',7.9,2.1,1.8,
 'Un consultorio de personal ferroviario de posguerra. Una cristalera corrida de pavés ilumina la sala de curas. El acceso se lee por un porche desigual de hormigón y una placa esmaltada de enfermería. Dejar un ala baja para la consulta y una pequeña planta superior de archivo sobre la escalera.',
 'Conectar la espera con el patio de suministros por un pasillo al costado. Una camilla abandonada cabe junto a la pared ciega. La recepción, las dos consultas y el fregadero quedan fuera del paso. El piso superior puede ser parcial y debe tener un retorno claro.',
 'Ladrillo de silicato visto en las reparaciones, enfoscado crema, tarima en espera, baldosas verdosas en curas y chapa galvanizada en el porche. Los golpes de camilla y las humedades bajo la bajante cuentan el uso del lugar.',
 'La entrada de servicio cae más que la de la plaza. Resolver los 17 cm en el fondo del vestíbulo de carga sin una pieza saliente sobre la calle.'),
 'SI':('Café acristalado del paseo','Sillamäe',5.3,2.2,1.55,
 'Un pabellón civil de una planta con un frente acristalado en tres paños. El alero se recoge en el extremo de la barra. Una pequeña marquesina metálica y letras incompletas de cafetería dan escala al paseo. Mantener vistas en diagonal al golfo.',
 'La puerta pública lleva a una sala de mesas abiertas hacia la esquina acristalada. Detrás de una barra corta se accede a la cocina y a la salida del reparto. Dejar un pasillo continuo que no obligue a saltar la barra. Quedan dos mesas en su sitio y el resto apiladas contra la pared.',
 'Carpintería de aluminio oxidado, zócalo de mosaico apagado, azulejo pequeño, suelo de terrazo y cortina corrida. Alternar vidrio entero, tablero de reparación y un único hueco abierto con cantos seguros. Cuidar orden de transparencia y visibilidad desde dentro.',
 'El suelo está casi nivelado. Rematar los dos umbrales con cantos bajos de terrazo y conservar el giro hacia los bancos.'),
 'SL':('Baños y vestuario de la mina','Slantsy',8.4,2.5,2.,
 'Edificio de cambio de turno con luz cenital, bloque de servicios y paño alto de ladrillo. Marcar en silueta el conducto exterior de vapor y la caja de la escalera. Se encuentra en la localidad, separado de las tolvas de la cantera.',
 'Dar acceso a un lado de taquillas de calle y a otro de ropa de faena. Entre los dos, duchas abiertas y bancos cortos fuera de la línea de paso. El cuarto de calderas se ve desde la puerta del patio. Dejar un trayecto directo sin atravesar los platos de ducha.',
 'Ladrillo pardo, azulejo marfil hasta la altura de los hombros, tubería pintada, rejillas enrasadas y taquillas verdes abolladas. Usar rastros cortos de polvo oscuro alrededor de los desagües y no cubrir por igual las paredes.',
 'La entrada del cambio de turno salva unos 27 cm y la de servicio unos 20 cm. Retraer ambas puertas y resolver las rampas dentro del volumen.'),
 'SO':('Baña comunal del pinar','Sosnovy Bor',6.9,1.9,1.5,
 'Casa de baños de barrio entre abedules con hastial bajo, porche de madera y chimenea de ladrillo. La sala de vapor queda bajo un volumen compacto y el vestidor abre hacia una galería resguardada del viento. Usar la pila de leña como parte de la fachada.',
 'Entrar por el cortavientos, pasar a la sala de descanso y salir a servicio por el tendedero. La sala caliente comunica con el lavado por una puerta lateral. El banco más alto, la estufa y los cubos quedan fuera del trayecto principal.',
 'Tablas aserradas que se vuelven grises en los paños húmedos, zócalo de piedra, banco de madera clara y chapa mate. Distinguir la madera seca de la ennegrecida por vapor sin repetir una mancha en todas las paredes.',
 'Apenas hay cinco centímetros entre el suelo acabado y el patio. Una tabla de desgaste en cada paso basta para absorber la diferencia.'),
 'PE':('Invernadero de los jardines','Peterhof',8.6,2.4,2.3,
 'Una nave de cítricos de ladrillo claro y hierro pintado, con tres crujías de vidrio y una cabecera de obra para el calor. El lucernario y los arcos bajos son sus rasgos reconocibles. Alternar líneas de perfilería fina con faldones opacos reparados.',
 'El acceso público desemboca en un corredor longitudinal entre bancales. Reservar un giro libre junto a la estufa, un pequeño semillero y la salida al patio de trabajo. Dejar las hojas del portón plegadas contra el paño interior.',
 'Perfilería en verde mineral, vidrio lechoso, algunos paneles ausentes y ladrillo lavado. Concentrar los tiestos y las herramientas en una mesa lateral. Revisar visualmente las superposiciones del acristalamiento al alejar la cámara.',
 'La parte trasera baja 21 cm. Dejar el umbral de servicio en la cota exterior y ganar altura gradualmente por el corredor, con canaletas fuera de la pisada.'),
 'KR':('Estación de salvamento marítimo','Kronstadt',11.6,2.2,1.75,
 'Puesto de salvamento en tierra con garaje de material, galería de secado y una pequeña cabina elevada que mire al golfo. La torre se apoya en una esquina del edificio. Mantener una silueta diferente a la de la capitanía del puerto y la baliza de la isla.',
 'Acceder al vestíbulo por un soportal remetido y continuar hasta la sala de redes y el patio. La escalera a la cabina nace a un lado. Mantener libre el eje de salida al patio incluso con la puerta abierta. Concentrar perchas de chalecos, útiles de radio y un armario de señales en los laterales.',
 'Basamento de piedra, tablazón clara salpicada de sal y barandilla tubular apagada. Un único paño rojo envejecido y una persiana a medio reparar identifican el puesto desde el camino.',
 'La fachada salva unos 42,5 cm. Reservar al menos 4,5 m de desarrollo de rampa interior y una meseta antes del giro a la escalera. La salida trasera baja otros 22,5 cm. Cerrar el zócalo al menos 65 cm bajo el suelo terminado en el lado bajo.'),
 'NI':('Horno de ladrillo y nave de secado','Nikolskoye',13.5,2.45,2.3,
 'Un horno de tiro ascendente adosado a un secadero en pendiente suave. La nave ocupa la mayor parte de la planta bajo cerchas de madera. Una chimenea troncocónica de ladrillo da altura a la esquina del horno. La nave queda a unos seis metros de cumbrera.',
 'Conservar un paso cubierto entre las dos calles. El hogar se ve desde el lateral y se separa del pasillo por un murete bajo. Alternar estanterías vacías con pequeñas pilas de piezas a medio cocer sin bloquear los accesos.',
 'Diferenciar ladrillo refractario oscuro, terracota nueva y ladrillo roto. Emplear listones grises de pino, chapa ondulada, tirantes y anillos en la chimenea. Colocar hollín solo en bocas de carga, codo de conducto y remate.',
 'Las diferencias son de unos 10 cm en la fachada y 7 cm en el patio. Encajar las dos entradas en el suelo de carga y mantener los carros fuera de la ruta peatonal.'),
 'VO':('Cooperativa lechera','Vólosovo',7.4,1.85,2.45,
 'Una lechería rural con fachada de recepción, paño de ventanas altas y un cuerpo bajo para lavar cántaros. La marquesina se limita a la zona de carga. El tanque auxiliar y los tubos caben dentro de la planta reservada.',
 'Desde la tienda se ve por el vidrio el cuarto de control. Abrir una circulación lateral entre despacho, sala de lavado y salida de carga. Separar el banco de cántaros del portón y ofrecer espacio para entrar y salir con las dos puertas abiertas.',
 'Enfoscado blanqueado con franja azul gastada, gres gris, murete de ladrillo y depósitos de acero mate. Reservar los reflejos para tuberías y cantos de apoyo. Un rótulo corto de cooperativa basta para señalar el acceso.',
 'El patio es casi plano. El reparto entra con carros a nivel. Dejar el muelle elevado para el banco lateral de carga y llevar la zona de paso hasta el suelo exterior.'),
 'PU':('Liceo de las afueras','Pushkin',11.3,2.45,2.2,
 'Edificio civil de dos plantas con pabellón de escalera saliente integrado en la envolvente. Crear un ritmo de ventanas altas, un porche con doble puerta y un pequeño hastial reparado. Es un centro del pueblo y debe dejar libre la futura silueta de la capital.',
 'Conectar la biblioteca con el patio por un vestíbulo pasante. Colocar un aula abierta, una sala de lectura, guardarropa y caja de escalera lateral. La planta alta termina en el rellano de ventanas. Prever una rampa paralela al acceso sin ocupar el ancho libre.',
 'Enfoscado amarillo pálido, sillería gris en el basamento, pino pintado y linóleo mate. Una ventana tapiada y el tablón de notas incompleto rompen el ritmo. Conservar el desgaste por tránsito al pie de escalera.',
 'La entrada desde el jardín sube unos 15 cm y la trasera 27 cm. Integrar la pendiente del pórtico y el paso al patio sin invadir el paseo.')}

def datos_equipo(k):
 d=equipo(k);p=d['p'];a=d['giro'];r=giro(a)
 d.update(ciudad=NOMBRES[k],referencia_terreno=A['alturas'],eje_este=r[0],eje_fondo=r[1],unidad='m',
   sistema='Y vertical. Frente local hacia -Z. Centro de la referencia en (0,0,0). Giro horario desde el norte del eje local +Z.',
   origen=[p[0],d['cota'],p[1]],cotas_esquinas=elev(d['huella']),soleras=[])
 if k=='P13':
  tramos=[('oeste',-d['ancho']/2,0.,3.2),('este',d['ancho']/2,0.,3.2)]
  assert np.allclose(r,np.eye(2))
  s=Ciudad(k)
  d['desvio']=[sh.get_coordinates(g)for t,w,g in s.ejes if t=='Báscula'][0]
 else:tramos=[('frente',0.,-d['fondo']/2,1.3),('fondo',0.,d['fondo']/2,1.3)]
 for nombre,x,z,w in tramos:
  t=np.array([x,z]);muestras=p+(t+np.linspace(-w/2,w/2,11)[:,None]*([0.,1.]if k=='P13'else [1.,0.]))@r
  niv=elev(muestras)
  d['soleras'].append(dict(nombre=nombre,centro=[x,niv[5]-d['cota'],z],ancho=w,
   desnivel=d['cota']-niv[5],intervalo=[float(niv.min()-d['cota']),float(niv.max()-d['cota'])]))
 return d
def guia(k):
 if k in SOL:return encargo(k)
 from types import SimpleNamespace
 d=equipo(k)
 return SimpleNamespace(p=d['p'],r=giro(d['giro']),cota=d['cota'],w=d['ancho'],l=d['fondo'])
def breve(k):
 d=datos_equipo(k)
 if k=='P13':
  texto="""La báscula ocupa el desvío de tierra situado al sur del camino de la cooperativa. Dejar libres ambos extremos. El movimiento de los carros sigue el eje local X de oeste a este. Usar una plataforma corta de chapas estriadas gastadas, traviesas, juntas de dilatación y un único indicador mecánico lateral. La báscula del lago ya está implantada y es otra instalación.

Mantener libres 3,20 m centrales a lo ancho y todo el gálibo superior. El indicador va en el borde, en una pletina, sin caseta añadida. Limitar la altura de ese mecanismo a 1,45 m. Evitar raíles o bordillos elevados. Representar la parte pesada como plataforma enrasada. Absorber las diferencias con dos cuñas largas y bajas que terminen en el terreno. No poner un muro transversal de colisión ni dos planos de rodadura superpuestos. Mantener el camino original libre mientras se pesa un vehículo.

Diseñar el instrumento como pieza estática. Antes de cerrar la integración habrá que comprobar la aproximación por ambos extremos y la rodadura con el vehículo en juego."""
 else:
  texto="""Un pequeño colmenar de madera en el lindero de una cabaña. Usar cuatro o cinco cajas apoyadas en dos caballetes de distinta longitud con la abertura hacia el frente local −Z. Separarlas en dos grupos y dejar un paso de 1,30 m por el centro, de delante atrás. Los ejes de las cajas son casi paralelos, con una tapa lastrada por una piedra y otra recién reparada. Un único módulo puede estar abierto con los marcos vacíos.

Los extremos admiten una altura de hasta 1,55 m. Usar madera local gris y pintura apagada en azul, ocre y verde, con tapas de chapa doblada y piqueras de poco relieve. Evitar patas clavadas a la misma altura sobre terreno desigual. El acceso al cobertizo y el espacio bajo los frutales quedan abiertos. Mantener las colisiones en los volúmenes de apoyo y liberar el hueco central.

El encargo incluye las cajas y sus apoyos. Ya hay una mesa de trabajo, un bidón y una caja junto al sendero. La escena no necesita efectos, insectos móviles ni un sistema de recolección."""
 return f"""# {d['ref']} · {d['nombre']}

{d['ciudad']} · Baltic · Equipo de exterior

{texto}

## Medidas de encaje

Ocupar como máximo {f(d['ancho'])} × {f(d['fondo'])} m. El centro de referencia X / Y / Z está en {linea(d['origen'])}. La cota de suelo varía entre {f(d['min'])} y {f(d['max'])} m. El modelo tiene Y vertical y +Z local en la dirección X / Z {linea(d['eje_fondo'])}. Giro horario desde el norte de {f(d['giro'])}°. El margen exterior libre es de 0,75 m.

Solar.obj y Solar.mtl incluyen suelo, límites y dos zonas de paso en metros. Las franjas están a la altura de contacto exterior. Solar.json detalla las cuatro esquinas y la cota bajo los apoyos. Excluir las guías de la exportación.

## Entrega

Preparar referencias de frente, costado y tres cuartos. Usar una malla original ligera, texturas instaladas del juego referenciadas por ruta donde encajen, detalle limitado a la silueta y zonas próximas. Entregar fuente editable, materiales propios, geometría de colisión simplificada, sombras y niveles de detalle coherentes. Revisar apoyos y paso sobre esta guía y adjuntar vistas a altura de jugador.
"""

def datos(k):
 if k in EQUIPOS:return datos_equipo(k)
 r=encargo(k);d=r.ficha();ti,pob,h,pr,sv,*_=TIT[k]
 d.update(nombre=ti,ciudad=pob,altura_propuesta=h,referencia_terreno=A['alturas'],eje_este=r.r[0],eje_fondo=r.r[1],unidad='m',sistema='Y vertical. Frente local hacia -Z. Centro del suelo acabado local en (0,0,0). Giro horario desde el norte del eje local +Z.',
  origen=[r.p[0],r.cota,r.p[1]],cotas_esquinas=elev(d['huella']),soleras=[])
 for j,(a,b)in enumerate(r.accesos):
  inicio=(a-r.p)@r.r.T
  ancho=(pr,sv)[j]
  muestra=[a+r.r[0]*t for t in np.linspace(-ancho/2,ancho/2,7)]
  nivel=elev(muestra);ajuste=float(r.cota-elev(a))
  d['soleras'].append(dict(nombre=('plaza','servicio')[j],centro=[inicio[0],-ajuste,inicio[1]],ancho=ancho,intervalo=[float(nivel.min()-r.cota),float(nivel.max()-r.cota)],desnivel=ajuste,aproximacion=np.array([(p-r.p)@r.r.T for p in (a,b)])))
 return d
def malla_guia(k):
 # Misma diagonal noroeste–sureste que el terreno. Verificar el baricentro de cada triángulo.
 r=guia(k);cen=np.round(r.p/6).astype(int);lines=['# Referencia de replanteo en metros, Y arriba. No exportar esta guia dentro del modelo.', 'mtllib Solar.mtl']
 ind=0;cnt=0
 def pieza(nombre,pts,caras):
  nonlocal ind
  lines.extend(['o '+nombre,'usemtl '+nombre])
  for x,y,z in pts:lines.append('v %.6f %.6f %.6f'%(x,y,z))
  for cara in caras:lines.append('f '+' '.join(str(ind+q+1)for q in cara))
  ind+=len(pts)
 n=9
 v=[];tr=[]
 for j in range(n):
  for i in range(n):
   xz=(cen+[i-n//2,n//2-j])*6.
   u,dz=(xz-r.p)@r.r.T
   v.append([u,elev(xz)-r.cota,dz])
   if i*j:
    b=j*n+i;tr.extend([(b-n-1,b-n,b),(b-n-1,b,b-1)])
 for face in tr:
  q0=np.array([v[j]for j in face]).mean(0);assert abs(elev(r.p+q0[::2]@r.r)-r.cota-q0[1])<.000012
 pieza('Terreno',v,tr)
 def caja(name,w,l,y,u=0.,v0=0.):
  pieza(name,[(u-w/2,y,v0+l/2),(u+w/2,y,v0+l/2),(u+w/2,y,v0-l/2),(u-w/2,y,v0-l/2)],[(0,1,2),(0,2,3)])
 caja('Suelo',r.w,r.l,0.)
 for j,f in enumerate(datos(k)['soleras']):
  u,y,zz=f['centro']
  if k=='P13':caja(('Plaza','Servicio')[j],.25,f['ancho'],y+.008,u,zz)
  else:caja(('Plaza','Servicio')[j],f['ancho'],.25,y+.008,u,zz)
 return '\n'.join(lines)+'\n'
def material():
 return ''.join('newmtl '+n+'\nKd '+c+'\nd 1.0\n\n'for n,c in [('Terreno','0.49 0.53 0.33'),('Suelo','0.76 0.59 0.31'),('Plaza','0.62 0.21 0.10'),('Servicio','0.15 0.37 0.54')])
def f(v):return ('%.3f'%v).replace('.',',')
def linea(a):return ' / '.join(f(x)for x in a)
def brief(k):
 if k in EQUIPOS:return breve(k)
 d=datos(k);ti,pob,h,pr,sv,texto,rec,mat,detalle=TIT[k]
 puertas=[]
 for j,ac in enumerate(d['soleras']):
  u,v,w=ac['centro'];l=d['accesos'][j][0];tn=ac['nombre']
  puertas.append(f"| {tn.capitalize()} | {f(u)} | {f(w)} | {f(ac['ancho'])} | {f(v)} | {linea(l)} |")
 return f"""# {d['ref']} · {ti}

{pob} · Baltic · Modelo por encargar

{texto}

## Dimensiones de proyecto

La envolvente máxima, incluidos aleros, porches, rampa y escalones, es de **{d['ancho']:g} × {d['fondo']:g} m**. La fachada ocupa el lado largo. Dejar libres los {f(d['retiro'])} m de resguardo alrededor. El punto más alto propuesto está a {f(h)} m sobre el suelo interior.

El origen del modelo es el centro de la planta terminada. Usar metros, +Y vertical y fachada hacia −Z. La esquina del frente a la izquierda según se mira desde la plaza tiene X local negativa. Visto desde arriba, el giro horario desde el norte del eje local +Z es de {d['giro']:g}°. Un ángulo negativo indica giro antihorario. En el mapa, el centro de planta X / Y / Z es {linea(d['origen'])}. El vector exterior de la fachada X / Z es {linea(d['frente'])}. El origen indicado es de diseño. Compensar el centro de caja del modelo antes de escribir la matriz del mundo.

| Entrada | X local | Z local | Luz libre | Y terreno local | Contacto mundial X / Y / Z |
|---|---:|---:|---:|---:|---|
{chr(10).join(puertas)}

Los valores de Y de la tabla indican la tierra junto a la línea exterior. El interior queda en Y local 0. Las dos franjas coloreadas del OBJ marcan los accesos. En Solar.json se registra también el desnivel entre ambas jambas.

## Recorrido y apoyos

{rec}

{detalle}

Las cotas del terreno bajo la huella van de {f(d['min'])} a {f(d['max'])} m. El zócalo debe llegar por debajo del punto más bajo. No cambiar las cotas del mapa ni trasladar objetos de la plaza.

## Material y silueta

{mat}

Preparar primero referencias desde la calle, el patio y el interior. Priorizar materiales instalados del juego cuando encajen, siempre referenciados por su ruta. Modelar con pocos polígonos y reservar la geometría pequeña para las zonas de paso y los cambios de silueta. Cuidar el tamaño de las texturas en jambas, arcos y esquinas. Mantener el interior recorrible al cambiar de nivel de detalle.

## Material de entrega

- Solar.obj y Solar.mtl son una guía métrica del terreno real y la planta, con Y vertical. No incorporar la guía al edificio exportado.
- Solar.json fija las cuatro esquinas, ejes y entradas. Los puntos se expresan en metros.
- Entregar modelo editable, materiales propios y versión de juego con suelo transitable, colisión, sombras y distancias de detalle. Identificar con claridad las dos entradas y entregar una vista de fachada, una lateral y otra desde dentro.
- La instalación del edificio y la malla de navegación quedan para la integración posterior.
"""
def entregar(dest):
 for k in list(SOL)+list(EQUIPOS):
  d=datos(k);root=dest/d['ref'];save(root/'Solar.json',d)
  for n,b in [('Solar.obj',malla_guia(k)),('Solar.mtl',material()),('Encargo.md',brief(k))]:
   outdata(root/n,b.encode('utf8'))
  print(d['ref'],d['origen'],np.round(d['frente'],4),np.round([a['desnivel']for a in d['soleras']],3))
if __name__=='__main__':entregar(OUT/'Solares')
