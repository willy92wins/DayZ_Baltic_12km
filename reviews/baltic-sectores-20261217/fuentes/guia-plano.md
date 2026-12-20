# Baltic · 12.288 m de lado
## Distribución propuesta

El plano propone 47 localidades y 27 puntos de interés en las 16 teselas del mapa de Baltic. Son ubicaciones para diseñar sobre ellas. Todavía no se han colocado edificios, calles urbanas, botín ni eventos. Los recorridos son referencias de diseño para ir a pie y permiten distinguir los accesos desde la carretera de los enlaces cortos con un camino. Las islas tienen otra lógica de llegada.

La opción A es mi propuesta de partida. En Baltic-Atlas.html puedes comparar las tres opciones por lugar, descargar tus elecciones y volver a abrir ese CSV en el mismo atlas. La opción A tiene un análisis de acceso más detallado que B y C. Cambiar de opción mueve el punto de referencia. Los itinerarios calculados para A no se trasladan automáticamente. El valor de agua y las envolventes de ramas son aproximaciones locales.

## Contenido

- 01-Implantacion.csv contiene los 74 centros propuestos.
- 02-Variantes.csv contiene las 222 opciones A, B y C con la orientación de entrada, desnivel local y vegetación próxima.
- 03-Entradas.csv describe la llegada a los cuatro núcleos principales y las diez cabeceras desde el borde de la carretera. La pendiente máxima se ha medido localmente. Difiere de la pendiente media del tramo.
- 04-Recorridos.csv ordena los puntos en sentido carretera → población. Cada secuencia vuelve a empezar en 1.
- 05-Propuestas.geojson separa las referencias OSM de los emplazamientos. Incluye los trazados en coordenadas geográficas para programas GIS.
- 06-Plano-local.json conserva las coordenadas del juego y las curvas de acceso con toda la precisión disponible.
- 07-Sectores.csv resume la intervención por sectores. La longitud de arcén suma ambos lados tratados.
- 08-Entorno.csv documenta la vegetación a 30 m de cada una de las opciones.
- 09-Red-local.json conserva los ejes locales de transporte para usarlos como referencia. El dibujo del atlas representa los ejes. Las anchuras de calzadas y puentes deben consultarse en la geometría del juego.
- 10-Carta.webp es la base del atlas a 4 m por píxel. Los arroyos se ensanchan en la representación para facilitar su lectura.
- sha256.json identifica el paquete de juego y cada fichero del plano.

## Lectura

En el mundo local, X crece hacia el este, Z hacia el norte e Y es la cota. El origen horizontal es la esquina suroeste. Las coordenadas de Terrain Builder ya llevan el desplazamiento del contrato del proyecto. El GeoJSON utiliza longitud y latitud en grados WGS84. Su referencia geográfica se calcula con el mismo origen y escala que el terreno. Las opciones de diseño están desplazadas respecto a los topónimos reales.

Los CSV usan UTF-8 con marca de orden de bytes, punto y coma como separador de campos y coma decimal. Los JSON conservan el punto decimal. Los nombres de lugar y las funciones de cada enclave son provisionales. El muelle propuesto de Ust-Luga se separa del núcleo histórico y Peterhof conserva una alternativa hacia la costa. El acceso a P01 requiere lancha. El posible búnker de P08 es una reserva de espacio.

## Dos decisiones de emplazamiento

En Begunitsy (L1219) recomiendo probar B para una aldea compacta de graneros y patios. El acceso a la pista pasa de 15,1 a 9,2 m y tiene más de 6 m de holgura hasta las primeras ramas bajas. A 16 m hay dos árboles en B frente a once en A. El emplazamiento se aparta 51 m de A y el terreno gana desnivel al alejarse del eje. Conviene conservar la linde y escalonar los patios. La referencia A queda disponible junto al topónimo. El archivo Baltic-Seleccion.csv activa esta única variante en el atlas sin alterar el plano base.

En Pushkin (L0088) recomiendo A. La opción C acorta el acceso, pero las ramas llegan a 17 cm del eje y hay tres ejemplares a menos de 6 m del centro. En A la misma zona permanece despejada.

Las distancias al ramaje son estimaciones a partir de los modelos del mapa. Los círculos de estudio permiten ubicar núcleos de actividad. Habrá que comprobar las huellas individuales al elegir cada construcción.

Referencias de población © OpenStreetMap contributors, ODbL 1.0.
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/1-0/
