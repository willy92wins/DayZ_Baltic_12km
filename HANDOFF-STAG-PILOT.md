# STAG → Baltic: precisión resuelta, 11-11-2026

Puente de alturas verificado, adversarial final SOUND. Ruta: snapshotsWRP1WZD por MCP, deltafloat64 y aplicación al ASC/WRP0WZD originales por SHA. Error absoluto máximo en4.194.304vértices frente aSTAG:0.053406mm, por debajo de1mm.27vértices de calibración transferidos y4.194.277intactos; cabecera/materiales/objetos del maestro exactos. No se ha desplegado la calibración ni usado computer-use.

Guía del flujo: tools/stag_pilot/PRECISE-BRIDGE.md. Código: precise_bridge.py y export_precise_snapshot.py.10tests y5negativosCLI; B/C real, redo/undo completo y fuente siguiente regenerada offline. Fuente y mapa cargado conservan SHA; STAG vuelve aB limpia.

Informe/evidencia actual: E:/DayZ-Baltic-Build/stag-precision-bridge-20261111/README.md. Capturas, backups, oráculos y código final congelado allí. La precisión del puente está cerrada; quedan los gates de los retoques reales, contacto de objetos, agua/carreteras, navmesh, WRP desplegado y runtime. No usar el exportASC2dec como fuente. Original generation pinned; refrescar SOURCE y B al cambiar generación.

## Antecedente: piloto ASC anterior (histórico)

# Piloto STAG aislado

Petición viva: continuar autónomamente el retoque local.

Informe actual: E:\DayZ-Baltic-Build\stag-recovery-adversarial-20261110\README.md

11-11-2026: edición nativa real y undo verificados; persistencia del delta central y recuento de 9 celdas observada al reabrir. FAIL de precisión/preservación del ASC nativo: 3.435.740 vértices sin retoque redondeados, hasta 5 mm. La capa separada conserva los otros 4.194.295 vértices y sus bytes, pero su delta es centimétrico (error central 3,4 mm). AMARILLO, sin integración en Baltic.

Backup y originales verificados por hash; vista original restaurada. `live-proof-reviewed.json` contiene el oráculo Decimal y las9 comparaciones frente al eff publicado (diferencia máxima7mm frente al texto, no cota del valor interno). `verify-reopened-result.json` conserva el fallo real, no se ha sustituido por PASS.

Adversarial final Claude Opus5.5: SOUND como artefactos de revisión, sinP1/P2 abiertos. R0 y recepción en reviews/stag-20261111; final-review.md y final-receipt.json cierran la comprobación.10tests y2negativosCLI pasan. Candidato vigente: final-layer/, previewSHA aff157343a71988ac81622b21579cf90b35167deb3dd0324dcfe913896297557. El dominio nativo queda UNVERIFIED_FROM_ROUNDED_ASC; sólo se valida el delta exportado. Un resultado exige delta.json completo y hash del preview coincidente. La revisión no aprueba integrar alturas con1mm.

No repetir escrituras: native_trial.py es un experimento de rutas fijas con etapas exclusivas y registros ya existentes. La versión que ejecutó el ensayo está en backup/pre-review-fixes/native_trial.py; la actual incluye un guard más conservador, revisado sin repetir mutaciones. Código final congelado en source-reviewed/. El piloto anterior de stag-correction-autonomous-20261110 conserva evidencia sintética, distinta de esta edición real. Sesión de computer-use reiniciada/cerrada por petición del usuario.

Sin commit ni integración: candidato experimental, gate de precisión fallido. Siguiente unidad: verificar una salida de delta nativo suficientemente precisa antes de crear su consumidor; mantener agua, carreteras, navmesh y runtime como gates independientes.
