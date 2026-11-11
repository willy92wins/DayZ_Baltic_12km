# Baltic: herencia nativa y rutas reales de BinMake

Continúa la unidad de enlace/observación del11-11, que terminó INCONCLUSIVE:
RESOURCE_BINDING al primer BinMake(core/default_co.paa -> mismo destino relativo).
El proceso de57,047s retiró ambos procesos;6.893fuentes/8.941derivados MATCH.
No candidato. No se reutiliza ese root ni se cambia su contrato/resultado.

## Evidencia que cambia el siguiente intento

- BinMake/binMakeRules.txt instalado define `.paa.paa` y `.pac.pac` como
  `!Copy`, sin hijo CfgConvert. La regla anterior sólo cubría RVMAT.
- También están definidas conversiones TGA/PNG->PAA (ImageToPAA), CPP->BIN
  (CfgConvert) y P3D->P3D (Binarize -o). Sólo se admiten pares de rutas exactos
  del manifiesto nuevo, imagen/pines/argv y relación de padres de cada regla.
- El alias ya eliminó el error de clase inexistente, pero expuso propiedades
  ausentes bajo CfgWorlds/baltic_trial. config.cpp sólo declara `class CAWorld;`.
  El bin/config.cpp aislado define DefaultWorld:4736 y SoundMapValues:4778,
  pero no CAWorld. Referente local P:/dz/data/config.cpp:258 define
  `class CAWorld: DefaultWorld`; la copia mínima usará esa herencia sin copiar
  ajustes gráficos vanilla ni inventar valores.

## Delta y puerta

Nuevo root world-inheritance-control/candidate y nueva fuente congelada.
Mismo C1B y catálogo2048PAA; sólo config cambia: alias anterior más declarar
DefaultWorld y CAWorld:DefaultWorld. Fuente original inmutable; backup previo
verificado y copia íntegra del código anterior en world-binding-execution.
No instalaciones, CUA, juego, publicación, PBO ni geometría.

La cobertura externa debe seguir las reglas reales: una copia PAA no requiere
un CfgConvert, y no se presupone que cada material binarizado por Binarize
necesite un proceso externo. Cada BinMake observado se vincula a su regla y
a su hijo exacto si lo requiere; todos los CREATE tienen EXIT y rc0. Consumidor
separado exige que existan los4775materiales referidos por0WZD como raP y que
cada PAA copiado coincida con su fuente. No se acredita semántica del mapa.

Ausencia de clase y de propiedad son diagnósticos distintos. El negativo
`No entry 'bin\\config.bin/CfgWorlds.baltic_trial'` debe rechazarse; también
SoundMapValues/soundMapAttenCoef ausentes. Las propiedades gráficas globales
ya ausentes de DefaultWorld se conservan como diagnóstico, no como resueltas.
No se promociona el candidato por un informe provisional: exige postcheck y
recibo final de control vinculados por SHA.

Presupuesto previo: una adversarial de este delta, Claude medium180s, sin ronda
adicional; integrar repros materiales y tests dirigidos. Una corrida por brazo:
300s preparación +600s nativo +300s postcheck; supervisor1250s. Candidato sólo
tras control completo. Fuera de presupuesto/contrato: INCONCLUSO, sin repetir
el root ni ampliar su límite. No volver a revisar ni rehacer la precisiónSTAG.

## Recuperación de lectura, sin repetir el nativo

El control completó501,500s,rc0 y11.610CREATE/EXIT. Herencia/nombre comprobados;
4775materiales raP. Falló después el límite4MiB del lector de copias: cuatro
texturas vanilla tienen hasta5.592.620bytes, ya declarados en el manifiestoC1B.
Fuentes/copia y herramientas quedaron MATCH; supervisor retirado sin timeout.
El informe original permanece INCONCLUSIVE:Stop:FILE_CAP.

Corrección del punto PAA>4MiB ya señalado por la review: límite exacto por
entrada del manifiesto, con SHA de origen y destino; no un cap arbitrario mayor.
Una lectura recuperada, sin ejecutar herramientas nativas:180s internos/240s
externos,2GiB. Contrato con hashes de informe/recibo/entradas/fuente revisada.
Relee fuentes, derivados,4775materiales y2059copias, incluidos2048PAAprevios.
Salida exclusiva world-inheritance-control-consumed. La puerta candidata usa
este consumidor sellado y compara todas las entradas comunes exceptoWRP.
El artefacto anterior no se renombra ni recibe un PASS retroactivo.

La primera invocación del lector terminó antes de consumir datos: su contrato
omitía `path`, que `hashrow` no devuelve. Se conserva el fallo de 0,172 s en
world-inheritance-consumption. El contrato corregido, en una carpeta nueva,
terminó SAVED_CONTROL_OUTPUTS_VERIFIED en 62,578 s: 4.775 materiales y 2.059
copias comprobados, fuentes/copia MATCH, sin relanzar el nativo. Su resultado
SHA bdeef16cce9247800d7d7cd9e9bb5311454b8445b37fe33d1fbc1bc9a1950ca9
y el recibo final del supervisor habilitan el candidato. La fuente de éste
queda congelada en world-inheritance-candidate-execution/execution-source;
manifiesto SHA 5570027515eca359b9ca8349617bb7733155e3e451c6175b62f46ecd61b63661.

## Resultado final

Candidato WORLD_BINDING_AND_NATIVE_CHAIN_VERIFIED: rc0,591,500s nativos,
808,812s con supervisor;11.621 CREATE/EXIT, todos finalizados.4.775materiales
de terreno raP y2.066copias exactas. Original6893/copia8941 MATCH; herramientas
y logs vigilados intactos. Cero errores de nombre o SoundMap. OPRW32 de
15.388.296B, SHA de21209aba448728749f7a438c321cc71a8ec7d9000413715f182b303814c378.
El control guardado mide15.386.864B, SHA71c07ce5128170ceff5b330572cf98feca077a692b2d6f5697d64a2bd552b0b4.

Comparación independiente de manifiestos:8940entradas comunes exactas, sólo
WRP cambia. Recibo world-native-pair.json.18tests finales PASS con nativo ya
retirado; cinco rutas BinMake nativas y prueba de retiro por muerte del observador.
No se observó la ruta P3D -o en esta pareja: sigue sólo anclada a la regla leída.

La aceptación de esta unidad cubre enlace del mundo, cadena y salidas descritas.
No cubre alturas/materiales semánticos, poses/pivotes, Roadnet, colisión ni juego.
Avisos gráficos DefaultWorld, carreras de carga y Geometry de carreteras se
conservan. El siguiente consumidor usa archivos guardados, no otro build.
