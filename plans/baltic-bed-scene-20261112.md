# Q03/Q11: escena SOURCE que consuma los ocho lechos corregidos

Continuación del plan global y del checkpoint cd497f33. Consumidor inmediato:
las consultas y posteriores intersecciones de caps/huellas necesitan geometría
candidata, porque el índice actual todavía apunta a los201pilotos históricos.

Anclas [EXACT], leídas antes de implementar:
- `tools/scene_composition/build.py:60–77`: escena5515modelos/2578398instancias,
  dos capas, bounds.npy y prototypes.npz; pilotos ya en mundo, sin otra matriz.
- `tools/scene_composition/sources.py:140–164`: grupos bed/water/unknown y
  road_bed/road_water/road_unknown, IDs de cara, secciones y metadata201pilotos.
- `tools/scene_composition/query.py:11–23`: consulta parametrizada por directorio,
  liga scene.json a produced.json y verifica bounds/IDs/modelos.
- Escena12dc20c2,consumidor308f8779; candidatoMLOD72b0e642/consumidora60e0e8c;
  compilado7c886970 y PBO3fdd6297/consumidorb335a2bc, ya consumidos. No rebuild.
- `tools/bed_correction/build.py:29–34`:26movimientos exactos,8modelos y origen.
  `tools/bed_correction/consume.py:62–88`: consumidor py3d frente a puntos fuente.
- NPZ contiene source_grid además de bed y road_bed: también debe actualizarse
  para no dejar un autor fuente obsoleto dentro del candidato.
- Metadata histórica indica exact_oriented_faces=false para bed/water. Mantener
  el orden histórico de caras; paridad geométrica no se presenta como winding nativo.

Trabajo [DESIGN]: crear producto aislado con backup real de escena, índices,
metadata201pilotos y ochoNPZ antes de escribir candidatos. Aplicar sólo los26
movimientos ya aprobados a bed,road_bed y source_grid. Conservar IDs/XZ/categorías,
agua,desconocidos,secciones y demás arrays. Clonar escena y actualizar nueve
inputs(8NPZ+metadata), las ocho épocas y referencia al delta; conservar poses,
todos los demás modelos/inputs y las hipótesis de marco. Recalcular únicamente
las ocho cajas de prototipo/instancia; comparar el complemento completo.

Consumidor independiente: leer directamente ochoMLOD candidatos con py3d,
comparar todas las caras Visual/Roadway por multiconjunto de coordenadas/material,
comprobar las cajas por mínimos/máximos escalares y la identidad de cada pose.
Verificar el source_grid contra los puntos que realmente usan sus triángulos.
Confirmar correspondencia con los ocho recibos compilados y payloads delPBO;
no ejecutar otra vez sus productores/consumidores. Consumir las tres consultas
públicas guardadas con el índice nuevo, con su código fijado; no cajas como huella.

VERDE: CORRECTED_SOURCE_SCENE_VERIFIED. Suite significativa, consumidor real,
backups y fuentes intactos, procesos retirados; una adversarialClaude e integrar
sus hallazgos materiales. Contrapruebas cerradas en test_scene.py: candidatoY
obsoleto, doble transformación, agua/XZ/categoría/ID alterados, source_grid obsoleto,
cara omitida/duplicada, metadata obsoleta, caja que no encierra, cambio de una fila
ajena, omisión de objetivo y alias de backup. Ninguna prueba llama al productor
para obtener el resultado esperado de las caras MLOD.

Presupuesto inicial300s agregado,120s por proceso,1GiBRSS,256MiB producto;
review180s e integración300s. Un producto; si hay salida consumible, conservarla
y corregir sólo lo que falle. No reabrir unidades agotadas ni ampliar presupuesto.

Descubrimiento vial: scene.json sólo contiene28puentes, no piezas de carretera.
`tools/terrain/build_surface_v30.py:99–107,194–198` pinta píxeles a<=3,5m de
muestras cada0,5m y admite exclusión por celdas rebajadas. Es mecanismo leído,
no identidad acreditada del autor de losPAA actuales; no basta para declarar
7m de pavimento efectivo. Tras esta integración: ligar esa huella de textura
y medir caps completos/ambos accesos, conservando el referente de agua.
Q03/Q05/Q08, sonda28puentes, física y nueve rechazos/C1 siguen abiertos.
CeroCUA, despliegue, WRP nuevo o gestión del run DayZ ajeno6672d217.

## Escena SOURCE candidata Q11 verificada, 12-11-2026

BED_SCENE_REVIEW_INTEGRATED: ocho modelos/26vértices incorporados al índice,
8688caras Visual y8688Roadway contrastadas directamente con MLOD candidatos.
Nueve inputs actualizados(8NPZ+metadata201pilotos), source_grid coherente;
poses,agua,categorías y complemento5515modelos/2578398instancias conservados.
Escena1ee8edbe/deltaaf874032; consumidor final13f9f664. Cajas sin cambio,
consultas49/71/76:710/63/1070candidatos; sólo acreditan índice, no geometría.
Geometría siguiente debe cargar scene.inputs[part.input].path; no Sources antiguo.
17tests/Claude SOUND-with-fixes integrado,18backups y17procesos retirados.
15,890/300s iniciales e integración11,656/300s; fuentes/producto intactos.
Plan plans/baltic-bed-scene-20261112.md; evidencia bed-scene-20261112.
Siguiente: ligar huella de pintura vial a texturas actuales y medir caps completos
y ambos accesos. Regla autoral leída<=3,5m de muestras0,5m, con exclusiones por
rebaje; no prueba aún7m de pavimento efectivo. Q03/Q05/Q08/motor y9humanos/C1
abiertos. Sin despliegue, WRP nuevo, CUA, run/lease/cola propios.
