# Baltic · Once lugares

Nueve edificios, una báscula y un colmenar. La versión b0ae11b9 mantiene las 2.589.736 colocaciones de Localidades 4fed30f7 y suma los once modelos originales. Se despejó la vegetación rasante bajo los nueve interiores, en los accesos y en la senda entre las colmenas. Se conservan las alturas, las carreteras, el ferrocarril y el agua.

## Ver las imágenes

En el [atlas 3D](Baltic-Atlas.html) elige una posición en el mapa y gira el modelo. Puedes ver la planta, bajar la altura del corte o destacar el paso entre las dos entradas. El atlas muestra los triángulos del primer nivel de cada edificio o pieza sobre sus cotas de terreno, con colores de maqueta. Pulsa «En DayZ» para ver las fotos de la misma ubicación con materiales, vegetación y entorno. En «Cámaras» puedes ver desde dónde se hizo cada toma y hacia dónde miraba el jugador.

Abre [el álbum](Baltic-Album.html) en un navegador de escritorio o móvil. Funciona sin conexión. Puedes filtrar las 44 capturas de DayZ, los 45 renders de los modelos y las once láminas generadas antes del modelado. Selecciona una foto para ampliarla, compararla o guardar el original. En el mapa puedes saltar a un lugar. Cada ficha incluye un plano desplegable de la planta baja o del paso exterior.

El [comparador de acabados](Baltic-Cambios.html) permite repasar once detalles en los ocho modelos retocados entre las dos visitas. Arrastra la línea o pulsa «En paralelo». Se conserva la luz de cada visita.

En las vistas de estudio solo se exporta la pieza. El suelo, la luz, la vegetación y los silos de ambientación del estudio son auxiliares. Las fotos tomadas en el juego llevan la etiqueta «En DayZ».

## Inventario

| Código | Lugar | Obra | Color vanilla | Triángulos por nivel visual | Pasos A / B en m | DayZ |
|---|---|---|---:|---|---|---|
| TO01 | Tosno | Dispensario del ferrocarril | 94,3 % | 13160 / 6312 / 2292 | 2,10 / 1,80 | V01–V04 |
| KR01 | Kronstadt | Estación de salvamento marítimo | 96,0 % | 15732 / 11248 / 5442 / 4186 | 2,20 / 1,75 | V05–V08 |
| PE01 | Peterhof | Invernadero de los jardines | 96,1 % | 25932 / 19484 / 4540 | 2,40 / 2,30 | V09–V12 |
| SL01 | Slantsy | Baños y vestuario de la mina | 87,6 % | 15424 / 9524 / 4000 | 2,50 / 2,00 | V13–V16 |
| SI01 | Sillamäe | Café acristalado del paseo | 83,3 % | 17583 / 7861 / 2268 | 2,20 / 1,55 | V17–V20 |
| PU01 | Pushkin | Liceo de las afueras | 95,3 % | 16178 / 11358 / 3356 | 2,45 / 2,20 | V21–V24 |
| NI01 | Nikolskoye | Horno de ladrillo y nave de secado | 96,0 % | 15424 / 8744 / 6540 | 2,45 / 2,30 | V25–V28 |
| VO01 | Vólosovo | Cooperativa lechera | 93,8 % | 16182 / 13802 / 10670 / 1770 | 1,85 / 2,45 | V29–V32 |
| SO01 | Sosnovy Bor | Baña comunal del pinar | 99,2 % | 16319 / 10896 / 4860 | 1,90 / 1,50 | V33–V36 |
| GR01 | Cooperativa del este | Báscula de carros de grano | 65,1 % | 3248 / 2960 / 1444 / 1276 | 3,20 / 3,20 | V37–V40 |
| AL01 | Colmenar del sur | Colmenas con tejadillo | 100,0 % | 5328 / 2772 / 1920 | 1,30 / 1,30 | V41–V44 |

Los once autores Astra partieron de los solares y materiales de referencia de cada encargo. Los modelos utilizan 121 rutas únicas de recursos de DayZ instalados. Las piezas incorporan además materiales propios para carteles, pintura y otros acabados. Los ZIP de autor incluyen el archivo de Blender, la fuente MLOD, el PBO, las imágenes y una ficha.

