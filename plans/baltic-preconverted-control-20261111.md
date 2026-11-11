# Baltic: discriminador de compilación con texturas ya convertidas

Consumidor: diagnóstico de la sonda0/3, no aceptación de terreno. Se ejecuta
sólo si texture-execution termina PRECONVERTED_INPUTS_STRUCTURALLY_VERIFIED.
Cambio único respecto al control directo anterior: PAA previos de las PNG
comunes en una copia nueva. Configuración/WRP/modelos permanecen byte a byte.
No sustituir DefaultWorld ni omitir sus mensajes: no se ha aislado su impacto.

Justificación: la corrida anterior se detuvo durante conversión a los100,172s.
Separar esa operación permite observar si Binarize alcanza la salida OPRW con
las mismas entradas restantes. Que existan errores de lectura de propiedades
no demuestra por sí solo que expliquen el timeout o impidan emitir el WRP.

Se reutiliza proc_run del helper ya revisado/congelado (sin relanzar su CLI).
Nuevo root `preconverted-control`, copia de los6893files de control sellado,
más el catálogo PAA verificado. Fuentes/derivado comprobados por SHA antes
y después. Bytes de cada PAA ligados a su PNG y consumidor de texture-inputs.
Backup: fuentes selladas intactas y copia nueva; ningún overwrite previo.

Una corrida: preparación300s, nativo600s (1proceso/2GiB), postcheck300s;
supervisor total1250s/2,5GiB y2GiBdisco. Misma invocación IL, fuentes0WZD,
cwd privado, perfiles/TEMP propios. Instalada Binarize d67c3246 pinneada;
preflight leído/verificado antes, sin juego/CUA/PBO/deploy.

Resultados posibles, no falsosPASS:
- OPRW32 no vacío, proceso rc0 y salidas sin error: compilación candidata a
  consumidor posterior, no semántica aceptada.
- OPRW con diagnóstico: `OPRW_OBSERVED_WITH_DIAGNOSTICS`, no listo ni aceptado;
  conservar logs y comprobar qué se puede consumir antes de siguiente brazo.
- SinOPRW/timeout/fuente alterada: INCONCLUSO con recibo. No retries.

No candidato lanzado por este discriminador. Si hay artefacto, se inspecciona
su estructura/poses con el consumidor histórico declarado heurístico; nunca
se usa magic+rc como prueba de alturas correctas. La unidad usa la revisión
del helper nativo y la quinta adversarial de texturas; el pequeño driver de
diagnóstico recibe autorrevisión de alcance, no otro gate global de informes.

## Resultado observado

rc0,321,922s nativos,468,938s total; OPRW32 de15.386.868bytes SHA6c8b76cb.
Fuentes6.893 y copia8.941 MATCH; logs de raíces monitorizadas sin cambios.
Aceptación sigue falsa. Candidato no lanzado. El rechazo concreto del gate
precede al análisis de logs: PROBE_INCONCLUSIVE_NOT_OBSERVED.

El contrato heredado sólo admitía Binarize/conhost: la corrida demuestra que
también lanza BinMake.exe y CfgConvertFileChange.exe para RVMAT.124identidades
rastreadas,25observadas con imagen/argv;99sin captura completa. El low-CPU no
era bloqueo: el número de salidas crecía mientras trabajaban los descendientes.
No se calificó como crash ni se interrumpió: terminó dentro de600s.

El log además pide CfgWorlds/baltic_trial, mientras config.cpp declara
BalticRoadPivotLab:CAWorld. Próxima corrección acotada [DESIGN]: hacer explícita
esa vinculación en un derivado, preservando la identidad original del laboratorio
(por ejemplo mediante alias sólo nativo), y probar la desaparición de esos
diagnósticos. No inventar los campos globales de DefaultWorld.

Antes de nueva ejecución: leer/pinnear BinMake y CfgConvertFileChange, cubrir
sus argumentos/outputs reales y resolver la observación de procesos breves.
No presentar este OPRW como decoder/terreno/materiales/poses verificados.
