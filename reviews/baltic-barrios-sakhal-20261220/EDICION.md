# Baltic · Viviendas de Sakhal y Chernarus

El ZIP de edición contiene el estado acumulado de Baltic. La entrega jugable es `Baltic-Barrios.zip`, con huella `51735368d1836da049df35ecb8d136083540c4578bce8f83182a98154d8621c2`. El archivo de edición no se instala como mod.

## Estado que se debe abrir

`fuente.json` apunta al mundo completo de esta entrega, a la configuración, a las capas y a los registros. `sha256.json` recoge la huella de cada entrada. El WRP final tiene la huella `a624b17c54339834093aa1d59427f0b7f09af300e8de4cba0810077dc54f7180`. Los mundos pequeños de `barrios/controles/` sirven para comparar la compilación, nunca para jugar.

- `barrios/registro_barrios.json` identifica los 983 objetos de esta intervención por ID, clase o modelo, matriz y posición final en el WRP. Hay 114 viviendas nuevas y una sustitución en Kingisepp. Para evitar duplicados, el ID 19402561 de la casa tras el mercado sigue figurando también en el registro histórico actualizado de Kingisepp.
- `barrios/sector/registro.json` contiene las 436 altas. `barrios/sector/ajustes.json` recoge la sustitución y 546 trasplantes con su estado anterior. Los índices de todos los registros se refieren a esta versión y se recalculan si se reordena el mundo.
- `barrios/accesos.json` contiene un recorrido de planta baja por cada vivienda. Las posiciones de calle y de pies usan el orden X, altura, Z. Las polilíneas de aproximación en el registro usan X, Z. Los apoyos y las distancias se expresan en metros. Las estufas no cuentan como puertas de paso.
- `barrios/sector/capas.json` identifica 176 imágenes de terreno modificadas para los caminos de entrada y los patios. Las capas en uso siguen bajo `suelo/`. Las imágenes que sustituyen y el antiguo índice de edición se guardan bajo `control/00414c3c/`.
- Se mantienen los modelos propios, los materiales y las fases anteriores. Las catorce fuentes de Blender externas siguen en el depósito de cuatro hitos, con las huellas en el manifiesto de entrega. Las casas se referencian por ruta y clase oficiales. No se incluyen copias de los modelos de DayZ.

## Para retocar una parcela

Elegir su referencia en `barrios/fuentes/barrios_b.py` y la disposición de objetos en `patios_b.py`. Las curvas y los retranqueos se calculan sobre la vía real. El programa de fachadas está separado de los recorridos interiores de `patio_b.py`. Los pies de las viviendas se ajustan a los triángulos del terreno sin nivelar la calle.

En el entorno de trabajo de Baltic se parte de `00414c3c` y de los recursos instalados de DayZ. Se conservan las dependencias de las fases previas. En una carpeta de trabajo limpia se prepara la entrada con `partida_b.py` y `base_b.py`. Se miden los modelos y los solares con `medidas_b.py`, `solar_b.py` y `calle_b.py`. Se eligen solares y variantes mediante `seleccion_b.py` y `villas_b.py`. Después se aplican `jardines_b.py`, `verde_b.py`, `obra_b.py` y `tierra_b.py`. Para reproducir esta versión sin repetir la búsqueda se incluye el plan ya resuelto en `barrios/datos/obra.json`.

`sector_b.py` compila el testigo y la intervención con entornos de dos y cuatro teselas. `fusion_b.py` contrasta ambas parejas e incorpora los cambios al WRP completo. `paquete_b.py` compara los 27 PBO con el padre. `verificar_b.py` relee las matrices y comprueba los recorridos contra sólidos, mobiliario, puertas abiertas, vegetación y pavimentos. `vistas_b.py` propone los encuadres de pie. El cuaderno de fotos y el acta de la visita se entregan por separado.

## Recuperación y límites

Para volver al estado anterior se recuperan juntos el mapa y la edición de la entrega `00414c3c`. Nunca se mezclan registros ni capas de dos versiones. Esta fase conserva la red vial, las alturas y la malla de navegación anterior. La malla debe regenerarse sobre el WRP definitivo. San Petersburgo queda reservado para su diseño con el metro.
