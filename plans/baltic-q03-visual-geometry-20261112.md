# Q03: geometría instalada, versión 12-11

Consumidor: composición espacial Q03 y huellas/accesos Q05 del plan de producto
`quality-council-procedural-map-20261029.md:41-45` del worktree original.
Codex ejecutor/integrador por petición viva. No edición del mapa ni despliegue.

## Descubrimiento y decisión

El índice Q03B6 guarda superficies seleccionadas (Roadway/agua), no todas las
caras Visual. El catálogo fuente tiene 88 modelos vanilla: 72 vegetación,
11 lechos, 4 puentes y 1 presa, además de 201 pilotos y 5220 masas de agua propias.
Las cinco PBO instaladas ya no coinciden con octubre. Tampoco varios payloads,
incluidos puentes y lechos. Restar la cola de21bytes no reconcilia el hash.
No repinar los informes históricos ni afirmar equivalencia de geometría.

Nueva versión explícita: capturar los 88 modelos actuales y los 6 hijos proxy
de agua registrados. Fijar paquete, prefijo, entrada y payload actuales; conservar
hash anterior y diferencia. Las geometrías nuevas reemplazan sólo la futura
lectura vanilla de esta versión; ningún resultado histórico se hereda como PASS.
Si aparecen hijos adicionales, no declarar cierre: devolver lista faltante.

## Anclas [EXACT]

- Original `tools/quality/deployed_surface_inventory_ev112.py:51-80`: tabla PBO
  y lectura de payload no comprimido. `:115-138`: secciones y Visual mínimo.
  `:140-176`: filtro histórico Roadway/agua que explica lo omitido.
- `C:/temp/moto_lanes/review_g3/tools/odol_reader.py:188-243`: Polygon y Section;
  intervalos en unidades empaquetadas de8bytes por triángulo,10por quad para
  short_indices. `:622-690`: LOD y vertices/faces/sections/proxies.
  `:961`: ODOL.from_bytes(data,strict=True); `:1192`: cursor final exacto.
- Lector idéntico al utilizado en B2A según los10pins históricos. No modificarlo.
- `collision-scene-b2a-r1-20261028/models.json`: identidad de5509payloads anterior.
  `geometry-payload-discovery-resolved-20261028/payload-bindings.json`: hijos.

## Implementación [DESIGN]

1. Salida nueva exclusiva en E:/DayZ-Baltic-Build/baltic-resume-20261111/
   visual-geometry-20261112. Backup verificado de anclas, lector y payloads antes
   de derivar geometría. PBOs sólo lectura, hash completo antes/después.
2. Decodificar estrictamente. Conservar todos los vértices y caras del Visual
   principal, incluso materiales desconocidos/vacíos, y todos los LOD Roadway y
   Geometry presentes. No triangular ni filtrar caras. Conservar índices,
   secciones/material/texture, bounding_center y transformaciones proxy literales.
3. Consumir los archivos desde disco: cotejar todos sus arrays y metadatos con
   los payloads congelados. La partición de secciones del consumidor usa offsets
   acumulados, independiente del helper de exportación. Comprobar cierre proxy.
   El decoder ODOL es una dependencia compartida: esto prueba exportación exacta
   respecto al decoder, NO una segunda validación del formato ni del motor.
4. Comparar también Roadway actual con el archivo seleccionado de octubre para
   medir si se puede reutilizar esa capa; si no, usar las caras actuales. No
   confundir igualdad geométrica con igualdad de payload, material o render.

## VERDE, negativos y presupuesto

VERDE:88raíces y cierre de sus proxies; cada cara/vértice/identidad/sección de
los LOD elegidos retenida, consumidor desde archivos, fuentes intactas y backup
verificado. Status STATIC_VISUAL_GEOMETRY_EXPORTED; Q03 global sigue abierto.

Lista cerrada de negativos: cara eliminada/reordenada, vértice cambiado, sección
vacía/desconocida omitida, quad con frontera incorrecta, índice fuera de rango,
NaN, resolución Visual ambigua, payload alterado, proxy ausente/cíclico y matriz
proxy alterada. Fixtures literales mixtas triángulo/quad, material desconocido.

Presupuesto del lote: autoría y validación inicial <=1200s; datos <=300s por
proceso y <=1GiB RSS, <=256modelos, <=64MiB/payload, <=128MiB/NPZ, <=512MiB total
derivado. Claude CLI autorizado, una adversarial <=180s, integración <=300s
con repetición sólo por defecto reproducible. No nuevas rondas de forma.
Si falla el lector instalado, registrar modelo y error; no parchearlo a ciegas.

Límites: malla estática en coordenadas locales RAW_UNCERTIFIED; alfa/materiales,
deformación por viento, LOD distante, precedencia de proveedor, poses mundiales,
oclusión, visibilidad y comportamiento físico no quedan aceptados por esta
extracción. La escena necesita todavía sus2.578.398poses y superficies propias.
No declarar defectos humanos reparados. Sin computer use, builds ni juego.

## Resultado 12-11

STATIC_VISUAL_GEOMETRY_EXPORTED / DECODER_RELATIVE_GEOMETRY_CONSUMED.
88raíces+6proxies,423181carasVisual/450402totales.57payloads de raíces distintos;
13Roadway equivalentes por polígonos orientados locales.12tests PASS. Claude
SOUND-with-fixes integrado; detalle en reviews/baltic-visual-geometry-20261112/adjudication.md.
Backup y datos en visual-geometry-20261112 bajo la raíz de continuación E:.
R0 no pruebaRSS; R1 rechazó un conhost propio; R2/R3 observan y retiran toda la
cadena. Resultado vigente product-r2/consumed-r3.json. No aceptación global.
