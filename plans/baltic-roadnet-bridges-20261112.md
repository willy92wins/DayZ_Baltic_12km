# Q03/Q05: Roadnet completo y superficies de los puentes

Codex ejecutor. Consumidor: huellas/accesos Q05 del plan global, no sólo ejes.
No colocar ni modificar piezas hasta disponer de sus caras y poses completas.

## Descubrimiento y anclas [EXACT]

WRP compilado histórico SHA0da63d3f, copia ya respaldada en scene-poses/product.
Tabla de modelos [15122159,15353563); objetos [16829521,181846993),2578398x64B.
tools/road_oprw_consumer/reader.py:43-127 contiene Reader/tree/block verificados;
:214-232 describe el perfil Roadnet probado en laboratorio. No ampliar sus
límites ni convertirlo en decoder general de todo el WRP de producción.

Lectura exploratoria acotada60s: primer intento rechazó ENTITY_PROFILE porque
el contador real es6553; segundo rechazó ASCII usando el registro histórico de
16B después de los nombres. Inspección literal muestra20B: tresfloat32 y dos
uint32 opacos. Recorrido con ese perfil en1.641s termina EXACTAMENTE en16829521.
6553registros de clases acaban en16064044; Roadnet[16563692,16829521),265829B,
65536celdas,16no vacías,28piezas: metal25=15,wood25=8,wood50=4,wood50_1=1.
Prefijo[15353563,16829521) SHA61f2e60ee99ee5bbb1cc37267939b76102f69b8ce21a86d0bad64243962f6423.
No interpretar los dos uint32 como IDs nativos. La guía histórica de Bohemia
https://community.bohemia.net/wiki/OPRW_v18_File_Format describe versiones17–24,
no acredita el perfil32; sólo orientó el descubrimiento. Los bytes reales y el
enlace al censo de poses serán las pruebas de este archivo concreto.

## Implementación [DESIGN]

Congelar prefijo/cabecera y dependencias; fuentes inmutables rehasheadas.
Recorrer clases, dos quadtrees, dos bloques LZO y TODO Roadnet. Consumidor
reserializa independientemente cada registro de clases y todas las celdas de
Roadnet contra las regiones originales, sin buscar strings/IDs como ancla.
Vincular las28piezas por nombre+12float32 exactos al censo de poses completo;
rechazar ambigüedad/duplicado/omisión. Conservar puntos/tipos/uint32 opacos.

Guardar todas las caras y vértices Roadway de esas instancias para las cuatro
hipótesis ya declaradas. No bbox ni anchura derivada de ejes. Locales/centros/
matrices son float32 literales; productos de dosfloat32 son exactos enfloat64,
math.fsum redondea la suma final. Consumidor Decimal384 comprueba cada coordenada
con otro cálculo. Cara/índice/orden/arity íntegros, sin triangular quads a gusto.
No aceptación nativa del marco de los puentes ni conducción/agua/exposición.

VERDE: ROADNET_BRIDGE_SURFACES_VERIFIED para ESTE WRP,28joins únicos y todas las
caras bajo4hipótesis; cero piezas de calzada sólo en este Roadnet serializado.
Negativos: clase truncada/cambiada, celda/registro omitido/extra, punto/pose/ID
alterado, enlace ambiguo, centro/signo/transpuesta, cara/vértice perdido.
No heredar el raw_row nativo de3carreteras a los4puentes ni cerrar Q05 global.

Presupuesto: autoría+primera validación1800s; ejecución completa240s, cada fase
90s y1GiB RSS muestreada; <=32MiB salida, <=24fuentes. Una Claude180s; integración
de hallazgos materiales300s TOTAL, fases<=90s. Deadline agregado antes de cada
fase y retiro al agotarlo. Rutas nuevas roadnet-bridges-20261112; R0 inmutable.
Cero build, juego, computer use o despliegue. Una revisión y una integración.

## Resultado

ROADNET_BRIDGE_SURFACES_VERIFIED:28joins únicos,519caras por frame y3776vértices
en4hipótesis.6tests y Claude SOUND-with-fixes adjudicado; consumidor R1 sobre
las mismas salidasR0, sin reconstruir. Plazos por fase y agregado cumplidos.
No otros modelos Roadnet en este WRP. Marco nativo y accesos Q05 abiertos;
los conectores Roadnet no son una prueba de coincidencia con el tablero.
Detalle: reviews/baltic-roadnet-bridges-20261112/adjudication.md.
