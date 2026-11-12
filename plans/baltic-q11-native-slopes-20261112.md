# Q11: colocación nativa y pendientes

Petición viva: ejecutar lo pendiente, validar las pendientes, con backup,
Claude adversarial y autonomía sin Computer Use. Base Git a2f7745a.

1. Reponer el despliegue sellado y respaldado a41d6e61, sólo en las carpetas
   propias ya retiradas. No cambiar PBO ni geometría. Esperar turno de DayZ;
   no adoptar/cerrar un run ajeno. Ejecutar el contrato de cuatro objetos y
   2.683 índices Roadway, dos pasadas, con tolerancia de 1 mm.
2. Consumir captura, poses, hashes desplegados, RPT/nonce/tiempos y retiro.
   Conservar cada intento y distinguir fallo de instrumentación del mapa.
3. Pendientes: medir todas las caras modificadas y su relación continua con
   heights.npz; ampliar el consumidor a las caras de cuerpo incidentes que no
   fueron parte del gate de los caps. Determinar si las caras inclinadas quedan
   enterradas o pueden formar la superficie de paso. No imponer un ángulo de
   aceptación arbitrario ni suavizar la malla antes de ese discriminador.
4. Tras leer las APIs reales, fijar un contrato nativo de colisión/terreno y,
   si las caras modificadas son alcanzables, de movimiento del personaje.
   Rayos o navmesh por sí solos no acreditan recorrido físico. Si están bajo
   terreno, probar esa separación y la superficie efectiva; no declarar
   navegación global Q15 ni aceptación visual humana.
5. Una adversarial Claude de código y evidencia; integrar hallazgos, retirar
   el despliegue temporal, cerrar/liberar y consolidar estado/commit local.

Presupuestos de esta continuación, fijados antes de ejecutar: helpers y
consumidores 600 s agregados, 180 s/fase, 2 GiB RSS y 2 GiB de salidas nuevas;
motor 1.200 s agregados, misión 120 s, lanzamiento 180 s, colas 600 s aparte.
Claude 300 s una revisión; integración de hallazgos 600 s. Sin repetir
productores geométricos/compilación consumidos ni relajar tolerancias tras datos.
PASS/FAIL/INCONCLUSO separados para colocación, pendientes, colisión y recorrido.
Un fallo por caja ajena no es evidencia del mapa.

Anclas [EXACT]: tools/cap_surface_correction/native.py:19 expected liga ODOL
y poses; :70 judge exige identidad/tiempo/censo y ambas APIs; contrato guardado
en E:/DayZ-Baltic-Build/baltic-resume-20261111/cap-surface-correction-20261112/
native/r1/contract.json. Reposición: reviews/baltic-cap-surface-correction-20261112/
redeploy_saved.py. El contrato de pendientes se añadirá tras descubrimiento.

## Q11 nativo y pendientes: 12-11-2026

Colocación nativa PASS: cuatro piezas,2.683 índicesRoadway,2pasadas/2APIs,
error0. Ciento doce puntos/2pasadas bajo terreno nativo, margen mínimo72,274mm;
16caras completas bajo las familias de terreno retenidas, margen45,4155mm.
32recorridos físicos sobre esas16caras,8.850muestras,servidor acepta todos;
llegada máxima82,367mm. Godmode activo: no acredita seguridad de daño.

Claude SOUND-with-fixes integrado,6tests/33mutaciones negativas PASS,backups
verificados. Run5d98f1fb cerrado cliente→servidor/logout terminado;lease liberado,
mod y3misiones retirados. Cero Computer Use;ninguna sesión ajena alterada.

Pendiente concreto:224caras BODY de las cuatro piezas siguen B>H bajo las
familias retenidas, máximo342,483mm y26,6622grados. No están cubiertas por los
32recorridos;no se declara reparado ni jugable ese cuerpo. Distribución54/58/56/56
para19394363/19394388/19394389/19394397. Preparar siguiente unidad nativa para
contacto/agua/recorrido de esas caras, con presupuesto propio antes de arrancar.
No bajar ni suavizar geometría sin ese discriminador. Q11global/Q15/humano/C1 abiertos.

Informe: reviews/baltic-q11-native-slopes-20261112/INTEGRATION.md.
Evidencia: q11-native-slopes-20261112/integration/consumed.json (9bfd45e3),
remaining-body-faces.json (f77cf43f). Paquetes94b9a3ed/41ca2bf8 y escena1e412cc8
sin cambios. Precisión STAG permanece cerrada.
