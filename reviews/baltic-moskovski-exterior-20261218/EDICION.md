# Moskovski · Estación, marquesina y andén

M01 es una estación estática atravesable entre la plaza y las vías. La sala y el vestíbulo conservan su interior. La torre, la taquilla y el ala este permanecen cerradas. Falta el minutero en la esfera sur. La pieza desprendida descansa sobre el borde de la marquesina.

## Actualización de una rama con M01

El mapa de partida es `1b3d9e12`. El paquete completo se instala como una sola versión para pruebas. Para integrar esta pieza con el trabajo de los otros solares, descomprimir `Moskovski-M01.zip` en una carpeta aparte y usar el contenido de `listo` en la fuente de la rama receptora. El paquete contiene 53 recursos de juego, los cinco modelos compilados y sus 48 archivos de materiales y texturas. Respetar las rutas desde `dayz_baltic_12km_dev`, el prefijo existente de `narva_trial` y los hashes de `integracion.json`.

Reemplazar el modelo de la estación y los cuatro modelos del tramo de cabecera. Los recursos de `rail` conservan sus propios orígenes y sus nombres. Antes de aplicar el cambio comprobar cada matriz y el hash de origen en `sustituir_vias`. Si una pieza ya cambió en otra rama, conciliarla antes de empaquetar. El material de las dos vías contiguas depende de `moskovski/muelle` y `moskovski/viajero`. En una instalación sin las piezas de la estación y sus texturas esto dejaría dependencias sin resolver.

Se conserva el WRP de la estación, la clase, los índices, las cotas y el árbol. Si el destino ya tiene M01, omitir el alta y el traslado. En `control/cambios.json` figuran las entradas del PBO contrastadas directamente con el mapa anterior. Para volver atrás en una rama intacta, recuperar juntos mapa y edición de `1b3d9e12`. En ramas compartidas, recuperar selectivamente los archivos modificados y retirar sólo las altas que queden sin referencias. Se incluye el MLOD de partida de las cuatro vías en `anterior`.

## Rama que parte del poblamiento bf7b112d

1. Integrar los mismos 53 recursos y comprobar los cuatro reemplazos ferroviarios. El resto de vías y las parcelas B01, U01 y U02 pertenecen a los trabajos correspondientes.
2. En la configuración fuente de Baltic, añadir `Land_baltic_moskovski_m01` a `units[]` y a `CfgVehicles`. La clase deriva de `HouseNoDestruct` con scope 1. La utilidad `sumar_clase.py` admite el config.cpp existente y la ruta de un segundo config.cpp nuevo. Rechaza una segunda alta o anclas ambiguas. Compilar la configuración resultante con CfgConvert.
3. En el WRP de destino incorporar solo el objeto de `registro.json` en X 8778,72, Y vertical 5,49118 y Z 10125,44. Usar sus 12 valores de matriz, incluido el pivote, sin recentrar. El eje X local gira 9,67° hacia Z y la fachada mira al azimut 170,33°. La reserva de 42 × 18 m incluye los remates y accesos del edificio.
4. El ID 19402512 y el índice de modelo 16929 son los asignados sobre bf7b112d. Si se fusionan varias altas, resolver los ID, las rutas de modelo, la celda, la clase y el símbolo con el conjunto real. Mantener el haya 17055689 con la única recolocación indicada en `registro.json`. Si está en destino, conservarla. Ante cambios de posición o cota en la otra rama, ajustar el apoyo respecto al suelo local.

## Material editable y paso

Los archivos `Moskovski.blend` y `Anden.blend` se abren en Blender 5.1.1 en metros y comparten el origen de la estación. Las colecciones de obra son **Estación M01** y **Cabecera · M01**. Para verlas juntas, anexar la colección del edificio al archivo del andén manteniendo las coordenadas. Las luces, cámaras y superficies de terreno de **Estudio** sirven sólo para la inspección. Las texturas están empaquetadas en los dos archivos. El MLOD de cada modelo conserva su propio sistema de coordenadas del juego y las capas técnicas. Utilizar las versiones ODOL de `listo` en el juego.

La plataforma mide 76,47 m en dos piezas de 3,18 m de ancho. Las nuevas tablas de pie absorben la diferencia entre terreno y rampa. Los once volúmenes de los bancos y carteles quedan junto al margen exterior. Ver `control/transito.json` para la medida de la rampa y el paso libre en curva. La prueba de `paso.json` comprueba el cruce del edificio contra su acceso anterior. El perfil de `control/continuidad.json` cubre el paso sobre las piezas definitivas en la visita `dd25af58`. El cotejo de `control/acabado.json` acredita que el único archivo cambiado después es `revoco_nohq.paa`, con el grano del paño oeste reducido en la zona de cal sana. Mantener libres las puertas locales oeste (−18,50 y +4,80) y sur (0 y −6,50).

El módulo no lleva control de pruebas ni malla de IA. La malla antigua se conserva en el mapa completo hasta la integración final del mundo.
