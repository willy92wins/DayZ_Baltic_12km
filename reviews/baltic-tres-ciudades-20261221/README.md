# Baltic · Tres ciudades a pie

21 de diciembre de 2026 · Gátchina, Luga y Nóvgorod

Esta capa prolonga los barrios mixtos del paquete 51735368. El trabajo se concentra en tres centros. San Petersburgo será la última ciudad y el diseño de su metro queda para una sesión conjunta.

## Recorrido

| Ciudad | Edificios nuevos | Casas anteriores | Salidas medidas | Detalles | Plantas reubicadas | Calles y sendas |
|---|---:|---:|---:|---:|---:|---:|
| Gátchina | 19 | 3 | 35 | 133 | 294 | 675,7 m |
| Luga | 20 | 4 | 39 | 139 | 423 | 695,8 m |
| Nóvgorod | 22 | 4 | 48 | 143 | 321 | 665,6 m |

**Gátchina.** Entrar por los juegos, pasar el carrusel y mirar hacia el norte entre las dos pistas. La galería futura rematará la alameda. Al sur, la calle del jardín enlaza las casas con el colmado y el patio de la taberna.

**Luga.** Llegar desde el río y caminar hacia los puestos. La plaza pública queda a un lado de la futura nave y el patio de carga al otro. La calle de reparto enlaza por el norte para evitar una incorporación donde la cubierta del puente pasa por encima del terreno.

**Nóvgorod.** Seguir la calle de los gremios, girar por el pozo y salir por los talleres. El quiebro de la plaza conserva un hueco para la futura lonja, con salida independiente hacia el trabajo de cantería.

Hay 20 casas, 19 bloques, 14 talleres o cocheras, 6 comercios y 2 edificios de servicio nuevos. Se han añadido 415 piezas de mobiliario, cerramiento y actividad, además de 47 ejemplares de vegetación. Se mantienen los identificadores, las especies y la escala de las 1.038 plantas recolocadas. Las calles vecinales son franjas de tierra y grava sobre la superficie, con rodadas y accesos. Se mantienen la red regional y los niveles anteriores.

## Acabado tras la visita

Las dos medianeras de Luga se veían desnudas desde la ribera y los talleres. El segundo pase añadió una leñera al costado del primer bloque y una entrega de palés y cajas frente al segundo. Se ha interrumpido la silueta de los hastiales con árboles de hoja caduca y matorral, sin tapar la vista hacia el mercado. Hay dos plantas más en la calle baja de Gátchina, cinco en Luga y cinco en la calle de los gremios y la plaza de Nóvgorod. Se retiraron tres luminarias de la propuesta inicial por duplicar el alumbrado de la misma esquina. Los 1.038 trasplantes conservan su ubicación del primer pase.

Para reconstruir el retoque desde las versiones de trabajo se parte de `parques01`, `patios01` y `pies05`. Se aplica `pulir_z.py` antes de `obra_z.py` y se vuelve a pintar con `tierra_z.py`. Para continuar desde la entrega se utilizan directamente el WRP y los registros finales de la edición acumulada. Los identificadores de la visita de prueba se sustituyen por los del registro definitivo.

## Edificios para modelar aparte

| Solar | Edificio | Planta máx. | Centro X / Z | Cota de piso | Giro |
|---|---|---|---|---|---|
| GA01 | Casa de servicios del parque | 18 × 11 m | 8125,5 / 8119 | 14,15 m | −7° |
| LU01 | Mercado cubierto de Luga | 24 × 14 m | 7201 / 3267 | 4,34 m | −11° |
| NO01 | Lonja de los canteros | 20 × 12 m | 11338 / 2091 | 1,84 m | −19° |

Los tres solares se entregan vacíos. Los seis centros de entrada del OBJ coinciden con las líneas de llegada. En GA01 hay que absorber 5,3 cm por delante y 17,9 cm por detrás. En LU01 corresponden 16,1 cm a la plaza y 8,6 cm al portón. En NO01 son 4 cm en ambos accesos. La transición de cada entrada forma parte del edificio. Cada ficha de Encargos-Baltic.zip incluye los dos accesos, el eje principal, las cotas del terreno y una guía de encaje OBJ con su MTL. El origen coincide con el centro del suelo terminado. La fachada mira al −Z local, la altura es Y y el giro corresponde al eje local +Z, horario desde el norte. Las guías evitan tener que mover las casas del barrio al recibir los edificios singulares. Evitar exportar los testigos de posición como parte del edificio.

