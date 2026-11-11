# Baltic: nombre de mundo y observación de los conversores

Consumidor: nueva pareja nativa 0/3 del plan Baltic; no aceptación del mapa.
Continúa `baltic-preconverted-control-20261111.md`, cuyos dos bloqueos están
medidos en `preconverted-control/report.json` y `process-audit.json`.

## Alcance

1. Copias nuevas de las fuentes C1B, más los 2048 PAA ya consumidos. Único
   delta de configuración: `class baltic_trial: BalticRoadPivotLab {};` dentro
   de CfgWorlds. No renombrar la identidad del laboratorio ni tocar fuentes
   selladas, alturas, modelos, instalación, misión o despliegue.
2. Capturar CREATE/EXIT_PROCESS con DEBUG_PROCESS, desde el mismo hilo que
   inicia Binarize. Obtener imagen, hash del handle de imagen, argv y padre
   mientras el proceso está detenido por el evento. La observación anterior
   por muestreo no puede probar procesos efímeros. Mantener límites y rechazo
   de imágenes/argumentos ajenos. No afirmar aislamiento contra código hostil,
   cobertura de procesos que rompan la cadena de depuración, ni de todas DLL.
3. Cadena leída en BinMake/binMakeRules.txt: RVMAT -> BinMake ->
   CfgConvertFileChange -bin -dst destino origen. Fijar ejecutables y reglas;
   ligar cada origen/destino a los recursos de la copia. No permitir un hijo
   solamente por el nombre del exe. Contrastar primero una conversión real.

## API y referente

Definiciones Microsoft leídas el 11-nov: DEBUG_EVENT y CREATE_PROCESS_DEBUG_INFO
(minwinbase.h), WaitForDebugEvent y ContinueDebugEvent (debugapi.h),
DebugSetProcessKillOnExit (winbase.h), DEBUG_PROCESS=1 / CREATE_NO_WINDOW.
Los handles de proceso/hilo del evento los cierra Windows al continuar EXIT;
los handles de imagen/DLL los cierra el observador. No suprimir excepciones
de la aplicación: sólo el breakpoint inicial del cargador se consume.
https://learn.microsoft.com/en-us/windows/win32/debug/debugging-events
https://learn.microsoft.com/en-us/windows/win32/api/debugapi/nf-debugapi-waitfordebugevent
https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-debugsetprocesskillonexit

## Verde, negativos y presupuesto

- Suite con el Python GIS, árbol de esta rama: hijos efímeros y nietos con
  argv esperado, salida de todos; timeout y error de observación retiran hijos;
  código no cero conservado; hijo inesperado rechazado; rutas/argumentos de
  conversión desviados rechazados. Validación real BinMake con readback nativo.
- Backup SHA antes de cambios: `binding-debug-backup/manifest.json`.
  Congelar código revisado antes de ejecutar; consumidor compara fuentes y
  derivados con manifiestos completos, no sólo recuentos.
- Una adversarial Claude, máximo 300 s, sólo lectura. Integrar repros materiales
  y repetir exclusivamente comprobaciones afectadas. No bucle de informes.
- Una ejecución control (600 s nativo + 300 preparación + 300 comprobación).
  Candidato en copia propia, mismo presupuesto, sólo tras control con eventos
  completos y desaparición del diagnóstico CfgWorlds/baltic_trial.
  Fuera del presupuesto se conserva INCONCLUSO; no reintento del mismo root.
- PASS de esta unidad = nombre vinculado y cadena nativa observada, fuentes
  intactas, artefacto OPRW32. Mensajes DefaultWorld se preservan y se clasifican;
  no quedan aceptadas alturas/materiales/poses por magic o rc0. Ese consumidor
  independiente es la siguiente puerta del plan global.

No CUA, juego, PBO, instalación de dependencias ni publicación.

## Recuperación del transporte de revisión

El primer proceso Claude consumió300,047s sin emitir respuesta ni dictamen;
`reviews/baltic-world-binding-20261111/timeout.json`, partial.txt vacío. No hay
hallazgos ni una ronda implementador-revisor completada que repetir. Se conserva
la entrada por SHA en world-binding-execution/reviewed-r0. Antes de compilar,
una única recuperación de la misma revisión: Claude/Opus, esfuerzo medium,
180s, cuatro archivos de implementación y pruebas dirigidas. No ampliar ese
intento; si tampoco entrega, unidad sin aprobación adversarial. Esta recuperación
se declara separada del presupuesto original, no como éxito del proceso agotado.

## Resultado consumido

Recuperación Claude: SOUND-with-fixes149,157s; fixes integrados y fuente congelada.
Control227,937s totales;57,047s nativo,rc15 por rechazo RESOURCE_BINDING. La nueva
captura vio BinMake copiar core/default_co.paa, regla!Copy real omitida por el
contrato inicial.2CREATE/2EXIT; fuente6.893/copia8.941 MATCH, herramientas intactas.
No candidato, no OPRW aceptado. El alias fue reconocido pero CAWorld vacío dejó
propiedades sin heredar. Nueva unidad explícita en
[herencia y reglas](baltic-world-inheritance-20261111.md); este intento no se repite.
