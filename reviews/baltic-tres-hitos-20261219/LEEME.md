# Baltic 12 km · Begunitsy y Ust-Luga

**Versión privada a24ca10d para DayZ, 19 de diciembre de 2026.** El mod completo incluye la estación de Moskovski y su plaza. El mundo es baltic_trial, con la misma identidad que la entrega b87d5a4f.

## Jugar con esta versión

`Baltic-Tres-Hitos.zip` contiene una sola carpeta `@BalticPondShore` con seis PBO en `Addons`. Extraer en una carpeta independiente y usar la misma versión en cliente y servidor. Sustituye la entrega anterior completa de Baltic. No mezclar juegos de PBO, ni cargar los prototipos de autor junto a esta integración. El paquete de pruebas no contiene firmas de servidor público.

Las dos piezas de Ust-Luga llegaron con el mismo identificador. Se conservan en dos espacios de nombres distintos. La configuración del mapa carga los tres edificios y no necesita los ZIP de los autores.

## Lugares

| Hito | Centro X, Z en metros | Por dónde llegar |
|---|---|---|
| B01 · Casa de la Cultura | 5722,1 · 8136,5 | Desde la parada a los peldaños o desde la bomba a la rampa. Otra puerta da al huerto. |
| U01 · Capitanía | 3030,7 · 8598,6 | Desde las casetas por el este hacia el golfo. Las puertas principales miran al agua. |
| U02 · Terminal maderera | 3142,8 · 8813,5 | Desde el cargadero por los dos extremos. La entrada trasera mira al pinar y la fachada principal está tapiada. |

Las coordenadas son orígenes de modelo. Para situarse en terreno transitable, usar los accesos de `Baltic-Hitos.json` o las posiciones de las cámaras en `Registro.json` dentro del álbum.

## Revisar o editar

- `Baltic-Fotos.zip` se extrae completo. Abrir `index.html` en el navegador. Hay 24 fotografías de esta versión, tres históricas y un plano interactivo de cada solar. El botón **Antes y ahora** compara el mismo lugar y objetivo. Los cambios de luz y vegetación pertenecen a cada sesión.
- `Baltic-Edicion.zip` reúne el mundo completo, los modelos de edición y de juego, materiales, configuración y los cambios de terreno. Ver `EDICION.md`. El registro vigente de la plaza de Moskovski es `hitos/registro_plaza.json`.
- Las seis escenas de Blender están separadas del mod. Las tres recibidas conservan el contenido y nombres internos de los autores. Identificarlas por B01, U01 y U02. Para integrar cambios usar las rutas y clases de la edición conjunta.
- `Baltic-Tres-Hitos.json` identifica la versión probada, la edición y la procedencia. `SHA256SUMS.txt` permite comprobar cada archivo de esta carpeta.

## Alcance comprobado

Se cargó la misma versión en servidor y cliente en dos visitas al portátil. Las fotos muestran las entradas y una selección de interiores. Las rutas peatonales y el giro de los camiones se midieron sobre el mundo y los modelos compilados. No se recorrió cada ruta, no se condujo en esta versión y no se midió el rendimiento. La malla de IA sigue siendo la anterior. Se regenerará cuando se cierre la geometría del conjunto.

Para volver atrás, usar íntegramente la entrega de Moskovski y plaza del 18 de diciembre, carpeta `b87d5a4f`. Se mantiene intacta.