## Alcance de las comprobaciones

El [plan](PLAN.md) recoge la consulta del Council y el replanteo local. La deliberación empleó tres casos genéricos sin planos de Baltic. La posición de cada calle, apoyo y reserva se resolvió sobre el mundo real del proyecto.

- El ZIP contiene 27 PBO. Se releyeron 20.535 recursos contra el padre. Cambian el WRP y 16 capas de cobertura o color. La configuración, el agua, los 2.792 registros de vía, las alturas y la navegación mantienen sus huellas. Se mantiene la dependencia previa de las estructuras de Sakhal.
- Los dos márgenes de binarización controlan la integración. Hay 2.587.460 instancias tras las 523 altas y se han contrastado los registros anteriores. El exterior de las teselas de intervención queda idéntico.
- Sin cruces entre los volúmenes examinados. El margen mínimo de los 122 ejes de salida frente a piezas sólidas ajenas a cada casa es de 0,81 m. El paso de 1,22 m conecta geométricamente con el viario incluso con las tres reservas ocupadas. Los controles negativos introducen un obstáculo y un camino aislado en memoria. Los otros 171 recorridos están a más de 2,12 m de lo añadido o recolocado.
- Los ejes de grava no convierten un sendero en una carretera de la red regional. La revisión de umbrales, apoyos y trayectos usa geometría del mundo y modelos. No certifica el estado de cada puerta en movimiento.

## Fotografías y comprobación en el juego

Abrir **Galeria.html** en la carpeta de la entrega. Cada plano sitúa los siete encuadres de su ciudad. El selector de versión conserva el ángulo de cámara y cambia la foto. Las flechas y el índice permiten cambiar de vista. Para compartir la visita sin instalar el juego, extraer el contenido completo de **Baltic-Fotos.zip**.

Se revisaron las 21 fotos iniciales de 5a1e8d12 y se volvieron a tomar 16 con el paquete 8ff690ee. Se repitió todo encuadre con una intervención a menos de 6 m o dentro de 56° a cada lado de la dirección de la mirada. Se conservan V01, V02, V06, V07 y V09 de la primera visita, identificadas en el visor. Se han mantenido los originales, con las diferencias de luz y de juego entre las dos visitas. El índice Fotografias.json recoge el paquete y la huella de cada toma. La orientación de la cámara sirve para seleccionar vistas. No supone una inspección de todas las fachadas.

Los modelos de serie avisaron de componentes de geometría en puertas dobles. En los cuatro ejemplares estudiados, la configuración usa DoorsTwin1 y la geometría consultada presenta las dos hojas por separado. El servidor de la segunda visita identificó G-E06, L-E01, L-E10 y N-E14, cerró la primera puerta de cada uno y comprobó la apertura completa de las cuatro. En el garaje L-E10, la configuración de serie busca doorsTwin1_action y el modelo ofrece twin1_action. El emisor de sonido devuelto por el motor coincide con el centro de la instancia, a 2,96 m del punto del modelo. Los otros tres emisores están a menos de 5 cm de sus referencias. El informe de la muestra conserva las mediciones. La comprobación de estado es distinta de accionar la hoja como jugador y caminar a través de ella. No se modificaron las clases de serie.

No hubo errores de compilación de scripts. En ambas visitas figuran los avisos de puertas y de carga del entorno de prueba, entre ellos los de esqueletos y el material del personaje de pruebas. Ningún acceso se ha dado por recorrido basándose en una captura.

La prueba del portátil se realizó en una misión temporal con el cliente y el servidor. No certifica navegación de IA, conducción, economía ni rendimiento con el servidor lleno. La malla de navegación se conserva intacta y deberá regenerarse al terminar la geometría.

## Identificación de la entrega

- El mapa 8ff690ee incluye los tres centros y se instala como una sola revisión de Baltic. Reemplaza la revisión 51735368. No cargar ambas revisiones juntas.
- La edición acumulada 0c721f7a conserva el WRP bc85f0f4 y 7.463 recursos indexados. Los modelos del juego se resuelven desde la instalación local.
- El fichero SHA256SUMS.txt de la entrega identifica los archivos. Conservar Baltic-Ciudades.json junto con Baltic-Edicion.zip para seguir el trabajo. Las referencias de los archivos fuente de Blender se mantienen en el manifiesto.
- Para trabajar por separado, abrir Encargo-GA01.zip, Encargo-LU01.zip o Encargo-NO01.zip desde la carpeta de la galería. Cada uno incluye la ficha y su guía de terreno.
