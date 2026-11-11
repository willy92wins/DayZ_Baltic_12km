# Baltic Q04: poses y superficies del piloto en el motor

Continúa el plan global. Codex ejecutor/integrador por petición viva; backup,
Claude adversarial autorizado y sin computer-use salvo necesidad demostrada.
No se repara aún producción ni se selecciona un pivote por mejor ajuste.

## Estado y descubrimiento [EXACT]

659fc166: consumidor de los dos OPRW32 guardados,26tests y ejecución real PASS.
Alturas/materiales/poses fuente exactos. Tres modelos únicos, IDs19394564–566.
Y de matrices200; conexiones Roadnet alrededor de1–3m. Ambos dominios deben
medirse separadamente. Q04 alimenta Q03/Q05, después reparaciones y juego.

Scripts.pbo instalado en DayZ y DayZ Exp: SHA
09012cdae8c4ae2d478ca90f3e2e3f01e435f0f6945a63b7cae290e3ccdea28a.
Leídos directamente del PBO, no sólo del desempaquetado:
- 1_Core/proto/EnEntity.c:288 GetTransform;518 GetID (ID de entidad, no prueba
  de equivalencia con el ID WRP).
- 3_Game/Entities/Object.c:503 GetShapeName,873 ModelToWorld.
- 3_Game/Global/Game.c:718 ObjectModelToWorld,930 GetObjectsAtPosition3D;
  1169 GetSurface,1176 SurfaceY,1177/1178 SurfaceRoadY/SurfaceRoadY3D.
- 3_Game/SurfaceInfo.c:94–140 parámetros/resultados Roadway, incluyendo objeto
  impactado; RoadSurfaceDetection.UNDER/ABOVE en constants.c:40–49.
- 3_Game/Global/DayZPhysics.c:199/208 raycasts no exponen un selector Roadway.
  Por ello un impacto View/Geom no acredita la cara Roadway por sí solo.

GetShapeName documenta ruta/nombre; se verificará qué entrega realmente para
estos objetos estáticos. Un proto declarado puede no estar enlazado: el primer
run es también discriminador de esa capacidad, sin convertir excepción en PASS.
No hay macros condicionales alrededor de estas declaraciones.

Preflight de host: P: montado, P:/DZ presente, P:/Mods es junction a !Workshop;
FileBank/CfgConvert existen; ambos Diag1.30.164.289. El helper preflight.py falla
al parsear su literal Windows: se hicieron comprobaciones directas, sin editar
la skill ni deducir de ese error que el entorno esté roto.
A22:53UTC DayZ está ocupado por @DZS_STrack externo; no lease/mutación propia.

## Implementación y aceptación [DESIGN]

1. Empaquetar copias nuevas con FileBank:6824entradas nativas por brazo más
   alias.bin como config.bin, prefijo dayz_baltic_12km_dev/tb/narva_trial.
   Pines de materiales del informe nativo, PAA del manifiesto de entrada,
   WRP del consumidor y config del parse/readback guardado. Comparar todas las
   entradas del PBO resultante con los bytes fijados; sólo WRP difiere entre
   los dos paquetes. Sin Binarize, sin fuentes/recursos vanilla empaquetados.
2. Preparar misión nueva por brazo bajo el root aprobado, almacenamiento propio.
   main sin economía; CreateCharacter en banco con cota SurfaceY+0.2. Captura
   sólo servidor tras jugador cercano estable; nunca crear las carreteras por
   script ni moverlas. Leer el inventario completo del banco y guardar tipo,
   shape, ID nativo, pose y bases de cada objeto; cap explícito, sin truncamiento.
3. Entrada JSON con nonce,brazo,mundo, puntos locales y sondeos independientes
   de las cuatro huellas B2 guardadas. Registrar ModelToWorld y
   ObjectModelToWorld para origen,bases,sonda literal y todos los vértices.
   Para Roadway, GetSurface con agua excluida, UNDER desdeY250 y ABOVE desdeY199;
   conservar además ABOVE desdeY-10 como diagnóstico de contacto con suelo.
   guardar éxito, altura, objeto, normal, SurfaceY y SurfaceRoadY3D. Centroides
   de todas las caras y negativos exteriores; sin aceptar bbox como huella.
4. Consumidor externo: nonce/arm/mundo, evidencia de carga y PBO desplegado
   exactos, cobertura completa, fin del productor y valores finitos. Enlace
   por modelo único e identidad de objeto; no nearest. Si GetID no equivale
   al WRP, conservarlo como identidad de ejecución y exigir nombre único en
   el universo0/3 verificado, reportando esa limitación explícita.
   Una convención sólo puede aceptarse si TODAS las observaciones pertinentes
   caben en una hipótesis predefinida y las otras quedan descartadas por
   discriminadores; no elegir la menor distancia ni relajar0.03m tras observar.
   El control debe estar vacío y sin contactos con estos modelos. Si Roadnet
   proyecta/desforma la geometría fuera de las cuatro hipótesis: INCONCLUSIVE
   para la convención rígida, registrar mecanismo candidato y diseñar el
   siguiente discriminador. No forzar una de las cuatro respuestas.

