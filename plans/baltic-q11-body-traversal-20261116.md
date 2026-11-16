<!-- Q11-BODY-WALK-20261116-REJECTED -->
# Estado vigente del piloto, 16-nov

**REJECTED_CODE_BEFORE_NATIVE_CAPTURE.** Plan revisado y código rechazado; única corrección consumida, suite final14PASS/1FAIL y controlador ausente. Sin run ni recorridos nuevos. SourceR0/R1 conservados fuera de tools. Seguir [resultado](../reviews/baltic-q11-body-traversal-20261116/RESULT.md) y su next-step. Los presupuestos y comandos inferiores son historia consumida, no una autorización para relanzar.

## Propuesta inicial y adjudicación conservadas

# Q11 BODY: piloto físico dirigido por contactos

Estado: **BORRADOR_PARA_REVISION**, sin contrato/código/ejecución nuevos. Continúa P10/P11 y el siguiente paso Q11 de12-nov. No repetir la captura de contactos consumida ni bajar/suavizar caras por exposición. Codex integra el diseño; executor se asignará explícitamente al cerrar contrato y revisión.

## Hechos que cambian el piloto

[EXACT] Contactos consumidos3125df04, contrato8388c2fd:224caras/1568puntos/2pasadas, sin bandera de agua ni profundidad positiva.186caras mezclan contactos de objeto eID0,29todoobjeto,9todoID0. ContactosID0 coinciden numéricamente con terreno hasta0,257254mm, pero no dan identidad de objeto. Todas las piezas tienen caras mixtas. Los32recorridos antiguos no cubren este dominio.

[EXACT] Entre los siete puntos de cada cara, la pareja de mayor distanciaXZ mide0,749604..1,422472m. No son accesos completos ni una huella peatonal. El máximo muestreado bed-terreno290,572mm conserva abierto el máximo anterior342,483mm del dominio completo.

[EXACT] Tool viva `player_move`: walk/to,radio de llegada mínimo0,2m,hold<=30s y ventanasstart/release ticks/tiempos; `player_trace`:20..60Hz,<=8192filas, una muestra como máximo por frame. `player_teleport` no acredita asentamiento; y0 usaSurfaceY. `tools/q11_native_slopes/traversal.py:bind_routes/judge` es antecedente de ventanas/aceptación servidor; su CLI y censo32 están consumidos, no se relanzan ni se importan como runner.

## Piloto propuesto, con cobertura que no se exagera

[DESIGN] Primer lote:16caras/32recorridos, cuatro por pieza. Por pieza: tres caras mixtas con mayor máximo nativo bed-terreno entre los siete puntos (empates por ID/fila), más un control de contacto uniforme. Control: primera cara por fila con sieteID0; si no existe, cara de siete contactos de esa pieza con menor máximo absoluto bed-terreno (empatefila). No se alteran los cuatro controles humanos históricos.

Contrato antes del código: lista literal completa de16caras,32direcciones, pares de probes existentes, puntos, fuente/paquete/poses y criterios. Caminante separado reconstruye los selectores y puntos. La pareja interior de mayor separaciónXZ sirve de transecto en ambos sentidos, sin desplazar extremos por un fallo. Se publica relación íntegra con las224caras y pendientes: el piloto no cierra las208restantes ni demuestra cobertura continua de cada triángulo.

Nueva misión mínima para caminar enBalticTrial y desplegar los mismos tresPBO; no volver a medir1568probes ni reutilizar run retirado. Anclar fuentes de misión/creación de personaje antes de código. Colocación/identidad de cuatro piezas y scope exacto; sinCE/persistencia nueva. Incluir el marcador de storage del lanzador en la expectativa y backup de retirada, sin aceptar otros archivos por nombre.

Jugador único de prueba, walk, sin cámara/CUA. Teleport sólo para preparar un ensayo; luego asentamiento observado por trace antes del comando. No usar SetPosition como prueba física. Si no se obtiene inicio estable y dentro de la tolerancia de ruta ya revisada, INCONCLUSO, sin mover destino ni cambiar radio para pasar. El contrato debe cerrar la altura inicial y la guarda de asentamiento contra las APIs locales: esta propuesta no las certifica.

Conservar los criterios anteriores: servidor acepta move_id único, llegada real<=0,3m, radio0,2m, ventanas de trace dentro de ticks/tiempos del comando, extremos medidos, avance sin retroceso>1mm, muestras dentro del triángulo, commandmove/sinfalling y marcha real. Los32recorridos deben incluir ambas direcciones de cada cara. Capacidad/overflow/orden/procedencia íntegros; trace30Hz solicitado no promete30muestras/s reales. Godmode se declara y no prueba ausencia de daño. Floor/link/parent se preservan, sin equiparar netID a NativeID sin ancla.

Resultados: PASS_LOCAL sólo para cada recorrido con evidencia completa; FAIL observado de locomoción se conserva; falta de muestra/streaming/tiempo es INCONCLUSO, nunca PASS por llegada sola. Ningún resultado repara geometría ni acepta el mapa. Según los testigos se diseña después cobertura de las224caras y correcciones procedimentales justificadas, sin favorecer el piloto por sus resultados.

## Puertas y presupuesto propuestos

