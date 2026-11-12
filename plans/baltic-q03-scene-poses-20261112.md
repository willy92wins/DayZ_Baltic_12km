# Q03: poses completas del WRP compilado guardado

Consumidor: composición y consultas espaciales Q03, después huellas/accesosQ05.
Conservar los datos nuevos de94geometrías de687a8c11. No cambiar mapa ni modelos.

## Anclas y alcance [EXACT]

WRP compilado223102089B SHA0da63d3f258923e784a62bcb59bb1d7f2ab99866816f530bfe73cd4211b23254.
Es el archivo kit7 del26-10, no el laboratorio0/3. Tabla guardada porB2A:
[16829521,181846993),2578398registros,64bytes. Informe
collision-scene-b2a-r1-20261028/report.json SHAea708b068ee5053c215ed0d80225f3efccb5b3cf13e2c7efceac256cbe29be45.
Catálogo5509modelos y cuentas exactas en geometry-payload-discovery-resolved-20261028/all-models.json.

Original tools/terrain/package_visual_forest_ev112.py:48-51 define registros:
id:uint32@0,modelo:uint32@4,matriz12float32@8,shape:uint32@56,reserved:uint32@60.
Su localizador era heurístico. Esta unidad NO generaliza ese localizador ni
amplía límites del lector0/3: sólo exporta la región de ese WRP exacto, fijada
por el informe histórico. Decodificar el resto del WRP queda fuera del alcance.
tools/quality/collision_scene_b2a_ev112.py:387-394 cotejó catálogo/cuentas.

Referencia anterior de17818poses no vegetales:
deployed-surface-prototypes-20261028/instances.npz,229845B,
SHA6c0ae3b5b9dc9bbcbb9333bd8c6877ac0ed914a3508ea543d0af5f01829f6e37.
El informe histórico de geometría midió717matrices source/compiled distintas
por <=9.5367431640625e-7 en lechos. Usar poses compiladas, no intercambiar fuentes.
Las caras de201pilotos ya guardadas están transformadas a mundo: no aplicarles
otra vez la matriz. Esta unidad todavía no transforma ninguna geometría.

## Producto y VERDE [DESIGN]

Backup exclusivo del WRP, catálogo, informe y referencia; hashes antes/después.
Exportar NPY sin compresión ids/modelos/matrices/shape/reserved; sin filtros ni
reordenación, float32 exacto. Máximo256MiB del WRP y192MiB de arrays derivados.

Consumidor desde archivos: reconstrucción por struct.pack de cada registro y
SHA de la región original; ids positivos únicos, modelo en rango, todas las
5509cuentas exactamente iguales al catálogo, matriz finita y reserved=0.
Además, comparar las17818poses por ID con el referente guardado, byte a byte.
Esto prueba conservación de tabla y vínculo con el referente, no una segunda
prueba independiente de las convenciones del formato o del motor.

VERDE: PINNED_COMPILED_POSES_EXPORTED y ALL_POSES_ROUNDTRIP_VERIFIED con2578398
registros y17818referentes exactos. Negativos cerrados: fila perdida/duplicada,
ID/modelo/matriz/tail alterados, NaN, catálogo con cuenta/nombre/índice erróneo,
pin cambiado, referencia con pose movida. Fixtures literales de dos modelos.

Autoría y primera validación <=900s; procesos <=180s,1GiB RSS muestreada con
DEBUG_PROCESS ya revisado; sólo intérpretes propios y conhost observado.
Una adversarial Claude <=180s; integración <=300s sólo por repro material.
No volver a compilar, arrancar DayZ o repetir descubrimientos consumidos.
Salida nueva E:/DayZ-Baltic-Build/baltic-resume-20261111/scene-poses-20261112.

Límites: poses del artefacto compilado antiguo verificadas por bytes; geometría
vanilla actual es otra versión explícita. No precedencia nativa, pivotes de
otros modelos, exposición, alfa/viento ni aceptación de los nueve casos humanos.

## Resultado 12-11

ALL_POSES_ROUNDTRIP_VERIFIED,2578398registros/5509modelos/17818referentes exactos.
Cinco tests PASS; build105.938s y consumidor115.968s externos,rc0 y todas las
cadenas retiradas. Backup verificado; SHA fuente intacto. Claude40.532s SOUND,
sin hallazgos materiales ni nueva ronda. Evidencia en product/consumed-r0.json
bajo la salida anterior; detalle reviews/baltic-scene-poses-20261112/adjudication.md.
Descubrimiento adicional: nombres del catálogo coinciden literalmente una sola
vez en el WRP, offset15122159/231404bytes; productor y consumidor lo comprueban.
Siguiente: composición instanciada Q03, sin asumir marco nativo de otros modelos.