Datos de la sonda: servidor produce geometría/poses; cliente sólo mantiene
streaming mediante jugador. No RPC nuevo, SyncVars ni interfaz. JSON va a
perfil aislado; el consumidor lee copias guardadas. No prueba representación
visual, conducción, IA o rendimiento. Q04 no se cierra por sólo arrancar.

Presupuesto antes de ronda1: autoría+suite1200s; revisión Claude180s; integración
de repros360s. Preparación/empaquetado180s por brazo, memoria2GiB; una ejecución
por destino. Runtime300s por brazo desde admisión, captura60s tras readiness.
Espera de caja sólo por FIFO público; no mata ni adopta sesión ajena. Ejecutar
dayz_test_run sin lease previo; luego adquirir/adoptar, heartbeat y retiro por
run_id al terminar. Si ocupada, avanzar tareas independientes del plan.
No repetir un intento consumido sin causa nueva observada y registrada.

Actualización de descubrimiento: launcher `server.py:6470` y contrato
`dayz_test_request.py:35,570` aceptan no_file_patching. Se exige true para
evitar la fuente existente P:/DayZ_Baltic_12km_dev sobreponiéndose al PBO.
GetSurface: vinculación por igualdad del handle contra los tres objetos de
shape único; GetID se conserva sin presuponer que sea único o igual al WRP.
128 coordenadas,384 consultas UNDER/ABOVE,20 caras Roadway en cada hipótesis;
4/4/18 vértices locales únicos cubren todas las caras Visual/Roadway.

Recuperación de review,23:19UTC: intento inicial180s agotado sin dictamen ni
salida parcial, preservado en reviews/baltic-road-pivot-20261112. No autoriza
empaquetado. Cambia el mecanismo: una recuperación180s con código autocontenido
en stdin y sin lecturas intermedias,effort low. Si tampoco entrega, conservar
el bloqueo de esta puerta y continuar tareas independientes; no tercer intento
automático ni aumento silencioso del tiempo. Linter:1archivo,0errores/avisos,
3056vanilla coinciden con scripts.pbo. Los10tests Python pasan.

Integración R1 completada: recuperación Claude55.453s, NEEDS-WORK; sin tercera
review. Se vincula init.c antes/después y PBO a packages/result.json; contactos
ajenos se registran, ABOVE199 separa el plano rígido del suelo, objetivos ausentes
dan INCONCLUSIVE y el radio queda explícito. Se exige normal compatible con plano.
14tests pasan desde execution-source; linter1archivo,0errores/avisos. Fuente R0 y
prepared originales preservados; prepared-r1 tiene nonces nuevos. El repro sobre
las huellas B2 contradice el supuesto de vecinos conectados: cero contactos con
otra instancia entre128sondas y cuatro hipótesis. Se conserva el chequeo general
de escena completa. Evidencia en runtime-pivot-20261112/integration-r1.
La ventana de integración360s quedó consumida durante cambios/validación; se
cierra la ronda aquí, sin otra búsqueda de hallazgos ni nueva review. Continúa
el lote de empaquetado ya presupuestado, sobre los bytes congelados y validados.

Empaquetado R0 consumido:181.422s,rc1 ARM_BUDGET antes de FileBank; procesos
retirados. Se conserva packages y pack-execution. Causa aislada:read_pin hace
read(cap+1); cap256MiB por cada material pequeño reservaba un búfer innecesario.
Experimento alternado12lecturas idénticas:0.640/0.812s con cap256MiB frente a
0.032/0.031s con cap1963bytes. Misma identidad/hash/ancestros/deadline.
R1 limita read al tamaño ya pinneado, con techo256MiB comprobado antes; no reduce
ningún check. Destino nuevo packages-r1, mismo presupuesto180s/brazo,360s/2GiB
externos. No Binarize ni cambios al productor/consumidor de observaciones.

Resultado: R1 completo124.406s externos,rc0,RSS180150272B,retirado. DosPBO
6825entradas cada uno,6824comunes exactas. Runtime0/3 ejecutado y cerrado
ordenadamente;384muestras por brazo. Consumidor formal inconcluso: mismas
superficies de terreno con/sin carreteras,delta0.0m,ningún handle objetivo,
mientras las tres poses estánY200. No atribuir causa a Roadnet aún.
Se preservó control al descubrir bool0/1 de JsonFileLoader; consumidor admite
exactamente bool o int0/1, rechaza float/string/otros enteros.15tests PASS.
No se repitieron capturas. El siguiente discriminador lee vértices nativos,
separando la convención de coordenadas de la respuesta de superficies.