Revisar/cerrar este plan y la guarda de asentamiento antes de contrato/código. Una revisión180s; executor propuesto600s,code-review240s,suite120s. Oráculos literales previos: ruta/direcciones, errores de ventana, replay, trace sin muestra interior, teleport sin movimiento, servidorrechaza y captura parcial. Una corrección por repro cerrado240s; ausencia de dictamen no aprueba.

Sólo después de gates: un run propio1200s agregados con cliente, FIFO600s fuera; launch180s, preparación de cada recorrido<=20s,walk<=6s,cierre<=120s. Plazos no garantizan terminar32. Trace8bloques de4recorridos,30Hz/8192filas,<=16MiB por archivo; disco2GiB nuevos, respaldos por referencias selladas y temporales retirados al cierre. Si no cabe el siguiente recorrido íntegro y su cierre, se conserva prefijo y terminalINCONCLUSO, sin ampliar caps. Nada de este presupuesto autoriza relanzar el run de contactos consumido.

---
## Adenda vigente: diagnóstico, no aceptación
# Revisión de plan consumida y alcance reducido

Claude Opus5.5, firstParty, CLI2.1.322: 97,266s, SOUND-with-fixes / NO CONVERGE. Una entrega completa; no aprobación de ejecución. El primer envío fue bloqueado antes de ejecutar por incluir un resumen adicional de APIs; el único envío realizado contiene sólo el plan. No hubo herramientas/subagentes del revisor.

La ronda del plan se cierra aquí conforme a gates-ledger. El borrador se degrada a propuesta diagnóstica; se retira su PASS_LOCAL como aceptación de superficie. No se lanza la revisión delta sugerida. El siguiente consumidor será el programa concreto con contrato, positivos/negativos y revisión de código, no otra ronda documental.

- F1 confirmado: locomoción XZ no acredita apoyo sobre el bed. Se rechaza la solución propuesta de interpolar terreno con siete sondas y equiparar Y del actor a altura del apoyo: no hay ese referente certificado. Resultado máximo NATIVE_TRANSECT_OBSERVED, apoyo NOT_ESTABLISHED; no aceptación Q11 ni de las caras. Preparación desde máximo de alturas guardadas +0,5m, nunca y0; asentamiento es guarda observacional explícita, no certificado de soporte. La captura conserva Y, floor/link/parent para posterior discriminador.
- F2 confirmado como límite de selección, sin falsa atribución de peor caso. Se conserva pareja más larga, se guarda argmax y distancia al segmento; no se dice que cruce el peor punto ni la transición de contacto. Los contactos de los dos extremos quedan separados de la clasificación de la cara.
- F3 confirmado. Inicio <=0,01m (el criterio anterior real era0,01m, no0,25m), al menos3 muestras interiores; desplazamiento de endpoints medidos >=L-0,21m y extensión proyectada de trace >=L-0,31m, al menos2muestras con marcha. Estos márgenes son exactamente0,20+0,01 y0,30+0,01 de las puertas existentes, no calibrados mirando un run. Sin datos suficientes: INCONCLUSO. Radio0,2/llegada servidor0,3 y retroceso1mm intactos.
- F4 confirmado necesidad de identidad actual. Las piezas YA pertenecen al WRP: no se crean ni recolocan. Nuevo checkpoint sólo4poses contra contrato (rotación1e-5/posición1mm) y32extremosúnicos contra terreno/RoadY de contactos consumidos (1mm). No repetir1568sondas ni toda la geometría. Drift bloquea antes de caminar.
- F5: fallback requiere explícitamente siete contactos de la propia pieza. Se mantiene máximo CON SIGNO para seleccionar elevación; valor absoluto sólo para control como proponía el plan. Cambiar a absoluto cambiaría la hipótesis, no se adopta. No se alteran controles humanos.
- F6: desvío fuera del triángulo sin otro síntoma es INCONCLUSO, no fallo físico.
- F7: dos direcciones OBSERVED para completar cara diagnóstica; un fallo observado se conserva, resto INCONCLUSO. Nunca superficie aceptada.
- F8: controles de las4piezas primero (8recorridos), después ronda de una cara mixta por pieza, tres rondas, ambas direcciones consecutivas.

La petición viva asigna Codex executor/integrador y Claude reviewer del plan. Se conserva implementación local ya asignada en este chat. Autoría600s, revisión de código240s, suite120s, única corrección240s por repro; no run si no cierra. Piloto32recorridos con run1200s, cierre120s reservado, FIFO600s fuera; helpers600s agregados, disco2GiB. Los208restantes requieren el resultado del piloto y un contrato de cobertura con el mismo significado diagnóstico; no se marca224por extrapolación.

Antes del comando: trace30Hz, observar1s continuo con>=10muestras, gap<=0,2s, XZ<=0,01m del inicio, dispersiónY<=0,02m, velocidad<=0,02m/s, commandmove/falling0/movement0. Máximo20s desde teleport y sin desplazamiento preparatorio ni reintento. Sólo estabilidad observada, NO identidad del apoyo. La marcha usa press ttl6s y consulta release después de6,1s; not_held con último move_id correcto y arrived es final legítimo según MCPClientBridge.c:3544-3605. Heartbeat10s concurrente. No cambiar fuentes MCP ni P:.
