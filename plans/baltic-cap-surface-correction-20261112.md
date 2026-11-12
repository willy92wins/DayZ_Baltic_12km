# Q11: corrección de los cuatro remates completos

Petición viva 12-11: corregirlos y validarlos autónomamente, con backup y
adversarial Claude; Codex ejecutor. Sin Computer Use salvo necesidad demostrada.
Parte de la escena candidata 1ee8edbe y conserva la corrección previa de bordes.

Anclas [EXACT]: tools/bed_correction/patch.py:10 patch_model cambia sólo Y,
normales afectadas y Memory bbox; consume.py:93 verify_model usa py3d separado
y comprueba Visual/Roadway, prismas, volumen, masa y complemento binario.
tools/road_paint_footprint/geometry.py:18,30,35 define recorte y planos exactos.
tools/bed_compiled/consume.py:36 verifica caras compiladas orientadas, materiales,
selecciones, masa y posición derivada de origin+centro. No relanzar sus CLIs.
Margen de autor 3 cm y cuantización 1/512 m ya leídos en el plan de bordes.

Diseño [DESIGN], alcance cerrado antes de la corrida:

1. Leer los 35 modelos de las dos cadenas desde scene.inputs vigente, enlazados
   a los MLOD actuales (ocho del candidato anterior, resto original). Fijar SHA,
   guardar copias verificadas de todos los inputs antes de escribir modelos nuevos.
2. Dominio: 608 caras por cada uno de los cuatro caps 19394363/388/389/397.
   Intersectar cada cara con todas las celdas y ambas diagonales del terreno.
   Usar la envolvente inferior de ambas, también donde NW_SE se ha medido:
   así el ajuste no depende de trasladar las muestras finitas a toda una celda.
3. Para cada cara cuyo máximo continuo B-H sea positivo, bajar sus tres vértices
   ceil((máximo+0,03)*512)/512. En vértices compartidos usar la demanda máxima
   y aplicarla a todas sus apariciones de lecho en las 35 piezas. Sólo descenso;
   XZ, caras, agua, terreno, UV, materiales, masa y configuración protegidos.
4. Consumidor independiente: enumeración racional de vértices e intersecciones
   de aristas, sin usar el recortador del productor; cobertura exacta de área por
   cada diagonal. Todo cap B-H<=0 y cada cara objetivo <=-0,03. Validar MLOD con
   el lector previo independiente, continuidad de juntas/exteriores, cuerpos
   incidentes sólo descendidos, agua byteidéntica y prismas del mismo volumen.
5. Compilar los modelos cambiados en carpeta nueva usando la cadena nativa ya
   verificada; validar todas las caras/LOD, recursos y centro/pose. Si cambia el
   centro, no reutilizar automáticamente la pose WRP: resolver su delta explícito.
   Integrar NPZ/escena y paquete aislados con complemento protegido idéntico.
6. Una revisión adversarial Claude de plan/código/resultados y una integración
   de hallazgos materiales. Positivos y negativos: valle entre vértices, ambas
   diagonales, cara omitida, junta sin propagar, agua/atributos alterados, sólo
   Visual corregido, normal incorrecta y delta remoto. Informe antes/después.

PASS local exige los cuatro remates completos y validación del artefacto
compilado; no sustituye aceptación visual humana ni navegación global Q15.
Tras la paridad compilada, usar comprobación nativa sin UI si añade evidencia
necesaria de colocación; fijar su contrato antes del run y cerrar/liberar lease.

Presupuesto inicial: 1800 s agregados para tests, geometría, backup y consumidor,
600 s/fase, 2 GiB RSS, 2 GiB de producto y backup. Compilación y paquete: 1200 s
agregados, 60 s/modelo, 300 s/consumidor, 2 GiB RSS y 3 GiB de salidas. Claude
300 s una vez; integración 600 s. Cada intento conserva recibo; recuperación
sólo dentro del presupuesto. No repetir productores consumidos ni ampliar
silenciosamente umbrales. Fallo de datos/viabilidad => localizar causa y corregir
la implementación o informar el cambio material antes de otra receta.

