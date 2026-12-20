# Moskovski · Estación M01

Este módulo contiene el edificio de viajeros, su reloj y la marquesina. La plaza, el quiosco, la rampa de madera, los topes, las vías y el andén ya forman parte de Baltic. Se mantienen los dos accesos permanentes. La torre y el ala este son espacios cerrados. Se ven las 18 h 12 en tres caras de la torre y en el reloj de sala. A la esfera que mira al andén le falta el minutero. La pieza desprendida descansa sobre la cubierta de zinc de la marquesina y se dobla al pasar el alero. El mobiliario y los cristales son estáticos. No incluye economía, sonidos propios, animación de puertas ni una malla de IA nueva.

## Trabajar con otras ramas

La entrega de mapa de esta sesión se montó sobre Baltic-Poblacion bf7b112d, mundo 483c45fa. Si ya hay otras obras en curso, conservar su mapa y aplicar M01 como un alta y un traslado de árbol. No combinar PBO completos que tengan el mismo prefijo. Guardar la pareja de mapa y edición anterior para poder volver a ella.

1. En Moskovski-M01.zip, la carpeta listo contiene el P3D ODOL y los 28 archivos de aspecto. Mantener el árbol desde dayz_baltic_12km_dev y el prefijo del PBO narva_trial. No se requiere otro PBO de ejecución. No enviar el MLOD al juego.
2. En la configuración fuente de Baltic, añadir Land_baltic_moskovski_m01 tanto a units[] como a CfgVehicles. La clase deriva de HouseNoDestruct con scope 1. La utilidad sumar_clase.py admite un config.cpp existente y la ruta de un segundo config.cpp nuevo. Rechaza una segunda alta o anclas ambiguas. Compilar la configuración resultante con CfgConvert.
3. En el WRP de destino incorporar solo el objeto de registro.json, en centro X 8778,72 e Y vertical 5,49118 y Z 10125,44. Usar sus 12 valores de matriz, incluido el pivote, sin recentrar. Los metros de Blender se convierten de X derecha, Y fondo y Z arriba a X, Y arriba y Z fondo. El eje X local gira 9,67° hacia Z y la fachada mira al azimut 170,33°. La reserva de 42 × 18 m incluye los remates y accesos.
4. El ID 19402512 y el índice de modelo 16929 son los asignados sobre bf7b112d. Si se fusionan varias altas, asignar un ID libre a cada una, resolver el índice por la ruta del modelo y recalcular la celda, la clase y el símbolo con el conjunto real. No copiar los índices ni las banderas del recorte de ensayo a un mundo distinto. El manifiesto integracion.json describe el resultado de esta rama. El resto de reservas sigue a cargo de sus sesiones.
5. El traslado de registro.json conserva el haya 17055689 para despejar la vista del reloj. Comprobar la ruta, el ID y la matriz de origen antes de mover el ejemplar y su símbolo. Si está en destino, conservarlo. Si la rama receptora ya ha cambiado su posición o la cota, resolver el apoyo respecto al suelo local antes de integrar. No duplicar el árbol.
6. Mantener libres las puertas locales oeste (−18,50 y +4,80) y sur (0 y −6,50), y el paso hacia la rampa existente, a la derecha de los topes al salir hacia las vías. Se puede consultar el itinerario en paso.json. No colocar mobiliario en ese paso. Esta edición no modifica alturas, pavimentos del terreno, carreteras ni vías. Regenerar la navegación de IA una sola vez cuando se cierre el mundo conjunto.

## Editables

El archivo Moskovski.blend incluye la colección Estación M01 a escala natural. Estudio es la escena de presentación con suelo, luz y cámaras, ajena al juego. La inspección se hizo reabriendo el archivo en Blender 5.1.1. El P3D de autor se encuentra en mlod, con sus cinco niveles visuales y capas de contacto, marcha, visión y fuego. La escena de Blender y el P3D nacen de la misma geometría paramétrica. Editar el Blender por sí solo no actualiza la colisión del P3D.

Las imágenes originales del modelo están en texturas. Para el juego se emplean CO, NOHQ, SMDI, el vidrio y la reja CA. Los mapas n y r son de presentación. El texto de los ocho RVMAT está en rvmat. Los tres conceptos de Gemini se usaron como referencia visual para esta arquitectura original. No son vistas de la estación terminada ni texturas pegadas al edificio.

## Edición acumulada

Baltic-Edicion.zip incorpora al índice del padre las rutas mlod y odol, los materiales en material y su fuente en material/fuentes. La información específica está en moskovski. La guía anterior de los solares y las capturas del padre se conservan como historia. El manifiesto externo de esta entrega es el acta de validación vigente. El archivo interno de obra se generó antes de probar el cliente.

La edición documenta el flujo del taller local. Para repetirlo se necesitan las fuentes y referencias locales de Baltic, las utilidades de DayZ 1.30, Python 3.12 y los datos de trabajo del proyecto. No se distribuye el catálogo de recursos de DZ. La entrega de juego ya está empaquetada. No depende de las herramientas de taller ni de los complementos temporales de diagnóstico.
