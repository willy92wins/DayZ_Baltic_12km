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