Integración de pose medida (antes de escribir WRP): los cuatro ODOL conservan
exactamente sus caras usando origin+centro. Sólo kit118 cambia de centro:
19394363 requiere Y 7,396484375 -> 7,3837890625 y 19394388 requiere
1,673828125 -> 1,65625. XZ y rotación idénticos. Es compensación del centro
compilado, no otro descenso de la geometría mundial ni del agua.

[EXACT] tools/scene_poses/build.py:8,13,31 fija el WRP 0da63d3f, tabla de
2.578.398 registros en [16829521,181846993), stride64 y formato <II12fII.
El consumidor struct en consume.py:34-44 ya probó el roundtrip completo.
El PBO actual 10e09e3f contiene ese WRP sin compresión, offset392134,
223102089 bytes; 6827 entradas y pie SHA1 de21bytes.
[DESIGN] Copia respaldada: cambiar únicamente esos dos float32 Y en el WRP
y en poses/matrix.npy. Mantener el resto byteidéntico. En copia del PBO mundo,
aplicar los mismos ocho bytes dentro de su entrada WRP y recalcular sólo el
SHA1 del pie; verificar complemento completo y la entrada contra el WRP nuevo.
El paquete de modelos reemplaza cuatro entradas del candidato anterior,
conservando las otras198. No recompilar ni regenerar el terreno para dos poses.

Comprobación nativa adicional, contrato fijado antes del run: servidor sin
cliente, jugadores ni cámara; cuatro objetos WRP identificados por modelo y
pose única, todos sus vértices Roadway en dos pasadas separadas por cinco
segundos. GetTransform y dos APIs ModelToWorld frente al ODOL consumido.
Tolerancia 1 mm (menor que ambos deltas de pose); rotación 1e-5. Una posición
antigua, punto omitido, API discrepante, nonce viejo o captura incompleta falla.
APIs [EXACT] extraídas de scripts.pbo 09012cda: Object.c:98,101,503,873;
enentity.c:288,518; gameplay.c:210,218; global/game.c:718,930. Contrato,
misión, paquetes, alias P y logs fijados por hash; cierre y liberación explícitos.
Presupuesto nativo: 600 s de procesos/esperas de ejecución agregados, preparación
180 s, misión60s, lanzamiento180s, consumidor120s, 2 GiB de salidas y RSS de
helpers. El servidor se limita por lifecycle/tiempo y no por RSS de los helpers.
Esto comprueba colocación y carga; no render humano ni navegación.

## Q11: cuatro remates corregidos, 12-11-2026

PASS SOURCE y paquete: 4x608 caras bajo ambas diagonales del heights.npz
sellado;548 caras objetivo con margen>=30mm.490 vértices, descenso máximo
0,53125m. Agua/XZ/materiales/masa/topología y1.254juntas protegidos;
1.022bordes conservados.85backups iniciales verificados.

MLOD8ab556e8; paridad ODOL435981fa,48.004caras; paquete94b9a3ed con cuatro
entradas nuevas/198idénticas; mundo41ca2bf8 con sólo dos float32Y compensados
por cambio de centro. Escena vigente1e412cc8 en cap-surface-correction-20261112/
package/scene/scene.json.59tests PASS, Claude SOUND-with-fixes integrado.
Guardas de procedencia, T en ambos sentidos y queries consumidas.16caras de
kit118 inicio con cambio angular relevante:4,62717m² XZ, pendiente máxima
44,14679°; Q15 y aceptación humana siguen abiertos.

Pendiente único de esta unidad: ejecutar la misión nativa corregida. El primer
run se cerró tras error de compilación de la instrumentación; corregido con
llaves explícitas. La repetición quedó bloqueada por otra sesión protegida.
Despliegue temporal propio retirado con backup; ningún run/lease propio,
cero Computer Use. Contrato a41d6e61,2683índicesRoadway/2pasadas preparado.
No hay PASS nativo, render humano, navegación ni cierre global Q11/C1.

Informe: reviews/baltic-cap-surface-correction-20261112/INTEGRATION.md.
Siguiente: reponer el despliegue guardado sólo con caja libre, capturar/consumir
ese contrato, cerrar/liberar. No repetir geometría ni compilación.
