# STAG → Baltic: transferencia precisa de alturas

Ruta verificada para STAG0.1.4: capturas nativas `1WZD` por MCP, delta float64 y aplicación sobre el ASC y WRP0WZD originales fijados por SHA. El ASC exportado por STAG a dos decimales queda fuera de esta ruta.

## Entradas y comandos

Requiere el Python GIS existente y el transporte del piloto en `E:\DayZ-Baltic-Build\stag-vision-pilot-20261105\tools\stag_mcp.py`. No usa el Python global. STAG debe estar observable en `127.0.0.1:8766/mcp`, con la copia del ASC fuente cargada y sin capas de objetos para este flujo. Mantener el editor estable durante la captura; el resumen antes/después no detecta toda edición concurrente submilimétrica.

```text
python -I export_precise_snapshot.py SOURCE_JSON ASC_CARGADO TEMPLATE_1WZD B.wrp --baseline
# Retocar en STAG por MCP. Conservar B limpia durante toda la misma generación.
python -I export_precise_snapshot.py SOURCE_JSON ASC_CARGADO TEMPLATE_1WZD C.wrp
python -I precise_bridge.py SOURCE_JSON B.wrp C.wrp CARPETA_NUEVA --roi X0 Y0 X1 Y1
```

`SOURCE_JSON` es el registro `stag-pilot-source-v1` de `prepare_pilot.py`, con los SHA del ASC y WRP originales. Para la generación kit7 verificada: `E:\DayZ-Baltic-Build\stag-precision-bridge-20261111\source-manifest.json`. Plantilla nativa genuina verificada: `baseline-native.wrp` de esa carpeta. El transporte y el puente se hashean en los recibos; la exportación se hace en staging propio y la publicación es exclusiva.

La salida contiene `delta.json`, `preview.asc` y `baltic_candidate.wrp`. Sólo se modifican los tokens/flotantes del delta autorizado; los demás bytes, cabecera, materiales, objetos y terminador del maestro permanecen intactos. La ROI está en metros locales, x hacia el este e y hacia el norte. Amplitud máxima de esta versión:1m. Sólo se acepta un `delta.json` completo con `completion=COMPLETE` y hashes coincidentes. Una interrupción puede dejar un directorio parcial que no se reutiliza.

## Regeneración y límites

Aplicar siempre sobre los originales de la generación, nunca sumando sobre el candidato anterior. Para una generación siguiente aceptada, regenerar el ASC y SOURCE desde su WRP con `prepare_pilot.py WRP_ACEPTADO CARPETA_NUEVA --name NOMBRE`, y obtener una B nativa nueva. No promocionar directamente el par preview/candidato como fuente sin regeneración.

El delta representa alturas **efectivas float32**, no el contenido pintado de `.korrektur` ni sus protecciones dinámicas. Los snapshots manuales no se autentican como salidas de STAG; la atribución del ensayo se apoya en registros y recibos MCP. Este flujo no recoloca las Y absolutas de los objetos ni aprueba agua, carreteras, navmesh o runtime. Las parcelas del ensayo son calibración, no geometría para desplegar.

## Evidencia del 11-11-2026

Tres ediciones reales: +0.1234m, −0.2345m y +0.0003m,27vértices. Los4.194.277restantes y sus bytes se conservan. Error absoluto completo WRP frente a STAG:0.00005340576171875m (0.053406mm), menor que1mm. Identidad sin delta: ASC y WRP originales exactos por SHA. Undo y export restaurado exactos.10tests y5negativosCLI, incluido0.3mm fuera deROI, más flujo B/C real de la CLI con plantilla nativa. Sin computer-use.

Adversarial independiente Claude Opus5.5: **SOUND** para transferencia de alturas<=1mm, sin bloqueantes pendientes. No aprobación de despliegue. Informe, backups, recibos y scripts ejecutados en `E:\DayZ-Baltic-Build\stag-precision-bridge-20261111`; el informe principal incluye comandos PowerShell completos y referencias a los oráculos independientes.
