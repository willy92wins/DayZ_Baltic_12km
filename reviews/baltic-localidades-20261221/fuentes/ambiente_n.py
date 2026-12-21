"""Grupos pequeños con una función legible. Posición en metros con eje Z al norte."""
PIEZAS={}
TRASTOS={
 'Comida':[('misc_table_camp',0,0,0),('misc_bench3',-.08,.95,-3),('misc_bench3',.13,-1.,3)],
 'Pausa':[('misc_woodtable_outdoor',0,0,0),('misc_chair_camp1',.16,1.25,4),('misc_chair_camp1',.8,-1.23,153)],
 'Corte':[('misc_woodpile1',0,0,0),('misc_woodblock',1.31,.27,12)],
 'Cable':[('misc_coil',0,0,0),('misc_barrelempty',2.45,.04,21)],
 'Carga':[('misc_pallets1',0,0,0),('misc_boxwooden',1.57,.14,9),('misc_pallet',-.2,1.58,-6)],
 'Cajas':[('misc_boxwooden',0,0,0),('misc_boxwooden',1.06,.07,6),('misc_barrelempty',-.9,.2,-12)],
 'Mercado':[('city_stand_grocery',0,0,0),('misc_boxwooden',2.75,.65,-14)],
 'Aserrado':[('misc_boardspack1',0,0,0),('misc_boardspack2',.24,2.1,2)],
 'Taller':[('misc_tirepile',0,0,0),('misc_barrelempty',1.26,.11,-2),('misc_pallet',2.47,.38,-3)],
 'Huerto':[('misc_greenhouse',0,0,0),('misc_barrelempty',.68,3.54,16)],
 'Merienda':[('misc_table_camp_small',0,0,0),('misc_chair_camp1',1.47,.1,-86)],
 'Patio':[('garbage_container',0,0,0),('garbage_container_glass',1.58,.08,4)],
 'Postes':[('wall_fenr_3',0,0,0),('wall_fenr_3',3.09,0,1)],
 'Aparejos':[('misc_fishinggear1',0,0,0),('misc_barrelempty',2.9,0,15)],
 'Parada':[('busstop_village',0,0,0),('busstop_village_sign',3.72,.05,12)],
 'Derrumbe':[('rubble_bricks1',0,0,0),('rubble_bricks2',2.19,.25,-29)],
 'Paja':[('misc_haybale',0,0,0),('misc_haybale_decayed',2.5,-.4,28)]}
def seccion(k,t):
 assert k not in PIEZAS
 li=PIEZAS[k]=[]
 for j in t.strip().splitlines():
  if not j.strip():continue
  n,x,z,a,r,et=j.split(maxsplit=5);grupo=TRASTOS.get(n,[(n,0,0,0)])
  li.append((et,[float(x),float(z)],float(a),grupo,float(r),(0,-5,9)if float(r)>=2.8 else (0,)))