El 93,6 % del área modelada de cerca usa color vanilla. Se han identificado 56 texturas de color de DayZ y 106 PAA nativos al contar también los mapas de los materiales. La medición incluye las caras interiores, ocultas y de doble cara. La iluminación y la distancia cambian lo que se ve en pantalla. El [desglose](superficies.json) recoge cada textura en cada nivel de detalle.

Las once piezas se reparten entre once lugares distintos. La suma de sus niveles de mayor detalle es de 160.510 triángulos. A la máxima distancia de modelado baja a 37.008, un 76,9 % menos. Estas cifras describen la geometría. La carga de una vista concreta depende de los objetos que entren en cámara.

## Edición en Blender

Para ver las imágenes basta con el álbum. Para modificar una pieza, conserva el ZIP de autor y prepara una copia con [preparar_modelo.py](preparar_modelo.py). Elige el código en la tabla. El programa comprueba el ZIP elegido y prepara una copia de ese modelo con sus texturas. Respeta los ZIP originales y se detiene si ya hay una copia en el destino.

En Windows, coloca el programa junto a Baltic-Modelos.zip o junto a las once carpetas individuales. Necesitas Python 3.10 o posterior, el catálogo local DZ y DayZ Tools. Desde esa carpeta, este ejemplo prepara el dispensario en E.

`python preparar_modelo.py TO01 --destino E:\Baltic-Editables`

El programa imprime la ruta del .blend. Si los materiales no están en `P:\dz`, añade `--dz "ruta de la carpeta dz"`. Si DayZ Tools está en otra biblioteca de Steam, añade `--tools "ruta de DayZ Tools"`. Con `--comprobar` solo se consultan los archivos necesarios. Para conservar una edición, mantén su carpeta completa. Guarda las vistas previas de las texturas de DayZ en tu equipo.

La copia de cada .blend conserva todos los bytes del original. Sus imágenes externas se resuelven desde el catálogo local y las ilustraciones propias. La chapa de la báscula usa el relieve del juego con los ejes adaptados a Blender.

Se reabrieron los once editables en perfiles aislados de Blender y se comprobó la carga de las imágenes de sus materiales. Para reconstruir el modelo completo, lee la Ficha.md incluida en cada ZIP de autor.

## Revisión visual

**Tosno** · La puerta del patio da a una explanada de tierra junto a la cerca de madera. En la sala de espera se ve el banco frente al mostrador y el parquet en espiga. En la consulta, las cuatro ruedas apoyan sobre las baldosas y ya no asoma la hierba bajo la camilla.

**Kronstadt** · La torre sobresale entre los árboles y vuelve a aparecer sobre la cubierta al rodear el taller. Por la puerta se ve el patio. Desde el banco se distinguen la mordaza, el salvavidas y los boyarines naranjas apoyados en la madera.

**Peterhof** · Al mover la cámara entre el avellano y la farola se ven las tres naves completas. Desde la entrada trasera, la sombra de las cerchas continúa sobre el camino. Dentro se ve el pasillo entre los cítricos y la luz que pasa por los huecos del acristalamiento. Sobre el banco hay macetas apiladas y otras con brotes.

**Slantsy** · La torre de ladrillo indica la esquina de los baños desde las dos calles. El paso central entre los bancos deja a la vista las duchas del fondo. Bajo la tubería se distinguen tres rejillas y las llaves rojas de las duchas.

**Sillamäe** · Al mover la vista a la derecha se distingue mejor la marquesina y se ve la barra a través de la entrada. El rótulo incompleto sigue oscuro contra los árboles. La franja verde de la fachada de servicio reaparece en los azulejos del salón. Se distinguen los dos grupos de la cafetera, el manómetro y las tazas junto a la caja.

**Pushkin** · Desde el patio se ve el pabellón completo. El sol entra por la fila de ventanas sobre los pupitres y los libros. En la escalera se distinguen los peldaños de piedra, la barandilla y el yeso bajo el tramo superior, sin la cuadrícula del acabado anterior.

**Nikolskoye** · Desde la calle se ven el horno doble y la chimenea sobre el secadero. Por el portón del lado de carga se ve el fondo de la nave. El carro de ladrillos ocupa un lateral del pasillo que queda entre el horno y los estantes.

**Vólosovo** · El acceso bajo el rótulo y el muelle con visera se reconocen desde el claro del bosque. En recepción ya no asoma la hierba por el zócalo de la garita. La sala de lavado conserva las tres lecheras sobre la tabla, con las asas a distintas alturas y la válvula junto a la ventana.

