from emplazar import *
# La clase sugiere la importancia jugable a 12 km. No es una clasificación administrativa.
poblacion={
'Ciudad':[
 (90,'San Petersburgo','Plazas junto al Neva y patios pasantes hasta Moskovski. Dejar libres los ejes de los puentes.'),
 (89,'Gátchina','Centro de servicios y parque abierto entre la vía y el paso del sur.'),
 (86,'Luga','Mercado y talleres alrededor del cruce. Respetar la llanura de inundación.'),
 (85,'Nóvgorod','Frente cívico compacto y llegada a pie desde el lago. Separar puerto y estación.')],
'Cabecera':[
 (0,'Narva','Barrio alto en la orilla occidental. Conservar la vista del río desde el puente.'),
 (91,'Ust-Luga','Barrio portuario detrás de la dársena. Vincular con Luzhitsy por la llegada al tren.'),
 (100,'Sosnovy Bor','Frente costero bajo y servicios junto al ferrocarril. Dejar claros hacia la playa.'),
 (103,'Kingisepp','Mercado a un lado de la carretera y talleres en dirección a la estación, fuera de la curva.'),
 (96,'Peterhof','Jardines en terrazas bajas y eje peatonal entre la estación y la costa.'),
 (2124,'Mgá','Barrio de ferroviarios junto al ramal. Una sola calle comercial corta.'),
 (92,'Tosno','Nudo de servicios. Repartir los usos entre la salida del tren y la carretera sin invadir el río.'),
 (95,'Liubán','Punto de parada de la ruta del este con oficios de madera y huertos.'),
 (2339,'Slantsy','Talleres y vivienda obrera al lado del cruce del oeste. Guardar la vega.'),
 (318,'Gdov','Casco de pescadores algo retirado del Peipus. Mantener el camino de playa abierto.')],
'Pueblo':[
 (104,'Ivangórod','Frente oriental de Narva. Visión recíproca sin estrechar la entrada al puente.'),
 (1,'Narva-Jõesuu','Puerto menor en la desembocadura y casas entre pinos.'),
 (4,'Sillamäe','Paseo en segunda línea y parada de la senda costera.'),
 (126,'Kronstadt','Núcleo insular de puerto, con aproximación por la calzada existente.'),
 (105,'Sestroretsk','Casas de verano en el extremo de la senda del golfo.'),
 (109,'Vsévolozhsk','Huertos y viveros en el límite del bosque.'),
 (489,'Shlisselburg','Pueblo de ribera en el desagüe del Ládoga. Separar el embarcadero del paso del río.'),
 (129,'Kírovsk','Servicio del paso del Neva por su acceso sur.'),
 (88,'Pushkin','Residencial abierto, sin crear una mancha continua con la capital.'),
 (110,'Nikolskoye','Talleres cerámicos y calle corta en la bifurcación.'),
 (164,'Krásnoye Seló','Casas agrupadas a un lado del paso en alto.'),
 (185,'Vólosovo','Mercado rural en la carretera del centro. Dejar campos a ambos lados.'),
 (342,'Bolshaya Vruda','Parada en el cruce del Vruda, con la salida del puente despejada.'),
 (186,'Vyritsa','Ribera de recreo en el Orédezh, con bajada a pie y viviendas en alto.'),
 (2648,'Síverski','Centro de valle con calle adaptada al relieve y huertas hacia el río.'),
 (197,'Batetski','Taller agrícola en el enlace entre el ferrocarril y la carretera meridional.'),
 (317,'Pliussa','Mercado de monte en el encuentro de las sendas del sur. Preservar el paso peatonal.'),
 (266,'Strugi Krasnye','Poblado maderero en el extremo sur del camino, con patio de secado.')],
'Aldea':[
 (98,'Sertólovo','Casas dispersas en la cabecera de la senda septentrional.'),
 (142,'Lebyazhye','Casas bajas escalonadas siguiendo la costa.'),
 (910,'Koporie','Pequeño alto junto a la pista entre valle y costa.'),
 (1033,'Nezhnovo','Caserío de camino en la subida a las lagunas.'),
 (1219,'Begunitsy','Parcelas y graneros entre campos. Evitar la alineación de fachada continua.'),
 (1883,'Maly Sabsk','Caserío al lado del camino del Saba. No construir sobre la ribera.'),
 (1085,'Liubochazhie','Patios forestales en un claro de la carretera transversal.'),
 (1684,'Radofínnikovo','Punto de descanso del camino del Tigoda. Conservar la sensación de aislamiento.'),
 (295,'Spítsino','Pesca de orilla en el extremo de la ruta del Peipus.'),
 (2405,'Glush','Granja en el ramal inferior. Limitar la huella al claro de acceso.'),
 (2525,'Yeleshno','Caserío en el enlace de dos senderos del sur.'),
 (2623,'Mezhnik','Casas junto al cruce de caminos que da acceso a la pasarela del oeste.'),
 (1078,'Lopanets','Parada de bosque antes de la salida de Luga.'),
 (273,'Liudiátino','Huertos y apiarios en una curva de la senda meridional.'),
 (708,'Dubrovka','Casas entre árboles junto al acceso occidental al Ilmen.')]
}
# X,Z del ámbito de búsqueda. El algoritmo sitúa el punto de inicio fuera de apoyos y agua.
hitos=[
 ('Marítimo',1350,10600,'Baliza del islote','Hito de orientación desde el agua. Sólo acceso en lancha. Mantener libre el contorno.'),
 ('Costa',5670,10300,'Fuerte de Krásnaya Gorka','Ruinas bajas en el borde del bosque y vistas hacia las islas del golfo.'),
 ('Industria',5300,9400,'Subestación del pinar','Patio entre la costa industrial y el interior. Usar árboles como pantalla.'),
 ('Marítimo',7620,10740,'Control del dique','Refugio de mantenimiento del enlace insular. Dejar despejada la calzada.'),
 ('Patrimonio',8800,10060,'Vestíbulo de Moskovski','Entrada emblemática. El eje histórico es el del andén, que no se desplaza.'),
 ('Marítimo',10800,10392,'Varadero del Ládoga','Reparación de barcas y bajada a pie hasta el lago. Sin rellenos sobre el agua.'),
 ('Industria',9420,9200,'Patio de Kólpino','Recuperación de maquinaria en el corredor industrial al sur de la capital.'),
 ('Candidato',842,7094,'Refugio occidental','Posible acceso a un búnker en la ruta alta del oeste. Ubicación y uso militar por decidir.'),
 ('Marítimo',3180,8778,'Depósito portuario','Carga de madera en el corredor del puerto. Dejar el frente de atraque despejado.'),
 ('Patrimonio',4897,8875,'Recinto de Koporie','Ruinas legibles desde el camino del norte, con patio abierto al bosque.'),
 ('Logística',3980,6870,'Patio de Kingisepp','Trasbordo ferroviario. Conservar la salida de ambos extremos del andén.'),
 ('Campo',6930,7830,'Viveros de Rábolovo','Invernaderos escalonados siguiendo el lindero de una parcela.'),
 ('Campo',9538,8380,'Cooperativa del este','Patio de grano y báscula en el acceso corto al camino.'),
 ('Industria',2560,4750,'Cantera de Slantsy','Tolva y restos de explotación a cielo abierto en el camino del interior. Sin excavar el terreno.'),
 ('Bosque',3970,4890,'Puesto del lago','Refugio forestal al final del ramal, con una salida estrecha al agua.'),
 ('Bosque',5940,4030,'Secadero del Saba','Acopio de madera entre pinos. Dejar despejada la senda hacia el río.'),
 ('Reserva',8448,6192,'Acceso norte de Mshinskoye','Inicio de visita en terreno seco. Mantener el interior de la reserva sin edificar.'),
 ('Reserva',7860,3780,'Observatorio del sur','Puesto discreto fuera del perímetro protegido. Conservar la pantalla de carrizos.'),
 ('Bosque',6200,3380,'Torre del pinar','Punto de orientación sobre las copas antes de los pasos de la vía.'),
 ('Bosque',11604,5688,'Aserradero del Tigoda','Taller pequeño de ribera ligado al ramal. No tocar el cauce.'),
 ('Campo',11900,4100,'Venta del este','Área de descanso aislada con acceso desde la vía de largo recorrido.'),
 ('Costa',1350,2450,'Secadero de redes','Tendido de redes y cobertizo en el sendero sobre el Peipus.'),
 ('Bosque',3750,2230,'Guardería del paso oeste','Rastro de leñadores cerca de la pasarela. Evitar sus dos estribos.'),
 ('Bosque',4780,1840,'Campamento de Pliussa','Claro de tiendas desmontables, apartado del paso principal.'),
 ('Campo',9610,1570,'Colmenar de Ostrov','Pocas piezas entre arbolado al final del largo tramo sin poblaciones.'),
 ('Marítimo',11352,1614,'Muelle del Ilmen','Bajada a los botes por la orilla sur de Nóvgorod. Conservar la vegetación baja.'),
 ('Campo',9980,2692,'Taller de maquinaria','Taller en el camino de Batetski, separado de los pasos del tren.')]
def solicitudes():
 l=[];xy0,n=origenes()
 for clase,items in poblacion.items():
  for i,s,m in items:
   j=n[i]
   l.append(dict(id=f'L{i:04}',tipo=clase,nombre=s,nota=m,ref=xy0[i].tolist(),osm=j['osm_id'],etiqueta=j['name']))
 for j,(k,x,z,n,m)in enumerate(hitos):
  l.append(dict(id=f'P{j+1:02}',tipo=k,nombre=n,nota=m,ref=[x,z],osm='',etiqueta=''))
 return l