def detalles(k):return PIEZAS[k]
# Plaza del dispensario y calle de las postas
seccion('TO',"""
misc_bench1 -60 40 127 4 Banco de espera
misc_bench2 -51 43 118 3 Ventana de la consulta
misc_advertcolumn -48 36 32 2.8 Columna de avisos
misc_well_pump_blue -61 49 19 3.2 Fuente de la plaza
misc_noticeboard1 -42 52 -26 3 Turnos
busstop_village_sign -21 16 -19 3.2 Señal de enlace
city_stand_news1 -79 78 -53 5 Prensa de mañana
misc_postbox2 -83 83 21 3.2 Buzón de Correos
wreck_sed01_aban2_white -101 79 42 5 Vehículo de la guardia
misc_seesaw -88 104 31 5 Balancín de la manzana
misc_sandbox -82 110 0 4 Arenero
misc_bench5 -88 110 76 3 Juegos
Pausa -112 143 7 4.5 Sillas del comercio
Patio -111 153 23 3 Selección de vidrio
misc_well -102 123 26 4.7 Pozo del patio
shed_m2 -149 143 -100 5 Almacén
wreck_hb02_aban1_black -138 122 67 5 Coche del bloque
""")
seccion('MG',"""
city_stand_fastfood -58 47 -22 5 Bocadillos de salida
misc_table_camp_small -49 33 11 3.5 Mesa del turno
misc_bench3 -45 31 15 3 Descanso de turno
misc_noticeboard2 -38 30 -62 3 Cuadrante
misc_well_pump_yellow -28 40 -56 4.1 Agua de la estación
garbage_bin -52 35 -17 3.4 Papelera
wreck_sed01_aban2_wine -72 40 22 3.6 Berlina en la curva
misc_postbox1 -81 55 38 3.1 Correo
misc_woodreserve -30 -61 87 4 Casa de guardia
Comida -18 -60 84 4 Taberna al final del turno
Taller -42 -77 -21 5 Repuestos
misc_seesaw 12 -41 17 4 Balancín
wreck_truck01_aban1_orange 56 -52 35 5.2 Brigada del ramal
Carga 45 -53 87 4 Entrada de suministros
busstop_village_sign 35 -46 18 2.5 Parada del relevo
""")
seccion('LB',"""
misc_well 4 25 -17 4 Pozo
misc_bench3 18 42 -37 2.8 Tienda
misc_noticeboard2 23 33 -12 3.5 Precios de la madera
Aserrado 43 46 -8 3.9 Lotes de tablón
misc_timbers1 31 33 -18 4 Troncos verdes
misc_timbers4 57 33 -2 3.5 Descarga
misc_tirepile_group 76 47 -14 5 Neumáticos
wreck_truck01_aban2_blue 80 37 63 5 Entrada al patio
shed_open_sideroof 84 22 85 5 Cobertizo
misc_coil 50 22 3 3.5 Herramienta
Comida -7 55 -23 5 Mesas de la venta
misc_well_pump_blue -32 -19 -90 4 Huertos
Huerto -42 -4 -21 4 Invernadero de pepinos
misc_greenhouse -50 -3 -12 4 Semillero
misc_chickencoop -69 -6 -37 3.6 Gallinas
busstop_village_sign -10 -27 73 4 Parada agrícola
misc_postbox2 22 -41 -5 3 Correo del sur
""")
# Orillas de la frontera
seccion('NA',"""
misc_advertcolumn -40 26 23 3.2 Plaza de los anuncios
misc_bench1 -46 23 -18 3.9 Lado porticado
misc_bench2 -54 21 10 3.4 Plaza vieja
city_stand_news1 -61 19 131 5 Kiosco de periódicos
misc_well_pump_blue -40 13 43 4 Bomba
garbage_bin -37 18 2 4 Papelera
misc_postbox2 -18 21 179 3 Correos
wreck_sed01_aban2_wine -79 3 -47 4 Coche del cruce
Comida 20 34 -9 5 Comedor de viajeros
misc_noticeboard1 26 16 127 4 Trámites del paso
misc_bench2 46 7 28 3 Bajada
misc_bench5 64 25 180 4 Hacia el paso
wreck_hb01_aban2_white 86 5 113 3.8 Taxi
Patio 77 35 17 4.4 Vidrio
garbage_container_paper -69 51 -26 3.5 Papel
misc_sandbox -31 -7 -12 4 Patio de vecinos
misc_seesaw -34 -14 14 4 Balancín
misc_bench1 -42 -10 -32 3 Juego
wall_stoned 102 21 12 3.4 Linde de carretera
wall_stone 94 21 5 3.4 Remate
sign_parking 92 3 12 4.1 Estacionamiento
shed_m3 -48 -42 8 5 Cobertizo
""")
seccion('IV',"""
misc_noticeboard2 2 34 -24 3 Visados y horarios
misc_bench1 10 30 -1 4 Turno de noche
misc_postbox2 -15 43 -3 2.4 Buzón
busstop_village_sign -9 24 110 3 Parada
wreck_offroad02_aban1 40 14 26 3.6 Patrulla
Taller 54 28 170 3.5 Taller de servicio
misc_well_pump_blue -19 6 -81 4 Jardines
misc_bench5 -53 24 70 3.2 Mirador del puesto
wall_woodvil_4_2 -44 26 13 3.2 Cerca del mirador
misc_greenhouse -39 1 -11 4 Huerto bajo
""")
seccion('NJ',"""
boat_small8_blue -21 -34 51 3.8 Lancha sobre la arena
Aparejos -18 -46 23 4.6 Remos y redes
misc_boxwooden -10 -32 27 3 Cubos
misc_bench4 -23 -40 41 2.7 Borde de la playa
misc_fishinggear2 -11 -52 5 3.2 Segunda red
misc_noticeboard1 19 27 90 4 Aviso de temporal
misc_well_pump_yellow 33 0 -12 4 Fuente de las dachas
shed_open_small 39 -5 134 5.2 Secadero
Pausa 51 -34 -32 4 Almuerzo
misc_timbers_log1 61 -6 22 4 Almadía
wreck_hb01_aban2_white 61 38 114 4 Turismo en el pinar
""")
seccion('SI',"""
misc_bench2 27 10 -179 3.8 Paseo de los vestidores
misc_bench2 13 14 175 3.1 Mirador del golfo
misc_bench1 65 11 163 3.1 Frente de playa
misc_bench1 -20 11 160 2.3 Cambio de ropa
city_stand_fastfood -24 -20 48 4.9 Desayunos del paseo
Pausa -21 -29 -16 4 Terraza de madera
misc_advertcolumn 41 -29 10 4 Cartelera
misc_bench4 37 -31 133 3 Rincón del café
garbage_bin 58 -15 -63 4 Papelera del jardín
misc_well -41 -37 -11 4 Pozo de los vecinos
wreck_hb02_aban1_black 10 -49 -19 4 Coche negro junto a los garajes
misc_postbox2 -14 -40 22 3.4 Correo
""")
# Aproximación a la cantera y orilla del Peipus
seccion('SL',"""
misc_noticeboard1 60 -11 163 4 Avisos de explotación
misc_bench5 51 -4 108 4 Salida del grupo
misc_bench2 68 0 165 3.6 Cuadrilla
city_stand_fastfood 51 9 23 5 Café del turno
misc_table_camp_small 56 1 -39 3.4 Pausa
garbage_bin 52 3 0 3.1 Recogida
busstop_village_sign 0 -44 95 3 Parada del relevo
misc_well_pump_blue -15 -30 16 4.8 Agua
Corte -49 -20 130 4 Fondo del patio
wreck_truck01_aban1_orange 112 26 97 5 Camión del asfalto
Taller 113 0 85 4 Recambios
Carga 91 5 45 4.5 Reparto
wall_tin_4 99 -5 95 4 Chapa de cerramiento
misc_sandbox 23 -78 19 4 Patio de los bloques
misc_seesaw 35 -81 -14 6.4 Balancín
""")
seccion('GD',"""
boat_small1 -69 21 25 4.5 Casco tarado
misc_fishinggear2 -63 15 0 5 Aparejos
misc_bench4 -92 24 1 4 Parada de la playa
shed_open_small -46 26 39 5.5 Cobertizo de las redes
Cajas -57 -10 19 4 Reparto del humo
misc_well -41 -46 51 3.8 Pozo del ahumadero
misc_bench3 -45 -37 -8 3 Oeste del pueblo
city_stand_grocery 35 5 -86 4.7 Colmado de la plaza
misc_noticeboard2 34 15 85 3.4 Venta del día
misc_bench1 44 14 42 3.4 Turno de pescado
Pausa 42 24 -37 5.4 Mesas del bar
misc_well_pump_blue 21 -20 0 4.3 Agua de los vecinos
wreck_offroad02_aban1 46 -44 39 4.8 Repartidor
misc_postbox2 22 -41 37 3 Cartero
misc_greenhouse 23 62 91 4.4 Huerto
""")
# Costa y jardines
seccion('SO',"""
city_stand_news2 -7 55 192 4.7 Kiosco del pinar
misc_bench1 -17 55 12 4 Turno de baño
misc_bench2 -8 42 -8 3.2 Plaza
misc_sandbox -29 65 8 4.5 Arena
misc_seesaw -34 64 28 4.5 Columpio
misc_bench5 -29 72 10 3.2 Vistas de los juegos
misc_well -53 3 -64 3.5 Agua del pinar
misc_noticeboard1 -42 35 -40 3.3 Horarios de trenes
misc_postbox2 -1 27 16 3.8 Correos
wreck_sed01_aban2_white 20 57 29 4.8 Berlina
Pausa -54 -24 42 4.1 Descanso frente al agua
boat_small2 -59 -38 31 4.3 Barca en seco
misc_timbers_log1 -53 -41 -23 4.2 Reparación
misc_fishinggear1 -58 -31 -23 3.8 Redes
busstop_village_sign 30 26 -20 3.8 Parada
""")
seccion('PE',"""
misc_advertcolumn 38 1 -42 3.7 Entradas de los jardines
misc_bench2 39 -10 88 4.2 Rincón del jardín
misc_bench2 27 -6 -90 4.2 Pareja de bancos
misc_bench1 59 20 14 4.5 Frente de naranjos
misc_noticeboard1 37 22 32 4.2 Jardinería
misc_bench5 64 44 -18 4.1 Borde del paseo
misc_postbox2 22 2 61 3.7 Avisos
city_stand_news1 3 -31 -15 5 Kiosco de paso
Pausa 27 -48 39 5 Comedor de verano
misc_well_pump_blue -23 28 36 4 Cortijo
misc_greenhouse -38 63 -39 5.2 Plantas de reposición
misc_greenhouse -24 74 -24 4.1 Vivero
wreck_sed01_aban2_wine -25 -13 -14 5.4 Taxi de estación
busstop_village_sign 39 -61 11 4.4 Parada
misc_bench3 50 -51 22 4.2 Andén del autobús
misc_bench4 -10 53 24 3.7 Sendero alto
Patio -2 -57 -10 3.9 Recogida de vidrio
""")
seccion('KR',"""
misc_noticeboard2 -55 30 28 3.5 Salvamento
misc_bench4 -64 28 -12 3.4 Guardias
misc_boxwooden -39 23 61 3.7 Repuestos
misc_barrelempty -42 34 9 2.8 Cubos
boat_small3 -18 44 31 5.3 Reparación en tierra
misc_fishinggear2 -34 61 33 4.2 Redes al sol
misc_bench2 -9 -12 178 4 Rada
wreck_hb02_aban1_black -54 16 40 4 Casa del práctico
misc_well_pump_yellow -41 8 40 4 Agua dulce
""")
seccion('SE',"""
Huerto 26 52 15 4.2 Plantel
misc_hutch 7 48 -22 5 Conejos
misc_postbox1 29 35 24 3 Correo de la curva
misc_bench3 7 23 35 3 Espera del cartero
Pausa 18 77 9 5 Merienda
misc_well -29 -4 -24 4.1 Pozo
misc_woodreserve -26 -45 63 3.6 Madera seca
boat_small1 -47 -20 -27 4.1 Orilla baja
misc_fishinggear1 -40 -18 -27 4.1 Aparejos
""")
seccion('SH',"""
boat_small8_red 31 -21 38 4.2 Chalupa en reparación
misc_fishinggear1 18 -34 -13 3.9 Redes de taller
Aserrado -6 -46 23 4.3 Tablas de quilla
Cajas -20 -31 -11 4 Plaza de reparto
misc_bench4 -10 -40 -20 4.2 Frente de los talleres
misc_noticeboard2 -32 -37 1 4 Turno del varadero
shed_open_sideroof 49 -46 -173 5.2 Almacén ligero
wreck_offroad02_aban1 -59 -33 -43 4.6 Arrastre
misc_well_pump_blue -32 -3 32 3 Agua
misc_coil -57 -13 0 3.4 Cable
""")
seccion('KI',"""
city_stand_fastfood 21 -34 52 4.2 Cafetería del paso
misc_bench2 31 -29 25 3.1 Mesa del cruce
misc_noticeboard1 20 -20 -14 3.6 Horarios
garbage_bin 16 -28 -14 2.9 Papelera
wreck_truck01_aban2_blue 13 -56 32 4.5 Transporte de paso
Taller 28 -66 26 4.6 Recambios
wreck_sed01_aban2_wine -30 -38 74 4.4 Aparcamiento
misc_postbox2 40 -16 -128 3.1 Correo
misc_well_pump_blue -13 -18 18 4 Patio de vecinos
misc_seesaw 0 -43 12 4.5 Juego
""")
seccion('VS',"""
Huerto -44 -26 -16 5.3 Invernadero de rosas
misc_greenhouse -35 -26 -5 5.3 Semillero de verano
Huerto -38 10 -28 4.2 Semillero de sombra
misc_greenhouse 37 52 5 4.3 Plantones del norte
misc_well -43 -8 -3 3.7 Pozo del vivero
misc_boxwooden -54 -12 -3 3.2 Cajas del huerto
misc_bench5 -44 -17 8 3.1 Sombra
shed_open_small 38 29 18 5.4 Tierra vegetal
wreck_offroad02_aban1 44 19 10 4.3 Transporte
misc_postbox1 -14 6 91 3.3 Buzones
""")
seccion('NI',"""
misc_pallets1 40 -25 -22 3 Arcilla
Carga 47 -36 -41 4.4 Tablas para el horno
misc_boxwooden 35 -18 4 3.1 Moldes
misc_noticeboard2 23 -39 -16 4.1 Guardias
misc_bench5 32 -33 -96 3.8 Reposo de los alfareros
misc_well_pump_yellow 6 -40 -16 3.7 Fuente
wreck_truck01_aban2_blue 76 -18 -20 4.5 Reparto
wall_cbrk_5_d 75 -36 -7 3.6 Ejemplo de aparejo
wall_cbrk_5 69 -38 -7 3 Muro bajo
shed_m2 53 -78 32 4.4 Almacén de herramientas
misc_well -12 -43 5 4.2 Agua de vecinos
""")
# Los valles
seccion('VO',"""
Mercado -58 19 47 5.2 Puesto de verduras
city_stand_fastfood -44 31 208 5.4 Taberna portátil
misc_woodtable_outdoor -51 14 49 4 Puesto de flores
misc_boxwooden -53 13 47 3 Cajón de verdura
misc_well -41 21 -70 4 Pozo del mercado
misc_noticeboard1 -43 30 134 3.6 Mercado de productores
misc_bench3 -65 10 -54 3 Parada
Cajas -87 26 39 5 Sueros y cántaros
wreck_truck01_aban2_blue -92 -21 123 5.4 Reparto
misc_haybale -110 -3 8 4 Paca suelta
Paja -22 -35 14 6 Pacas
misc_postbox2 -11 36 7 3 Buzón
""")
seccion('BV',"""
misc_bench3 -29 -16 -37 3.9 Parada del río
misc_noticeboard2 -37 -11 41 3 Avisos del colmado
Cajas -52 -20 11 4 Cajones de leche
misc_table_camp_small -38 -24 73 4.5 Comer junto a la tienda
misc_well_pump_blue -61 -33 17 4 Bomba
misc_doghouse -65 -40 7 4 Caseta
misc_postbox2 -18 -11 5 3 Cartas
""")
seccion('VY',"""
misc_bench5 -83 16 -41 4.2 Sombra junto al sendero
misc_bench4 -92 6 129 4.6 Entrada a la bajada
misc_noticeboard1 -45 15 73 4 Excursiones
misc_well -17 13 -25 4 El camino de las dachas
Huerto 21 -36 -35 5.4 Judías
misc_greenhouse -18 36 -15 5.2 Huerto
Pausa 11 55 -23 5 Almuerzo de domingo
misc_postbox1 -37 -23 44 3 Cartas
misc_seesaw 16 -20 10 5 Balancín
""")
seccion('SV',"""
misc_bench3 -21 -52 6 4 Bajada al río
misc_noticeboard1 -15 -63 132 3.7 Avisos de pesca
misc_well_pump_yellow -52 -42 -33 4 Bomba de riego
misc_greenhouse -77 -32 23 5.1 Cultivo alto
misc_hutch -64 -35 -21 4 Conejos
misc_greenhouse -84 -72 -17 5.5 Huertos
Pausa -100 -64 -5 5.6 Última huerta
misc_postbox2 -70 -61 -8 3.2 Correos del valle
""")
# Bosque meridional
seccion('PL',"""
city_stand_grocery -56 -15 -24 8 Mercado de setas
Cajas -60 -19 2 3.4 Cestos
misc_table_camp_small -50 -10 3 3.4 Mesa de pesaje
misc_bench3 -45 -13 7 4 Espera
misc_noticeboard2 -67 -11 17 4 Calendario del monte
misc_well_pump_blue -41 3 12 4 Bomba de mano
misc_barrelempty -72 -33 -11 3.7 Agua de lluvia
wreck_offroad02_aban1 -27 -45 62 4.5 Camioneta
""")
seccion('SK',"""
Aserrado -56 23 7 5 Tablones secos
misc_timbers1 -73 29 -41 5 Troncos
misc_woodpile_forest1 -69 27 33 4 Leña seca
misc_woodpile_forest2 -69 31 32 4 Leña recién partida
shed_open_sideroof -49 63 127 5.3 Secadero
Corte -49 50 93 4 Tajo
misc_bench4 -50 12 -23 3.5 Pausa
misc_noticeboard1 -43 31 -21 4 Partes de corta
wreck_truck01_aban1_orange -83 0 -7 5 Camión de troncos
""")
seccion('BA',"""
Taller 56 26 8 4.7 Reparación de aperos
Carga 66 40 -7 4.4 Envío al ramal
wreck_truck01_aban2_blue 76 41 58 5 Furgón
wreck_offroad02_aban1 46 20 -69 4 Vehículo en el patio
fuelstation_feed_nofuel 67 5 79 4 Surtidor sin servicio
misc_well -42 -20 24 5 Pozo
Paja -58 10 2 6 Heno de reserva
misc_haystack -68 13 -23 5 Alpaca caída
misc_postbox1 18 25 21 3.3 Cartas de la estación
misc_well_pump_blue 27 23 14 4.1 Riego
""")
# Antes de la capital
seccion('KS',"""
misc_bench1 -21 -28 -52 4.2 El alto
misc_well_pump_yellow -30 -19 23 3.8 Agua
misc_noticeboard1 -27 -34 17 4 Tablero
misc_postbox1 -13 -24 18 3 Correo
Corte -72 -27 -15 4 Comercial de leña
misc_chickencoop -91 -49 -20 4.5 Aves
misc_greenhouse -58 -18 2 5 Jardín del alto
""")
seccion('PU',"""
misc_advertcolumn -19 52 -21 4.3 Programas del liceo
misc_bench1 -16 47 18 4 Banco de la plaza
misc_bench1 -2 58 2 4 Banco del jardín
misc_bench2 -3 42 17 3.2 Espera
misc_noticeboard1 -20 62 -16 4 Clases
city_stand_news1 -41 33 15 4.7 Kiosco de papelería
misc_postbox2 -37 41 -23 3.8 Correo vecinal
Comida -72 40 56 5.1 Mesas del bar
misc_sandbox 47 65 25 5.1 Patio de la escuela
misc_seesaw 56 67 9 5 Balancín
misc_bench2 50 74 -14 5.4 Árboles del colegio
misc_greenhouse -34 78 22 5.2 Huerta
wreck_sed01_aban2_white -52 17 27 4.4 Familiar
misc_well 0 32 12 4 Fuente de la calle
""")
# Aldeas. Detalles ligeros junto a los dos patios existentes, sin calles adicionales.
seccion('LY',"""
misc_bench4 -5 9 -159 3.2 Cielo del golfo
misc_fishinggear1 -22 5 53 3.9 Aparejos
misc_boxwooden -21 2 -8 3.4 Cesta
""")
seccion('ST',"""
misc_noticeboard1 -11 4 41 3.4 Final de la excursión
misc_woodreserve 8 -14 -22 3.1 Cobijo
misc_postbox1 -10 17 21 3.3 Buzón alto
""")
seccion('KP',"""
misc_bench5 -29 27 33 3.1 A la fortaleza
misc_postbox2 -11 -3 39 2.8 Cartas
""")
seccion('NZ',"""
shed_w4 6 -29 -50 4.2 Cobertizo bajo
misc_woodblock -10 -12 -47 3.1 Tajo a cubierto
misc_barrelempty -4 10 5 2.8 Agua de lluvia
""")
seccion('MS',"""
misc_boxwooden 5 1 -12 3.9 Jabones
misc_woodblock -12 13 43 2.6 Leña
misc_postbox1 12 -11 61 3.5 Correo
""")
seccion('LI',"""
misc_woodpile_forest1 -12 11 15 3.1 Almacenamiento de resina
misc_barrelempty -9 12 -20 2.6 Bidón de resina
misc_boxwooden 3 -13 -14 2.9 Herramienta
""")
seccion('RD',"""
misc_bench5 -12 0 59 3.2 Parada junto al Tigoda
misc_noticeboard2 -9 3 26 3.2 Último claro
misc_postbox1 3 -9 -18 2.9 Correo
""")
seccion('SP',"""
boat_small1 -20 0 35 4 Barca de orilla
misc_fishinggear2 -6 -5 65 3.4 Redes
misc_barrelempty 8 8 23 3 Cubos
""")
seccion('GL',"""
Paja 13 -9 24 4 Heno de la granja
misc_haystack 19 -8 0 3.4 Paja
misc_feedrack -15 -15 5 3.3 Pesebre
""")
seccion('YE',"""
misc_well -1 -12 45 4 Pozo del sendero
misc_postbox2 2 9 -27 3.1 Correo
misc_woodreserve -19 6 -36 2.9 Madera seca
""")
seccion('ME',"""
misc_bench5 -3 4 11 3 Descanso de la pasarela
misc_boxwooden 11 -4 33 3.4 Repuestos
""")
seccion('LP',"""
misc_noticeboard2 17 8 -16 3 Encrucijada del bosque
misc_bench3 11 5 -33 3.2 Camino de Luga
misc_postbox1 -6 -9 32 2.9 Correo
""")
seccion('LD',"""
misc_greenhouse 15 13 -7 4.2 Invernadero
misc_well_pump_blue 3 6 -22 3.8 Agua del huerto
misc_woodtable_outdoor -10 12 22 3.6 Mesa para la miel
""")
seccion('DU',"""
misc_fishinggear1 8 4 48 4 Aparejos del Ilmen
boat_small2 20 21 42 3.7 Reparación de la chalupa
Corte -3 -28 42 3.2 Leña de invierno
""")

