# Baltic · Edición de los dieciséis entornos

El punto de partida es `fuente.json` dentro de `Baltic-Edicion.zip`. Las claves vigentes conducen a la capa `oficios16/`. Los directorios de las entregas previas son históricos. El mapa de juego se instala por separado desde `Baltic-Entornos.zip`.

## Modelos y ensamblaje

- En `mlod/` y `odol/` está cada modelo propio en formato editable y de juego. Los dieciséis nuevos están bajo `dayz_baltic_12km_dev/tb/narva_trial/hitos20/ent_*.p3d`. Van de E01 a E16 en el orden de `oficios16/sector/seleccion.json`. Cada grupo usa coordenadas locales de su oficio. La malla de colisión, los cuatro niveles visuales y la conexión peatonal de la parada se editan por separado.
- El WRP final está en `oficios16/mundo/baltic_trial.wrp`. Su registro complementario, `oficios16/registro_entornos.json`, contiene las nuevas matrices del mobiliario y la vegetación. Los registros de la plaza, Kingisepp y los cuatro hitos se vuelven a indexar por identificador después de ordenar las celdas. La cartelera de Begunitsy se localiza por el ID 19402925.
- El terreno usa las capas actuales de `suelo/`. El directorio `control/fec5cb9a/` conserva las piezas de suelo reemplazadas y el índice anterior. El relieve, la red de carreteras, la configuración y las texturas compartidas se han conservado. Las clases de los edificios de Sakhal siguen en estudio.
- La navegación de IA es anterior a estos cambios. Hay que generarla después del cierre de geometría, sin reutilizar las pruebas de navegación antiguas para certificar esta versión.

## Reproducción

Los scripts de esta capa usan los lectores y herramientas de las capas previas del repositorio. Requieren las herramientas de DayZ y el árbol de datos del juego instalado. No se incluyen los ficheros originales de Bohemia. Las rutas de trabajo de las fuentes son locales y deben adaptarse al equipo de edición.

1. Preparar el padre `fec5cb9a` con `inicio16.py` y leerlo con `terreno16.py`. Los datos necesarios del DEM y las ventanas de cada oficio están en `oficios16/datos/`.
2. Revisar la parametrización de los modelos en `taller16.py`, `andenes16.py`, `pasos16.py`, `litoral16.py`, `obradores16.py`, `bosque16.py` y `cantero16.py`. El acabado y la generación de los MLOD y ODOL se coordinan desde `roce16.py`. Los atlas del pavimento y la pátina proceden del propio mapa.
3. Los ejes de paso y el desgaste se editan en `trazas16.py` y `mezcla16.py`. Las masas de vegetación y las colocaciones se calculan con `brotes16.py` y `asentar16.py`. Si cambia un eje, volver a comprobar la distancia a las plantas y actualizar las huellas en el suelo.
4. Generar los dos pares nativos de `sector16.py` con radios 4 y 7. El control de costa comprueba que la variación de la celda 39207 sea idéntica en ambos pares y conserva la diferencia heredada. Interrumpir si las marcas se solapan. `fusion16.py` valida la lectura, el catálogo, las posiciones y la red viaria. No copiar una ventana parcial sobre el mundo completo.
5. Contrastar las rutas de `oficios16/accesos.json` con `pasaje16.py`. Las distancias son geométricas. No son resultados de una simulación de jugadores o infectados. El armado de los PBO y su relectura completa se hacen con `paquete16.py`.

Las catorce fuentes Blender externas se conservan una sola vez, en la carpeta de la entrega `fec5cb9a`. Los demás originales de los oficios se mantienen dentro del ZIP de edición. Consultar `sha256.json` para contrastar cada entrada del archivo.
