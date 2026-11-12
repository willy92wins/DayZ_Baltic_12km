# Q11/Q18: paquete aislado de los ocho lechos corregidos

Continuación del plan global autorizado. Código647795a2/estado4ec725af;
paridad compilada y poses exactas en recibo7c886970. No repetir compilación.

Anclas [EXACT]:
- PBO de referencia `@BalticBridgeLod20261112/Addons/baltic_stream_pilot.pbo`:
  17677518B, SHA3d9550bfb3f27e3916b14579990c240c4aaf4d779e628658ec572cb2c806a2b6.
  202entradas=201modelos+config.bin; prefix=baltic_stream_pilot/product=dayz ugc.
  Los ocho controles son byteidénticos a sus entradas (baseline-binding4cdd9c27).
- Candidato `bed-compiled-20261112/run-r1/candidate/runtime-r3/consumed-r1.json`:
  7c886970d24b51346cd8e1152ca37eb701dbbd8c2e8699a7b65b09d2be8eee88.
  Ocho ODOL1659241B, ninguna pose cambiada, todas sus cadenas completas.
- Productor existente `tools/playtest/attach_navmesh.py:20–61` devuelve
  bytes,propiedades,entradas y rechaza rutas inseguras/compresión/duplicados;
  SHA717b81469e0a799690d1586cd7a4492f079c3b2db626eec7e2815cd15896e062.
  CLIFileBank en ese módulo:103–108, y package_stream_classes_v31.py:37–42:
  -property key=value, -dst carpeta_destino, carpeta_fuente.
- FileBank instalado SHA f89aaeb22421b9158fbbf173f75d52b6f3de69986cb462e58956c78da82c4caf.
  Referencia real: tabla de entradas sin compresión, pie21B = cero + SHA1
  de todos los bytes precedentes al pie; medido sobre el PBO fijado.

Trabajo [DESIGN]: backup verificado del PBO y ocho ODOL antes de preparar
un árbol nuevo. Conservar nombres/prefijo/config; sustituir sólo los ocho
payloads correspondientes. FileBank por proceso observado con imagen/argv/
cwd/padre fijados, sólo conhost si aparece. No AddonBuilder/Binarize.
Consumidor de tabla PBO independiente del lector usado al preparar: límites,
terminación, propiedades únicas, nombres seguros/únicos casefold, tamaños,
footer SHA1 y censo202. Comparar directamente el archivo resultante con el
PBO original y con los ocho ODOL consumidos:194entradas intactas,8deltasexactos,
ceroentradas extra/omitidas. Confirmar que cada entrada objetivo era exactamente
su control compilado y que config.bin/prefijo no varían.

Tests de consumidor: cambio fuera del conjunto, objetivo omitido, duplicado
con distinto case, ruta insegura, tamaño/truncamiento/pie incorrecto, propiedad
duplicada o prefijo diferente, sustitución por control y payload corrupto.
Una adversarial Claude; integrar hallazgos materiales, sin recompilar.

PASS local: CORRECTED_BED_PBO_VERIFIED con evidencia de lectura real y backup.
No despliegue, WRP, navmesh nuevo, física, render o aceptación de9rechazos/C1.
Q03/exposición,caps contra carretera,Q05/Q08 y motor siguen abiertos.

Presupuesto fijado:300s iniciales agregados,60s máximo FileBank,1GiBRSS,
256MiB producto;1review180s,integración180s. No reejecutar FileBank si hay
producto guardado consumible. Recibos parciales y fuentes intactas.
CeroCUA y no gestionar procesos DayZ ajenos.

## Paquete corregido Q11 verificado, 12-11-2026

CORRECTED_BED_PBO_VERIFIED: ocho entradas sustituidas y las otras194 idénticas,
202 entradas totales; config, prefix/product conservados. PBO17677596B,
SHA3fdd6297bd2da354d07ca088a6ffcaf9290490704f785329fd9a13a10311ab83.
Once backups verificados, lector independiente de tabla/payload/pie y dominio
exacto candidato/control.18tests y Claude SOUND-with-fixes integrado; recibo
consumed-r1 b335a2bc. R0 2,469/300s e integración0,719/180s;16procesos retirados.
No se repitió FileBank tras revisión. El observador liga comando/carpeta nueva,
no captura hash del artefacto al EXIT; contenido verificado independientemente.
Evidencia bed-package-20261112; plan plans/baltic-bed-package-20261112.md.
Siguiente: incorporar ocho piezas a la escena SOURCE y medir caps/huella vial
completa; Q03/Q05/Q08 y motor abiertos. Paquete aislado, sin despliegue ni WRP
nuevo; nueve rechazos humanos/C1 abiertos. CeroCUA/run/lease/cola propios.
