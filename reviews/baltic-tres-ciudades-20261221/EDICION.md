# Baltic · Edición de Gátchina, Luga y Nóvgorod

La entrada general es `fuente.json` en la raíz del ZIP. Comprobar cada miembro contra `sha256.json` antes de editar. El objeto `entrega` identifica el ZIP jugable y `terreno_final` identifica el WRP que contiene. La base anterior es Barrios 51735368. El archivo de edición es acumulativo.

## Continuar el trabajo

1. Abrir la ruta indicada por `wrp_actual`. El origen es el vértice suroeste de la cuadrícula del juego. En planta se usan X y Z en metros. Y es la cota. Las posiciones de modelo incorporan el centro del P3D y pueden diferir de la raíz o del punto de apoyo. Para ver lo que existe utilizar el ID, la matriz y la ruta del modelo de los registros.
2. Seguir `registro_actual`, `config_actual`, `config_bin_actual` y `suelo_actual`. La revisión añade `ciudades/registro_ciudades.json`. Están también los índices históricos con las posiciones en la ordenación actual del mundo. En `ciudades/sector/` se separan las altas, los trasplantes y el informe de compilación. Se conserva cada planta trasladada con su misma especie, escala y giro.
3. En `ciudades/solares.json` figuran GA01, LU01 y NO01. Cruzar cada uno con sus dos entradas en `ciudades/urbanizacion.json`. Mantener libres las franjas de llegada y la envolvente de reserva hasta tener los tres modelos. Las cotas son para el suelo terminado. Adaptar el zócalo al relieve. El paquete independiente Encargos-Baltic.zip contiene una guía de terreno en OBJ por solar y la convención local de ejes.
4. Consultar `ciudades/accesos.json` para puertas, pasos, calles y reservas. `ciudades/continuidad.json` compara recorridos heredados con lo cambiado. Son medidas geométricas. No equivalen a haber cruzado todas las puertas en el cliente. Los itinerarios vecinales son superficies pintadas y sendas sobre el relieve. La red de carreteras y el ferrocarril permanecen en su sitio.
5. Conservar San Petersburgo para el proyecto conjunto de ciudad y metro. La navegación de esta edición es la heredada. Regenerar la malla cuando se cierre el mapa. No tratar esta copia como una validación de IA.

## Procedencia y reconstrucción

El bloque `ciudades/fuentes/` contiene las herramientas de esta intervención. Se ejecutan desde la carpeta de la revisión del proyecto junto con los módulos comunes de las revisiones citadas en `base_z.py`. Las rutas de trabajo apuntan a la instalación local. Se necesitan el paquete padre, sus índices y el catálogo de la instalación de DayZ, DayZ Tools y Python con NumPy, SciPy, Pillow y Shapely. Los modelos oficiales se referencian por ruta. No se incluyen copias de sus P3D. El ZIP de edición conserva el mundo terminado incluso si no está disponible el entorno de compilación.

El orden de la primera compilación fue entrada, base, área, modelos y objetos. Después se aplicaron implantación, puertas, patios, parques, obra y pintura. Se binarizaron testigo e intervención con dos márgenes. La fusión solo incorpora el interior común de los sectores. Las rutas de procedencia, las selecciones y los resultados nativos se guardan en `ciudades/controles/` y `ciudades/sector/`. Repetir con identificadores de trabajo nuevos para evitar mezclar resultados. Antes de empacar, contrastar las matrices con el WRP final, las máscaras de terreno con sus solapes y los recursos de cada PBO con el padre. Releer ambos ZIP.

## Volver atrás

Conservar la revisión de Barrios y su manifiesto. Para deshacer esta fase completa usar juntos el WRP, la configuración, las capas y el paquete de aquella revisión. Las capas anteriores que cambian aquí se conservan también bajo `control/51735368/`, con el descriptor de esa entrega. No recombinar el índice de una versión con un WRP diferente.
