# Baltic · Edición de las localidades exteriores

El ZIP de edición conserva la base de Ciudades 8ff690ee y sus predecesoras. Abrir primero `fuente.json` y contrastar los miembros con `sha256.json`. El valor de `entrega` corresponde al ZIP de juego y `terreno_final` al WRP de ese paquete.

## Cómo continuar

1. Abrir `wrp_actual`, `config_actual`, `config_bin_actual` y `suelo_actual` del descriptor. El origen mundial es el vértice suroeste. El eje X va al este y Z al norte. Y es la cota, siempre en metros. Las posiciones de modelo incorporan el centro del P3D. Cruzar cada ID con su matriz y su ruta en el registro correspondiente.
2. En `nucleos/` están el registro actual y los ocho conjuntos de referencias con los índices de esta versión del mundo. En el caso de objetos que caen exactamente entre dos teselas, manda la pertenencia física en el WRP compilado. La selección, los trasplantes, las altas y el contraste de la compilación están en `nucleos/sector/`. En `nucleos/controles/` hay dos radios y un testigo sin intervención por radio.
3. En `nucleos/solares.json` se conservan nueve solares y en `nucleos/equipos.json` los dos emplazamientos menores. En `ciudades/solares.json` siguen GA01, LU01 y NO01. Respetar los dos accesos, el espacio libre y la cota interior de cada encargo. Los aleros y las rampas deben quedar dentro de la planta útil. El juego incluye el entorno y la llegada al solar. Las piezas futuras están pendientes de modelado e integración.
4. Consultar `nucleos/urbanizacion.json` para ejes y plazas, `nucleos/accesos.json` para el despeje real y `nucleos/red-peatonal.json` para la continuidad con el solar ocupado. La llegada al islote P01 es en lancha. En P08 solo se interviene en la superficie. La báscula GR01 ocupa el desvío de P13. En P26 se preserva el paso en agua. Consultar `nucleos/pasos-exteriores.json` para la báscula y el circuito alrededor de las colmenas. Los 299 recorridos anteriores se contrastan en `nucleos/continuidad.json`. Las medidas de paso son geométricas. No implican conducción o cruce en el cliente de todas las puertas.
5. Conservar la malla heredada. La navegación final queda para después de los edificios, San Petersburgo y su metro. Comprobar el origen y los permisos de los recursos y usar las instalaciones locales para resolver las referencias de catálogo.
6. En Síverski, abrir `nucleos/sector/rio.json`, `placa.json` y `ORÉDEZH.md`. El plano de altura cambia en 93 vértices. Las tres piezas propias modificadas están en `mlod/` y `odol/`. El registro `placa.json` enlaza la del recodo, los apoyos de la grava bajo `huerta` y las curvas del sur y la transición de la huerta bajo `margen`. Los tres originales compilados se conservan en `control/8ff690ee/odol/`. Las fuentes anteriores de las dos últimas piezas están en `control/Riberas51-V/mlod/`. Para recuperar el estado anterior en el juego usar la revisión padre completa. Las caras de contacto y de vista se leen por separado.
7. La capa de suelo se reutiliza porque es idéntica en las 2.617 zonas pintadas. La relación entre los dos planes y las máscaras queda en `nucleos/sector/conservacion.json`. En la revisión del relieve se añadió vegetación en Narva e Ivangórod. El campo `lindero` de cada alta identifica el grupo. La línea de visión de las dos aduanas y sus accesos se mantiene despejada.

## Preparación de otra edición

El ZIP conserva los datos y la lógica de edición. Las herramientas de las fases anteriores, la fuente de Riberas51-V, los datos geográficos, la instalación de DayZ con sus herramientas y las rutas locales de archivo y trabajo se resuelven desde el árbol de desarrollo. Comprobar los identificadores de origen de `base_n.py` antes de usarlo con una revisión distinta. No se incluyen las bibliotecas de modelos del juego.

Las fases de esta revisión se ejecutan en el siguiente orden, con aserciones habilitadas y un directorio de trabajo nuevo. Los nombres entre ángulos representan las carpetas elegidas para la iteración. Conservar los dos radios y la relación entre el plan y el testigo.

