# Baltic · Reconstrucción de Meandros

14 de diciembre de 2026 · Banco local, sin cliente ni servidor

Los insumos son Baltic-Cruces (ZIP 0a609acd), su árbol de fuentes, el proyecto vial V y las revisiones de Pasos, Riberas y Paisaje de diciembre de 2026. El manifiesto de esta entrega registra la cadena de hashes. La compilación usa el ejecutable fijado en los insumos de V. Las herramientas de las versiones anteriores permanecen en sus carpetas originales. No sobrescribirlas.

## Reponer la entrega

1. Crear una carpeta de trabajo vacía en E con las carpetas A y P. Copiar fuentes a P. Leer local.cmd.txt, fijar T a esa carpeta, comprobar las rutas de los trabajos anteriores y guardar una copia como A/local.cmd. Usar ese entorno de Python para los pasos siguientes. PAS_DEST apunta al informe de Meandros y PREV_C a Cruces.
2. Ejecutar basezip.py y reponer.py. Se recuperan los 77 valores de altura sobre las cotas originales comprobadas, los modelos editables y compilados y las ocho series de triángulos. La altura final debe coincidir con el SHA del manifiesto. Para comprobar solo los artefactos descargados basta con contrastar sus hashes con el manifiesto.
3. Para reconstruir el mundo local, ejecutar mundo_cauces.py stage y después mundo_cauces.py build. Esto crea en P un árbol aislado con enlaces a los recursos inmutables de V. El compilador trabaja con los ocho modelos de cauces, el terreno y la red viaria de referencia. El lector conserva los identificadores y restablece las transformaciones del editor. No reutilizar un destino ya compilado.
4. control_cauces.py compara el mundo leído con el de partida. paquete_cauces.py empaqueta y relee las tres entradas del ZIP en obra03/previa. Contrastar el hash de las alturas, los datos de las vías y las clases, las poses, los recursos y la malla heredada. La fecha interna del ZIP puede cambiar entre ejecuciones.

## Geometría y diagnóstico visual

- geometria.py y casos.py extraen las escenas y el contorno inicial. extremos.py reconstruye los dos lados de los cortes de Suyda y Zhelcha anteriores a Cruces desde Baltic-Pasos. Para Lemovzha y Saba se conservan los contornos de origen en cauce-LE.json y cauce-SA.json. Comparar solo con la lámina ya unida habría dado un falso positivo.
- medidas.py cauces contrasta cada modelo compilado, sus caras anteriores, las superficies añadidas, las colisiones, los apoyos y las raíces. balance.py actualiza el solape contra los extremos originales. Los datos válidos de continuidad son uniones.json, solapes.json y el resumen posterior a balance.py. anterior.py aplica la medición de cuerdas de 6 m de la entrega anterior.
- Para reproducir las vistas ejecutar perfiles.py, vistas.py y después, con Node, comprobar.cjs, lamina.cjs y detalle.cjs. El visor usa la geometría leída y muestra el corte A–B del terreno y la grava. El agua de la sección es la de la vista. Los apoyos, el tablero y las rocas se representan aparte en la vista 3D del tren. La posición de la vegetación se comprueba por coordenadas.
- La autoría está en borde.py, fondos.py, agrupar.py y tallar.py. En otra carpeta de trabajo limpia, preparar la base y las escenas con basezip.py, geometria.py y casos.py. Copiar de evidencia los dos cauce-*.json. borde.py ajusta los nodos y prepara las bandas de orilla. El mismo programa incorpora los ocho fondos con fondos.finish antes de compilar las bandas mediante tallar.py cauces. Los P3D y las series .npy archivados son las fuentes exactas de reproducción. ultimo.py conserva el paso incremental que añadió los ocho fondos a las orillas ya compiladas en la carpeta temporal entrega. Se puede partir directamente del material de cauces para la relectura y la reconstrucción.

## Vuelta atrás

Se conserva intacto el paquete Baltic-Cruces. Para volver a esa geometría usar juntos los tres PBO de ese ZIP privado. No combinar una versión de las láminas con otra del mundo. La malla disponible pertenece al mundo 6843f5e2. Regenerar cuando se cierre el terreno, en el portátil, y avisar antes de abrir DayZ.
