# Q05B: vincular los 13 tramos guardados a la red vial

Consumidor: la siguiente medición de huellas y de ambos accesos necesita el
índice exacto en `reference.npz/edges`, actualmente UNKNOWN en Q05A1. Unidad
de datos nueva; no relanza el censo Q05A agotado ni modifica terreno o carreteras.

[EXACT] `road_water_contacts_ev112.py:111–124` exige una arista única por par
no orientado de nodos y cobertura exacta por cadenas. Líneas184–198 leen `xy`,
`edges`, `chains` y recorren las cadenas en orden. Tolerancia original1e-9m.
Código SHA6853a78f, reference.npz SHA94ecbca6, cadenas SHAb31fb7d7; los13
selectores de Q05A1 SHA8d8c27af están fijados por su frozen-partial.json.

[DESIGN] Unión exacta por IDs, conservando dirección de la cadena y dirección
del registro global por separado. Publicar los13 índices, sus dos vecinos,
coordenadas XY, longitudes, estaciones y referencias históricas de objetos.
Consumidor independiente busca cada par directamente en el array nativo;
comprueba universo completo, unicidad, continuidad y metadatos preexistentes.
Sin nearest, sin anchura inventada ni inferencia de que los vecinos sean accesos.

Entradas sólo lectura, copia de respaldo verificada antes de producir. Archivo
NPZ 18.939.288B: nuevo límite explícito32MiB; abrir sólo xy.npy582.976B y
edges.npy875.336B tras inspeccionar miembros y hash. No descomprimir terreno.
Intérprete GIS de `Documents/Codex/2026-09-29/vamos/work/gis-env`.

VERDE: salida `EXACT_EDGE_BINDINGS_VERIFIED`,13tramos y26vecinos consumidos
contra las fuentes pinneadas; fuentes intactas. Q05 global sigue pendiente:
huellas, accesos físicos, agua/lecho y estado seco de chain49 no resueltos.
Contrapruebas cerradas en test_bindings.py: grafo duplicado/incompleto, nodo
inválido/NaN, longitud falsa, selector o vecino cambiado, índice equivocado,
fila omitida/extra/duplicada, metadatos y archivo/pin alterados.

Presupuesto desde00:34UTC: código+suite+datos900s, una adversarial Claude180s,
integración180s sólo por defecto reproducible. Sin ronda adicional para forma.
Evidencia nueva en E:/DayZ-Baltic-Build/baltic-resume-20261111/q05-edge-bindings-20261112.
La prueba Roadway pendiente conserva su presupuesto y prioridad si obtiene caja.


## Q05B completado, 12-11

EXACT_EDGE_BINDINGS_VERIFIED:13tramos y26vecinos unidos por IDs al grafo completo
36428nodos/36467aristas/124cadenas. Globales12365,19823-19828,20542-20547.
6tests PASS, Claude SOUND55.000s; productor0.563s/consumidor0.437s externos.
Backup y SHA antes/despues; sin cambiar geometria. Plan: plans/baltic-q05-edge-bindings-20261112.md.
Evidencia: E:/DayZ-Baltic-Build/baltic-resume-20261111/q05-edge-bindings-20261112.
Q05 sigue abierto para huellas, accesos fisicos y estado seco de49; el indice
Q03B6 identifica modelo3579 como cs_kit_118_0000, aun ALREADY_WORLD_UNCERTIFIED.
