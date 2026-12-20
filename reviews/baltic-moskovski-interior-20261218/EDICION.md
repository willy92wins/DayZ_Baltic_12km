# Moskovski · Interior de viajeros

## Actualización de la estación 16685721

En una rama que ya tenga la estación M01 de la entrega 16685721, **sustituir sólo los recursos de M01**. Descomprimir `Moskovski-M01.zip` en una carpeta aparte. La carpeta `listo` contiene el modelo ODOL y sus 32 archivos de aspecto. Mantener el árbol desde `dayz_baltic_12km_dev` al reconstruir el PBO principal `narva_trial`. Comparar las 33 rutas y hashes con `integracion.json`. En el juego se usa el ODOL.

Esta revisión añade la bóveda de escayola, casetones de la galería, terrazo con cenefa, revocos por paños y mobiliario de la sala. Conserva la torre con el minutero sur desprendido sobre el zinc. La torre, la taquilla y el ala este permanecen cerradas. Las piezas son estáticas.

La actualización conserva WRP, clase, ID de estación, apoyos y árbol. No volver a llamar a `sumar_clase.py`, añadir objetos ni repetir el traslado. En `control/cambios.json` figuran las entradas del PBO contrastadas directamente con el mapa anterior. Para deshacer esta revisión, recuperar la pareja de mapa y edición de 16685721 si la rama está intacta. Si ya hay otras obras, recuperar sólo los recursos anteriores de M01 y retirar el material `oficio` con sus tres mapas después de verificar que ninguna otra pieza lo usa.

## Primera instalación desde el poblamiento bf7b112d

Estas instrucciones son para ramas **sin M01**. La plaza, el quiosco, la rampa de madera, los topes, las vías y el andén ya forman parte del poblamiento. Conservar los cambios de las otras sesiones. Un mapa completo con otro PBO del mismo prefijo sobrescribiría su trabajo.

1. Incorporar los 33 recursos de `listo` con sus rutas originales. No se requiere otro PBO de ejecución.
2. En la configuración fuente de Baltic, añadir `Land_baltic_moskovski_m01` a `units[]` y a `CfgVehicles`. La clase deriva de `HouseNoDestruct` con scope 1. La utilidad `sumar_clase.py` admite el config.cpp existente y la ruta de un segundo config.cpp nuevo. Rechaza una segunda alta o anclas ambiguas. Compilar la configuración resultante con CfgConvert.
3. En el WRP de destino incorporar solo el objeto de `registro.json` en X 8778,72, Y vertical 5,49118 y Z 10125,44. Usar sus 12 valores de matriz, incluido el pivote, sin recentrar. El eje X local gira 9,67° hacia Z y la fachada mira al azimut 170,33°. La reserva de 42 × 18 m incluye los remates y accesos.
4. El ID 19402512 y el índice de modelo 16929 son los asignados sobre bf7b112d. Si se fusionan varias altas, asignar un ID libre a cada una, resolver el índice por la ruta del modelo y recalcular la celda, la clase y el símbolo con el conjunto real. No copiar los índices ni las banderas del recorte de ensayo a un mundo distinto. Las parcelas B01, U01 y U02 siguen a cargo de sus sesiones.
5. El traslado de `registro.json` conserva el haya 17055689 para despejar la vista del reloj. Comprobar la ruta, el ID y la matriz de origen antes de mover el ejemplar y su símbolo. Si está en destino, conservarlo. Si la rama receptora ya ha cambiado su posición o la cota, resolver el apoyo respecto al suelo local antes de integrar. Conservar un solo ejemplar.

En ambas situaciones mantener libres las puertas locales oeste (−18,50 y +4,80) y sur (0 y −6,50) y el paso hacia la rampa existente a la derecha de los topes al salir hacia las vías. Consultar el itinerario en `paso.json`. La navegación de IA se regenerará una sola vez cuando se cierre el mundo conjunto.

## Material editable

El nivel más cercano suma 21.364 triángulos y 32.730 vértices en el ODOL. Antes de añadir detalle, simplificar otras piezas para mantener el margen sobre el presupuesto de 32.768 vértices. Los cuatro niveles restantes reducen la geometría hasta 558 triángulos. Las mediciones de la taquilla, las lámparas y el reloj sobre el modelo compilado están en `control/interior.json`. El control del espesor de los dinteles en las once ventanas públicas y los dos pasos rectos se recoge en `control/dinteles.json`.

`Moskovski.blend` incluye la colección **Estación M01** en metros. **Estudio** contiene las cámaras y luces de presentación y un suelo auxiliar. Para ver los interiores, abrir la cámara **sala** o **plazadentro**. Para inspeccionar los detalles usar **boleto**, **maleta**, **archivo**, **boveda** y **dintel**. El set de luz es de Blender. Las capturas del cliente se muestran aparte.

El P3D de autor se encuentra en `mlod` con sus cinco niveles visuales y capas técnicas. La escena de Blender y el P3D nacen de la misma geometría paramétrica. Editar el Blender por sí solo no actualiza la colisión del P3D. La conversión a DayZ cambia de X derecha, Y fondo y Z arriba a X, Y arriba y Z fondo.

Las imágenes del modelo están en `texturas`. Para el juego se emplean CO, NOHQ, SMDI, el vidrio y la reja CA. Los mapas n y r son de presentación. El texto de los nueve RVMAT está en `rvmat`. Los conceptos de Gemini se conservaron como referencias. El modelado, la rotulación y las texturas se construyeron por separado.

## Edición acumulada

`Baltic-Edicion.zip` incluye el historial sobre bf7b112d, los modelos en `mlod` y `odol`, los materiales en `material` y el texto fuente en `material/fuentes`. La información de esta estación está en `moskovski`. Los recortes de obra y testigo corresponden a la colocación original. El manifiesto de obra se generó antes de abrir el cliente. El acta válida de esta entrega es el manifiesto externo que acompaña al mapa.

El taller necesita las fuentes y referencias locales de Baltic, DayZ Tools 1.30, Python 3.12 y los datos de trabajo del proyecto. El catálogo DZ queda fuera del paquete. El ZIP de juego está listo para usarse con sus tres PBO y sin los complementos temporales de diagnóstico.
