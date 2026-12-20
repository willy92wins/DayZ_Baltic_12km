# Baltic · La frontera y los oficios

**20 de diciembre de 2026.** La entrega `fec5cb9a` continúa el mapa de Kingisepp `2efed5b9`. Reúne doce hitos y dieciséis escenas de vida cotidiana. Esta carpeta recoge la autoría y las pruebas. Los modelos, los binarios, las fotografías y los ficheros de edición permanecen en el archivo privado del proyecto.

| Contenido | SHA-256 |
| --- | --- |
| Mapa con 27 PBO | `fec5cb9a10498777bff2119e850e95452dfa3166093f5cd0af36c8d9c76c5e4b` |
| Mundo compilado | `35f2b73a21223b8d10d445bfb941c31c3a644aed1ec09dfbfe7813596e99caa3` |
| Edición | `4e284b33e125bf6b1eb98c25c9d8c3b08112f68efc8c749ff72392476a9da70a` |
| Galería con originales | `d992029ef2cb1413747a8ad82b8d3da92eb13cf2c453c1a282d7bd2fea0920b0` |

## Cambios que se ven al recorrerlo

En **Koporye** se entra por un control de doble vallado. El puente de piedra cruza una vaguada seca y el portón abierto conduce al patio. El apeadero sigue la vía. La isba y la casa de baños quedan fuera del recinto.

En **Mgá** la salida trasera llega a las vías por una rampa. Tras la primera visita se retiraron los helechos que aparecían en el paso. La fachada dice «МГА» y el panel de circulación representa el trazado de Baltic. Se mantienen los archivos de origen del puesto de señales en el paquete de edición.

El patio de secado comunica con el **ahumadero de Gdov**. En **Shlisselburg** los carriles del varadero parten de la carpintería y se sumergen en el Ládoga. La barca está sobre dos caballetes, alineada con el cabrestante.

En **Narva** el portón 3G queda en el ramal de inspección. Es posible rodear el recinto aun con la hoja cerrada. La torre y la oficina de pasaportes están al otro lado, en **Ivangórod**. Se colocaron 20 elementos del montaje de referencia. El generador se reserva para la economía.

## Dónde están los oficios

Los centros se expresan en metros del mundo. La última columna identifica la fotografía principal del recorrido.

| N.º | Localidad | Escena | X / Z | Foto |
| --- | --- | --- | ---: | --- |
| 01 | Bolshaya Vruda | Parada del pez de vidrio | 5340,4 / 7064,6 | V28 |
| 02 | Moskovski | El último periódico | 8748,0 / 10101,9 | V29 |
| 03 | Gdov | Báscula del lago | 1285,8 / 3197,9 | V30 |
| 04 | Ust-Luga | Hospital de boyas | 3044,1 / 8589,2 | V31 |
| 05 | Mgá | Bicicletas del turno de noche | 10538,0 / 9065,7 | V32 |
| 06 | Begunitsy | Cartelera del cine de verano | 5708,1 / 8116,8 | V33 |
| 07 | Sestroretsk | El correo de las dachas | 7553,8 / 11075,9 | V34 |
| 08 | Narva-Jõesuu | Semáforo de temporal | 1899,7 / 7342,4 | V35 |
| 09 | Sillamäe | Vestidores del paseo | 1148,5 / 7003,9 | V36 |
| 10 | Tosno | La última recogida | 10258,1 / 7845,6 | V37 |
| 11 | Gátchina | Carrusel de las golondrinas | 8138,0 / 8091,5 | V38 |
| 12 | Slantsy | El cambio de turno | 2559,8 / 4757,8 | V39 |
| 13 | Mshinskoye | La libreta del humedal | 8445,5 / 6186,9 | V40 |
| 14 | Liubochazhie | Los resineros | 5644,6 / 4509,7 | V41 |
| 15 | Maly Sabsk | Lavadero del Saba | 4775,9 / 5426,9 | V42 |
| 16 | Nóvgorod | Banco del restaurador | 11435,6 / 2025,2 | V43 |