**Sosnovy Bor** · La leña está apilada al abrigo del porche junto a la entrada. Desde el vestuario se ve el claro entre los bancos y los paños colgados. En la sala de vapor se distinguen los dos niveles de bancos, las piedras y el frente de ladrillo de la estufa.

**Cooperativa del este** · El tablero ocupa el ancho del camino y las dos franjas pintadas delimitan la rodadura. Se ven las juntas transversales bajo la sombra de los árboles. El indicador está en el borde y la aguja permanece fija. Los cruces del coche se comprobaron aparte en servidor.

**Colmenar del sur** · Dos bancadas de madera dejan un paso de tierra entre las cinco colmenas. Desde el lado del cobertizo se distingue el grupo de dos del de tres. En el acercamiento se ven la piedra sobre la tapa, las piqueras y el desgaste de los cajones de distintos colores.

## Accesos y rodadura

Se midieron los 22 encuentros con el terreno en el mundo compilado. Se tomaron 65.758 muestras de altura en las franjas de paso. La mayor diferencia en el borde, medida 4 mm hacia el interior, fue de 0,430 mm. Los planos comprueban espacio de paso por el suelo y la colisión del modelo. Las fotos son observaciones en puntos concretos. Quedan fuera de esta prueba un recorrido jugado completo de cada edificio y el comportamiento de la IA.

- Oeste a este · Cruce y parada verificados · Velocidad mediana 16,1 km/h · 67 muestras · 0 pérdidas de contacto · 1,00° de inclinación máxima medida · 0,00 puntos de daño.
- Este a oeste · Cruce y parada verificados · Velocidad mediana 16,2 km/h · 67 muestras · 0 pérdidas de contacto · 0,88° de inclinación máxima medida · 0,00 puntos de daño.

El servidor devolvió cero en GetThrottle. Se conserva esa alerta del registro original. La lectura del pedal queda inconclusa. Para el cruce físico se cotejaron el avance con la velocidad integrada, las revoluciones, el contacto, el contador de órdenes y la parada en cada sentido. Ver [comprobación física](contraste.json).

El indicador de la báscula es estático. El ensayo usa un CivilianSedan en servidor y comprueba la respuesta física a baja velocidad. No mide la sensación en la cámara de un conductor. Los registros numéricos están en [rodadura.json](rodadura.json).

## Instalación y edición

Usa el paquete completo Baltic-Once.zip en un perfil de pruebas separado. Contiene los 38 PBO de la versión. No cargues además la entrega anterior o los paquetes de autor sueltos. Mantén las dependencias de Sakhal de Localidades. La malla de navegación sigue siendo la anterior hasta que se termine el mapa. Los solares de Gátchina, Luga y Nóvgorod continúan reservados. La capital y el metro se planificarán aparte.

Baltic-Edicion.zip reúne el proyecto de edición. Baltic-Modelos.zip agrupa los once ZIP de autor. Baltic-Fotos.zip conserva los originales y las hojas de contacto. Consulta [las huellas de los archivos](SHA256SUMS.txt).

Se cotejaron las caras de 79 niveles compilados con la fuente MLOD. Los once MLOD incluyen un volumen de sombra. Binarize no conservó un nivel 10000 separado en los ODOL de esta tanda. La visita permite observar las condiciones de luz fotografiadas.

La primera sesión aportó 41 fotos al álbum definitivo. Otra sesión con los mismos 38 PBO completó la fachada de Tosno y sustituyó los encuadres de Peterhof y Sillamäe. Se revisó cada vista y se contrastaron las 44 fotografías con los originales y las posiciones del atlas. El arranque del servidor no señaló errores de script. Los registros revisados incluyen avisos de texturas de sistema, animación y sonido que también aparecían en la visita anterior. No encontré errores de carga que identificaran los once modelos nuevos. En el atlas, las cámaras sitúan el punto de vista y el objetivo previstos. El trazado de paso es una comprobación geométrica.

Mapa b0ae11b927da60a5634f47f301d0b1eb6871c6f43e054169ac22dddc39037fd2  
Mundo 4418b3cac7c2c4b5d8c24742e6fd6fdd17a339968628ac8b0a2716a4775dfdcc  
Edición e58eb760baf147617db3be1a6bc565e7de18a5c575b9810503e8322c5c24886d
