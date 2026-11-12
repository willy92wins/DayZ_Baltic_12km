# Q04/Q05: marco nativo de los 28 puentes

Petición viva: completar Baltic con backup, adversarial y sin CUA. Codex ejecutor.
Continúa el Roadnet consumido `0786810f`; no cambia geometría ni recompila WRP.

1. Preparar una misión aislada y copiar tres PBO ya existentes, con hashes antes
   y después. Conservar fuentes y snapshots; destinos nuevos, nunca sobrescribir.
   Mundo `BalticTrial`, WRP `0da63d3f`, paquete `10e09e3f`. Dependencias agua y
   stream `97edcafe`/`3d9550bf`. Verificar también puente MCP y payloads vanilla
   actuales en ambas instalaciones. Las 28 instancias proceden del censo completo.
2. Instrumento servidor: un único jugador propio, invulnerable sólo en esta
   misión, recorrido por los 28 orígenes y espera 5 s por instancia. Inventario
   radio 100 m, máximo 4096 objetos; identidad por forma y los 12 coeficientes,
   tolerancia rotación 1e-5 y traslación 0.03 m, exactamente un candidato.
   El ID nativo se registra, nunca se equipara al ID fuente.
3. Consultar el único LOD llamado `roadway`; todos los índices usados por sus
   caras, sin nearest ni reasignación. Guardar coordenadas locales, ModelToWorld,
   ObjectModelToWorld, pose, inventario, tiempos y posición del observador.
4. Consumidor: cobertura exacta 28 objetos/519 caras, índices únicos completos,
   dos APIs nativas concordantes a 0.03 m, comparar las cuatro hipótesis
   declaradas raw/center y row/column. PASS sólo con una hipótesis global única.
   Coincidencia ambigua, falta de LOD/instancia o diferencia de índices resulta
   INCONCLUSO, nunca una corrección de geometría ni aceptación física.
5. Tests positivos y mutantes de omisión, duplicación, pose, LOD, NaN, nonce,
   API discrepante y tolerancias. Linter Enforce debe procesar un archivo.
   Una revisión Claude autorizada; integrar hallazgos materiales antes del motor.
6. Preflight y FIFO DayZ MCP, sin takeover ni lease previo. Adoptar sólo run propio,
   heartbeat 10 s, captura por nonce, cierre ordenado, liberar y session_status.
   RPT de ambos roles debe probar mod exacto y ausencia de filePatching. Rehash.

Presupuesto previo: preparación/tests/linter 180 s agregados (90 s por fase,
RSS 1 GiB); adversarial 180 s; integración material 120 s agregados. Un intento
nativo, FIFO hasta 600 s, arranque hasta 240 s y captura hasta 240 s después del
arranque; misión 225 s desde inicializar. Cierre 90 s; total nativo máximo 1170 s.
No ampliar ni repetir una corrida consumida. Fallo guarda evidencia y siguiente
discriminador; no relanzar para ocultarlo. Procesos offline bajo DEBUG_PROCESS.

APIs [EXACT], leídas de scripts.pbo SHA09012cda: `Object.c:98/101/103`
GetLODS/GetLODName/GetBoundingCenter; `Object.c:287/294/503/873/1196`
GetPosition/SetPosition/GetShapeName/ModelToWorld/SetAllowDamage;
`enentity.c:288/518` GetTransform/GetID; `gameplay.c:210/218` NAME_ROADWAY y
GetVertexPosition; `global/game.c:718/930/934/945/1176/1535`
ObjectModelToWorld/GetObjectsAtPosition3D/GetWorldName/GetPlayers/SurfaceY/GetTime;
`missionserver.c:108/499` OnUpdate/CreateCharacter; `jsonfileloader.c:7/42`
LoadFile/SaveFile. Las consultas LOD ya enlazaron en otra misión de tres vías;
eso no acredita por sí mismo los puentes. [DESIGN] este recorrido secuencial.

Estado/JSON/LOD y teletransporte sólo servidor; cliente carga el mismo mod y
participa como observador para streaming, sin RPC nuevo ni UI. No cámara ni
input sintético. Una sesión ajena ocupa la caja al descubrir; se respeta FIFO.
La adquisición puede quedar pendiente sin bloquear el trabajo offline.

Enmienda previa al primer run, Claude SOUND-with-fixes: admitir para identificar
el objeto ambos órdenes de las nueve componentes de rotación, contando cada
objeto una sola vez. Registrar ambos órdenes compatibles; no usarlos para elegir
el marco de los vértices. El plazo del recorrido225s empieza al llegar el único
jugador; espera de jugador240s desde inicialización. Se mantienen los1170s del
presupuesto nativo total y todos los límites externos. Esto evita consumir el
recorrido durante el arranque. Test con pose transpuesta y conexión retrasada90s.
El JSON nativo previo emite16–17dígitos significativos, p.ej.309.203369140625;
no se encontró evidencia de la reducción hipotética a6dígitos. Mantener0.03m.
Los NPZ ya consumidos exigen relleno-1 y el modelo nativo previo usa dz/...p3d;
esas dos observaciones no justifican alterar los lectores o remapear índices.

Límites: prueba de coordenadas Roadway en estas poses y payloads, no LOD Visual,
huella completa de otras capas, exposición, tangentes de accesos, colisión,
conducción, agua, navegación, rendimiento o cierre de los nueve rechazos humanos.

Resultado12-11: preparación e integración completadas,9tests/linterPASS y
Claude integrado. Copias/backups/58ficheros MATCH. FIFO600.189s sin admisión,
active_run_exists por6672d217 ajeno; run_id propio null, solicitud retirada.
Nativo pendiente, sin captura ni aceptación de marco. Contrato preparado
86e3c88c; no repetir preparación, extracción o build. Reanudar la solicitud
cuando cambie la disponibilidad, manteniendo un único intento nativo.

## Caps completos y 28 puentes nativos, 12-11-2026

CAP_COVERAGE_REVIEW_INTEGRATED: consumidor274f6b1b/producto88ef1739 intacto.
49instancias, cuatro caps608caras,959partes B>H y92bordes por cap/marco.
Área libre en las cuatro hipótesis:16,891635/20,651609/19,365290/16,018783m².
28tests, Claude SOUND-with-fixes integrado;42backups ZIP verificados,
54procesos retirados. Inicial430,859/1800s; integración276,765/300s.
Censo sóloXZ sin techoY: mismas49instancias. Catorce diferencias de degeneración
float/exacta, todas de áreaXZexacta0; ningún contacto positivo omitido.
Medida vertical SOURCE: no visibilidad lateral, opacidad, render ni paso físico.

BRIDGE_ROADWAY_NATIVE_FRAME_VERIFIED: raw_row único,28instancias/519caras/
944vértices, error máximo0,000484710m; otras tres hipótesis descartadas.
Consumidor9f6e7bf7; run793e81c6 cerrado ordenadamente, lease liberado,
selfnone/ownernull/cola vacía. RPT prueban mods exactos y no_file_patching.
Cadencia heartbeat incumplida/lease expirada: readopción propia y cierre;
captura166,937s completa, sin relanzar. Sonda baseline conservada.

Siguiente plans/baltic-cap-lateral-witness-20261112.md:32segmentos fijos,
cuatro marcosVisual y ambas diagonales de terreno antes de otra corrección.
Q03/Q05/Q08/Q11 global, accesos, física y nueve rechazos/C1 abiertos.
CeroCUA/push, sin run/lease/cola propios. PBO candidato3fdd6297 sin desplegar.
