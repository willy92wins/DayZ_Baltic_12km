# Q03/Q05: ligar ambas superficies de los estanques a su fuente

Codex ejecutor por petición viva. DayZ ocupado por el mismo run ajeno; no repetir
la cola ya agotada. Esta unidad avanza la composición de agua sin motor ni CUA.

Descubrimiento [EXACT]: `tools/water/pond_author_v31.py:1-7,46-69` escribe
Visual con `field` y Roadway plano en y local0; :83-121 agrupa por `plane` en
bandas de0.025m y coloca cada pieza en su nivel. `road_water_contacts_ev112.py`
del worktree original:86 interpola `field`, no `plane`, en el censo770.
El censo es un referente SOURCE visual nominal, no una aceptación física.
No cambiarlo ni reinterpretarlo como770puentes. El origen norte12282m y la
diagonal NW–SE son los de la autoría, todavía no una prueba del terreno nativo.

La escena12dc20c2 contiene5220modelos p31/10264instancias;710918caras Visual y
otras710918Roadway instanciadas. Son355459celdas ×2. Las10264matrices tienen
rotación identidad, por tanto row/column no son distinguibles aquí. Dos
familias de coordenadas fuente: vértices sin centro o con centro positivo.
No inferir una convención nativa a partir de un mejor ajuste.

Implementar un consumidor de alcance completo: comparar TODOS los triángulos
de ambas capas con la cuadrícula y los valores de footprint084171b0. Tolerancia
1mm, igual a la comprobación autoral, declarada antes de ejecutar. Cada mitad
de celda finita debe aparecer exactamente una vez por capa; nada fuera. Datos
de caras, orden de vértices, secciones y poses conservados por sus índices.
Guardar el enlace pose/cara/celda/esquina sólo si una familia fuente es única.
Una doble coincidencia o cualquier omisión/duplicado/desvío queda INCONCLUSO.

El consumidor posterior toma las claves guardadas y construye las coordenadas
esperadas desde la celda y sus esquinas, sin llamar al clasificador productor.
Contrasta además el multiconjunto completo de pares pose/cara con las fuentes,
para detectar sustitución de una instancia por otra. Revalida hashes y no usa
cuentas solas como prueba. No extraer ODOL de nuevo ni repetir builds o el censo.

Pruebas: dos mitades y orden permutado; fuera de rejilla; triángulo inválido;
cara/celda duplicada/omitida; sustitución de pose; center erróneo; intercambio
Visual/Roadway cuando `field != plane`; tolerancia y datos no finitos.
Backup verificado del footprint antes de derivar; escena/poses/geometría ya
congeladas se enlazan por hash, fuentes intactas. Salida nueva pond-surfaces-20261112.

Presupuesto antes de la primera corrida: autoría1800s; ejecución300s agregados,
180s por fase,1GiB RSS muestreada y salidas<=128MiB sin backup; máximo12entradas.
Una adversarialClaude180s, integración de hallazgos materiales180s agregados.
DEBUG_PROCESS y plazos por fase y total; no ampliar un intento consumido.

PASS `POND_SOURCE_SURFACES_BOUND`: cobertura10264/5220/710918porcapa y errores
<=1mm contra la fuente independiente, familia fuente identificada. No prueba
LOD nativo, altura física del agua, marea/ola,201pilotos de arroyos, exposición,
paso por accesos o reparación del mapa. Q03/Q05 y los nueve rechazos siguen abiertos.


## Agua p31 ligada a la fuente, 12-11-2026

POND_SOURCE_SURFACES_BOUND: 5.220 modelos, 10.264 instancias y 710.918 caras
por capa. Las 355.459 celdas tienen ambas mitades exactamente una vez en Visual
y Roadway; cero omisiones, duplicados o caras fuera. Familia fuente raw única;
rotaciones identidad, row/column equivalentes. Error máximo Visual 8,6613e-7 m
y Roadway 7,6741e-7 m frente al footprint autoral, tolerancia previa de 1 mm.
8 tests PASS; Claude SOUND en 56,265 s, sin cambios materiales. R0 falló en tests
antes de datos; product-r0 se produjo con source-r1. R0 + R1: 184,907/300 s,
fases bajo 180 s/1 GiB, procesos retirados. Backup SHA de footprint 171.799.571 B
y seis entradas intactas. Plan: plans/baltic-pond-source-binding-20261112.md.
Evidencia: E:/DayZ-Baltic-Build/baltic-resume-20261111/pond-surfaces-20261112.
No acepta agua física, marco nativo, exposición, 201 pilotos de arroyos, huellas
viales o accesos. La sonda de 28 puentes sigue pendiente por el mismo run ajeno.
El censo de 770 contactos es SOURCE Visual nominal, no 770 puentes. Mapa, nueve
rechazos humanos y C1 abiertos; cero CUA, sin procesos o lease propios.