Los seis primeros encargos proceden de sus autores. Para los diez siguientes trabajó un agente por escena a partir de una referencia generada desde varias perspectivas. El álbum conserva las diez referencias y tres renders por escena. Se verificaron 27 pares de modelos de esos diez paquetes. Todos usan alguna textura del juego, junto a materiales propios para letras, colores y desgaste. Las vistas de Blender y las del motor se presentan por separado.

En Moskovski se conserva el identificador `19401527` al sustituir la antigua caseta. El banco de lámparas de Slantsy lleva una solera bajo los seis pies y una cubierta de chapa. Los encargos 08, 10 y 13 suman siete variantes a las que se añadió `class=house` en la geometría. El primer intento omitía cuatro clases en el terreno. Se cotejaron las superficies y se releyeron las clases en el WRP final. Para editar hay que partir de las variantes corregidas.

## Alcance y comprobaciones

- El WRP contiene 2.586.404 objetos, 308 más que la base, y conserva las 2.792 vías. Se modificaron 414 nodos de altura. La última fase de oficios conservó el relieve de la entrega de frontera.
- El cotejo cubre los 21 objetos de las 16 escenas, sus transformaciones y las clases de los modelos de cada encargo. La menor separación calculada entre los volúmenes de colisión de las escenas y la vegetación es 0,898 m.
- Se midieron 21 itinerarios en la geometría compilada. En Narva se conservaron los nueve tramos del puente y los enlaces. El punto más próximo de las geometrías añadidas queda a 1,199 m de las superficies de circulación. El portón ocupa 0 m² de calzada. Al desplazarlo sobre ella en el control negativo la intersección sube a 50,49 m².
- La edición incluye 1.473 pares MLOD y ODOL. Se cotejaron 3.824 recursos y, aparte, el mundo, la configuración y la malla. El índice de la edición tiene 6.885 entradas.
- Las cuatro visitas con fotografías aportaron 19, 18, 19 y 6 originales. La entrega actual tiene 25 imágenes, incluidas las dieciséis escenas y los tres cambios de Mgá. Las 37 anteriores llevan su versión. V11 junto al tren conserva la primera toma porque el personaje se movió en los dos intentos posteriores.
- El servidor completó las visitas sin errores de script. Los registros conservan avisos de configuración y carga. La revisión de los avisos no encontró referencias a los modelos examinados. El programa del cine queda parcialmente oculto por el reflejo del cristal.

La comprobación en el juego fue visual. Las distancias calculadas no acreditan conducción, navegación, interacción con puertas ni rendimiento. Falta completar el entorno de Tosno, Gátchina, la cantera de Slantsy y Nóvgorod. San Petersburgo queda como última ciudad, con su metro por planificar. La malla de IA conservada de la entrega anterior sigue pendiente hasta cerrar la geometría.

## Fuentes y trazabilidad

| Tarea | Punto de entrada |
| --- | --- |
| Primeras seis colocaciones y resto de oficios | `fuentes/sembrar20.py:54`, `fuentes/puestos20.py:90` |
| Cambios en el puesto de señales y en Slantsy | `fuentes/mando20.py:6`, `fuentes/nudo20.py:5`, `fuentes/resguardo20.py:7` |
| Clases de terreno y comparación de modelos | `fuentes/clases20.py:9` y `:35` |
| Compilación y relectura del WRP | `fuentes/sector20.py:114`, `fuentes/mundo20.py:134` |
| Pasos, puente y escenas | `fuentes/rutas20.py:25`, `fuentes/cruce20.py:6`, `fuentes/control_oficios20.py:37` |
| Revisión del paquete y la edición | `fuentes/paquete20.py:49`, `fuentes/edicion20.py:32` |
| Fotos y archivo de la entrega | `fuentes/galeria20.py:19`, `fuentes/acta20.py:57` |

El manifiesto privado es `Baltic-Frontera.json`. La revisión de las vistas está en `evidencia/revision-juego.json`. Las fuentes dependen del entorno de edición de Baltic y de los lectores de versiones anteriores. El historial público conserva los cambios de código y la correspondencia con el historial local según las reglas de publicación del proyecto.