# Hitos de agua. Mantener el embarque libre y la silueta limpia.
seccion('P01',"""
misc_bench4 -12 3 117 3 Banco del farero
misc_boxwooden -4 -11 -37 2 Cajón de lentes
""")
seccion('P02',"""
mil_fortified_nest_big -15 7 172 6 Batería de costa
ruin_corner1 -28 15 22 4.7 Esquina vencida
ruin_wall -17 25 2 4.6 Pared al mar
ruin_corner2 -5 22 -13 5 Restos de la segunda sala
ruin_rubble -28 4 15 5 Abatimiento
rubble_bricks1 -8 16 21 3.2 Zócalo de ladrillo
mil_fortified_nest_small 6 6 159 3.8 Primer puesto
misc_noticeboard1 3 -6 109 3 Croquis de la batería
""")
seccion('P03',"""
power_transformerstation_big 30 -6 164 5 Transformadores de potencia
power_transformer_small 15 -14 -12 4.4 Segunda línea
power_transformer_small 21 -15 -10 3.6 Tercera línea
wall_fen1_5 12 -2 -12 2.5 Malla oeste
wall_fen1_5_hole 17.12 -3 -12 2.5 Malla rota
wall_fen1_5 24 3 1 4 Norte
Cable -9 -14 -15 4 Bobina de cobre
misc_coil -13 -14 15 4 Bobina de repuesto
lamp_ind 5 -11 70 3.1 Luz de averías
misc_noticeboard2 -4 -10 11 2.4 Tablón de riesgos
""")
seccion('P04',"""
misc_noticeboard2 4 -2 -11 4 Avisos del dique
garbage_bin -4 1 45 3 Cubo
""")
seccion('P07',"""
wreck_truck01_aban2_blue -19 16 -123 6 Camión para retirar
wreck_hb02_aban1_black -33 2 32 4.5 Chasis 1
wreck_sed01_aban2_wine -32 -8 -2 5 Chasis 2
wreck_offroad02_aban1 -27 -7 -8 6 Coche del guarda
Taller -21 -7 12 3.2 Ruedas y palés
misc_tirepile_group -33 6 32 3 Neumáticos recuperados
Cable -4 9 10 3 Carrete
wall_tin_4 -21 22 -6 3.4 Chapa
wall_tin_4_2 -16 21 -6 3.4 Chapa doblada
lamp_ind -11 -3 26 3 Luz sobre puerta
misc_boxwooden -8 -2 9 3 Dinamos
""")
seccion('P08',"""
misc_woodpile1 -6 -8 -16 3 Bajo los pinos
misc_bench3 4 -4 -3 3 Último banco
misc_noticeboard2 -3 3 55 2.5 Refugio de senderistas
""")
seccion('P12',"""
misc_greenhouse 25 4 19 4.9 Bancal de esquejes
misc_greenhouse 31 6 19 4 Bancal alto
misc_greenhouse 31 16 12 5 Semillero de primavera
misc_greenhouse 24 13 19 4.8 Cajoneras del norte
misc_greenhouse 16 -10 -27 4.4 Línea baja
shed_w3 10 2 19 5 Herramientas de podar
misc_well_pump_blue 16 5 -48 3.5 Toma de riego
misc_barrelempty 20 -4 45 3 Agua de lluvia
misc_barrelempty 21 -4 -4 2 Rebosadero
Cajas 37 8 15 4 Reparto
Postes 33 21 15 4 Valla rota
misc_boxwooden 12 -1 20 2 Bandejas
""")
seccion('P13',"""
Paja -17 6 -4 4.5 Balas bajo cubierta
farm_strawstack -25 11 27 5 Reserva de forraje
misc_haybale -13 7 18 2.6 Forraje nuevo
wreck_truck01_aban1_orange 15 -15 39 5 Cereal para pesar
Carga 1 -12 178 4 Palés vacíos
misc_pallets2 -17 -14 -4 2 Repuesto
lamp_ind 15 7 80 4 Faro del turno
misc_noticeboard2 2 8 8 3 Tabla de pesadas
""")
seccion('P14',"""
mine_rail_tram -14 17 -71 3.5 Vagoneta detenida
mine_rail_tram -11 18 -77 3.5 Techo de la criba
quarry_hammermill -21 24 -14 6 Martillos
wreck_truck01_aban1_orange -31 18 -165 6 Transporte de áridos
rubble_concrete1 -32 30 -22 5 Restos de bancada
Cable -14 3 18 3 Cable de arrastre
wall_tin_4 -11 28 168 3.7 Cierre de chapa
wall_tin_4_2 -16 29 168 4 Chapa golpeada
misc_tirepile -4 6 90 4.1 Ruedas
""")
seccion('P15',"""
misc_feedrack 13 10 22 4.2 Comedero
misc_feedshack 25 12 6 6 Guarda de forraje
Corte -6 8 12 5 Leña del guarda
misc_noticeboard1 -4 -7 -59 3 Avisos de caza
misc_well 8 6 22 3 Lavado
""")
seccion('P16',"""
misc_woodpile_forest1 -7 -10 -16 4 Primera estiba
misc_woodpile_forest2 -12 -9 -19 4 Segunda estiba
misc_timbers_log5 -8 -18 67 5 A la espera
misc_boardspack1 14 12 5 4 Secado al sol
misc_boardspack1 18 13 9 4 Segunda pila
misc_boardspack1 8 11 11 3.8 Tablas de refuerzo
misc_timbers_log1 -4 -14 -40 3 Tocón caído
Corte 22 -5 27 5 Leña corta
""")
seccion('P18',"""
misc_bench3 -5 1 -15 3 Reposo alejado de los juncos
misc_noticeboard2 7 -1 61 2.7 Guía de aves
""")
seccion('P19',"""
Corte 8 -4 41 4 Leña del vigía
misc_bench5 -9 4 -114 3 Banco del vigía
misc_noticeboard1 -7 -7 136 3 Tabla de guardias
""")
seccion('P20',"""
misc_timbers4 -17 9 4 5 Rollizos del ramal
misc_timbers1 -9 12 -6 5 Rollizos cortos
misc_woodpile_forest2 -3 12 -16 4.4 Recortes
wreck_truck01_aban2_blue -24 -5 61 5.2 Transporte de madera
misc_boardspack2 13 -7 -19 4 Lotes para vehículo
misc_boardspack2 20 -7 -19 4 Listones de pino
misc_timbers_log5 33 -13 -19 4 Últimos troncos
Corte -14 -11 15 4 Despuntes
misc_pallets2 0 -19 6 3 Salida de palés
lamp_ind -7 7 -60 3 Mástil
""")
seccion('P21',"""
Comida -6 17 10 4.4 Sombra del comedor
Pausa -14 17 -4 4 Terraza vieja
wreck_caravan_wbrown -23 2 -12 5 Caravana
wreck_hb01_aban2_white -16 -11 110 5 Aparcamiento
Taller -13 -20 2 5 Parcheo de rueda
misc_well_pump_yellow -20 -6 39 3 Agua de la venta
garbage_container -15 10 15 3 Recogida
sign_parking 6 12 94 3 Desvío
misc_bench1 3 -9 87 4.2 Banco de espera
""")
seccion('P22',"""
misc_fishinggear1 -17 -4 96 4 Aparejos al viento
misc_fishinggear2 -23 -6 99 4 Tendido de redes
boat_small8_red -29 6 -16 6 Quilla en seco
boat_small2 -19 7 -67 4.5 Embarcación pequeña
misc_barrelempty -9 7 27 3 Salmuera
Cajas -4 -5 11 3.4 Cajas de captura
misc_bench3 -14 4 45 3 Banco de reparación
""")
seccion('P23',"""
misc_woodpile1 -2 -2 14 2.1 Leña del paso
misc_woodblock -2 0 0 1.8 Tajo
""")
seccion('P24',"""
Comida -15 -13 -38 5 Comedor de verano
misc_table_camp_small 6 -21 21 4 Fogón frío
misc_chair_camp1 5 -19 -90 2 Silla plegable
misc_chair_camp1 7 -20 141 2 Silla movida
Corte -14 -19 18 5 Astillas para el campamento
misc_noticeboard1 -15 -1 54 3 Itinerarios
misc_boxwooden 12 -12 14 4 Fogones desmontados
""")
seccion('P25',"""
misc_barrelempty -12 9 31 3.7 Depósito de agua
misc_boxwooden -11 -2 -17 3.8 Preparación de alzas
misc_woodtable_outdoor 3 8 19 3.4 Mesa de extracción
Postes -4 16 15 4 Lindero de colmenas
misc_well_pump_yellow -18 -4 51 3 Agua para lavar
""")
seccion('P26',"""
boat_small10_blue 13 -4 -35 5.5 Barco en reparación
misc_fishinggear2 1 -9 -11 4.3 Redes de la orilla
misc_boxwooden -8 -7 -38 4.2 Pesca del día
misc_bench3 -1 7 -41 3 Banco del carpintero
misc_noticeboard2 17 -10 46 3 Avisos de embarque
""")
seccion('P27',"""
wreck_offroad02_aban1 23 -10 154 5 Todoterreno de trabajo
wreck_truck01_aban2_blue -1 9 -34 4.8 Entrega de maquinaria
Taller 2 -7 48 4 Ajuste de neumáticos
misc_tirepile_group 9 9 2 3.3 Rodamientos
Carga 31 10 -16 5.2 Palés a la intemperie
misc_coil 20 -17 -22 4 Cable de grúa
misc_pallets3 19 -6 -16 3 Chatarra
lamp_ind 30 -9 99 4 Mástil del patio
misc_well_pump_blue 39 -5 33 4 Surtidor de agua
""")