```text
entrada_n.py
base_n.py
regional_n.py
puestos_n.py
area_n.py
parcelas_n.py cerrar <manzanas> TO MG LB NA IV NJ SI SL GD SO PE KR SE SH KI VS NI VO BV VY SV PL SK BA KS PU LY ST KP NZ MS LI RD SP GL YE ME LP LD DU P01 P02 P03 P04 P07 P08 P12 P13 P14 P15 P16 P18 P19 P20 P21 P22 P23 P24 P25 P26 P27
patios_n.py <manzanas> <patios>
apoyo_n.py <patios>
parques_n.py <patios> <verde>
obra_n.py <verde> plan01 zona01
sector_n.py zona01 plan01 ambos 2
sector_n.py zona02 plan01 ambos 4
fusion_n.py zona02 zona01
control_n.py zona02
vistas_n.py zona02
orillas_n.py zona02
placa_n.py placa07
lindes_n.py <verde> <verdeFinal> placa07
obra_n.py <verdeFinal> <plan> <zonaA>
control_n.py <plan>
red_n.py <plan>
sector_n.py <zonaA> <plan> ambos 2
sector_n.py <zonaB> <plan> ambos 4
fusion_n.py <zonaB> <zonaA>
tierra_n.py plan01 <suelo>
tierra_n.py mantener plan01 <plan> <suelo>
control_n.py <zonaB>
red_n.py <zonaB>
pasos_n.py <zonaB>
continuidad_n.py <zonaB>
vistas_n.py <zonaB>
orillas_n.py <zonaB>
laminas_n.py <zonaB>
curso_n.py <zonaB>
paquete_n.py <entrega> <zonaB> <suelo>
edicion_n.py <entrega> <zonaB>
```

En esta revisión se usaron manzanas04, patios04, verde03 y verde08. El primer mundo de referencia, zona02, es b7a5204e. El definitivo corresponde a plan06, zona11 y zona12. Se comprueba que las entradas, registros y resultados de referencia de zona07 y zona08 siguen siendo válidos para cada radio. En una caja nueva, si no existen ambos testigos se generan a partir de la referencia. Para reconstruir la primera referencia se puede recuperar el primer conjunto de planos de localidades del historial de desarrollo. Cuando se reproduzca el pintado desde cero, generar las capas con el plan inicial y comparar con el final mediante las zonas de tierra_n y la cota de exclusión antes de escribir el registro de conservación.

Para conservar el orden exacto del WRP ce5cc6bd tras recompilar las tres piezas, se usó la lista de identificadores por tesela de esa revisión. El archivo `nucleos/datos/orden-local.bin` se copia a `datos/orden-local.bin` de la caja antes de la fusión final. El registro `nucleos/sector/orden.json` compara la posición interna de las instancias. La permutación se aplica solo al conjunto idéntico de ID de cada tesela y se exige igualdad completa de bytes del mundo. En la tesela 46165 los símbolos del arroyo 16831567 y 16831566 salieron en orden opuesto en el radio mayor. Se comprobó su contenido completo y se recuperó la secuencia del padre, idéntica a la del radio menor. Las dos huellas de esta tesela están en `simbolos.orden_cauce` de `nucleos/sector/wrp.json`. El archivo `nucleos/sector/relectura.json` recoge la comprobación de los ocho controles de accesos y urbanización que se conservan tras confirmar la igualdad del WRP, de las colocaciones y de los registros. Las orillas se han comprobado de nuevo con las tres piezas terminadas. La comprobación de orden es específica de esta revisión. En una ampliación urbanística se debe actualizar la referencia a partir del mundo correspondiente.

Antes de empaquetar, contrastar las matrices con el WRP final, la huella de cada tramo de terreno y sus solapes, las reservas y el contenido de cada PBO con el padre. Releer ambos ZIP. El recorrido de cámara es un control visual independiente y requiere su propia sesión de prueba.

## Recuperar la fase anterior

Usar juntos el paquete de juego y el de edición de Ciudades 8ff690ee. Bajo `control/8ff690ee/` del ZIP actual están el descriptor del antecesor y las capas que sustituye esta fase. Mantener el WRP, las capas y los registros de la misma revisión. No sobreescribir el historial anterior.
