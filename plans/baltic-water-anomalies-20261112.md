# Q08: adjudicar las anomalías guardadas del agua

Codex ejecutor por petición viva. Deriva de Q08 del plan global aprobado:
clasificar las 5 discontinuidades, 65 saltos y H==W sin soldar ni relajar agua.
El análisis histórico puede avanzar sin motor; no cierra el referente global
de cuerpos, clases, anchuras o receptores. Sonda nativa de puentes pendiente.

Descubrimiento [EXACT]: los 65 registros guardados tienen un lado pond y otro
mar nominal; H-W positivo por ambos lados en el punto de corte. Las cinco
claves de orilla enfrentan dos celdas pond. `pond_footprint_v31.py:59-89`
calcula conectividad entre cuatro celdas incidentes por aristas sumergidas,
promedia planos por componente y eleva el campo hasta min(H+.02, max P).
`:106-124` comprueba nuevos contactos sobre divisorias originalmente secas;
el informe guardado ya cuenta 11. Falta ligar los cinco casos a ese mecanismo.
`verify_native_shore_census_ev112.py:79-119` fija H==W exacto y el límite 1e-9;
`road_water_contacts_ev112.py:80-107` define el corte y ambos valores del campo.

[DESIGN] Consumir los censos guardados, sin repetir su generación: identificar
todas las claves con posiciones distintas, los 65 pasos, las cuatro caras
H==W y los dos segmentos nulos. Conservar identidades, celdas, caras y puntos.
Recalcular terreno/campo en ambos lados. Para cada una de las cinco aristas,
medir los intervalos continuos sumergidos bajo planos originales y bajo los
dos campos Visual, además del desnivel en su intersección. Nunca convertir
esta sección 1D en prueba de volumen, agua física o visibilidad.

Reconstruir el grafo de cuatro celdas en ambos extremos y comparar la fórmula
leída con los valores guardados. Coincidencia local reproduce el mecanismo;
no prueba por sí sola qué ejecutable histórico escribió el archivo. No
proponer un clamp que cierre otra conexión ni corregir el campo en esta unidad.

Consumidor independiente: selección por diccionario de claves, aritmética
Fraction para coordenadas baricéntricas e intervalos y búsqueda del grafo por
recorrido. No importa el clasificador productor. Comprueba el conjunto exacto
de IDs y posiciones, no sólo cantidades; intercambiar dos casos debe fallar.
Los datos de entrada congelados y su lectura son compartidos, límite explícito.

Pruebas: límite seco pond/mar, salto sumergido que no puede declararse seco,
divisoria que se abre tras elevar el campo, conexión ya existente, contacto
de longitud cero, H==W, instancia/celda intercambiada, omisión/duplicado y NaN.
Backup SHA de las siete entradas antes de derivar. Salida nueva
E:/DayZ-Baltic-Build/baltic-resume-20261111/water-anomalies-20261112.

Presupuesto previo: autoría 1800 s; ejecución 180 s agregados, 120 s por fase,
1 GiB RSS muestreada, salida <=16 MiB sin backups. DEBUG_PROCESS; todos los
procesos retirados. Una revisión Claude <=180 s y una integración material
<=120 s agregados. No reabrir un intento consumido ni nuevas rondas de estilo.

PASS WATER_ANOMALIES_SOURCE_ADJUDICATED exige cobertura 65/5/4/2, enlace a
ambos lados y acuerdo numérico independiente. Clasificación inconclusa se
conserva como tal; no fuerza PASS de agua. Q08 global, Q03/Q05, nueve rechazos
humanos y C1 siguen abiertos. Cero geometría modificada, build, motor o CUA.


## Anomalías de agua adjudicadas en SOURCE, 12-11-2026

WATER_ANOMALIES_SOURCE_ADJUDICATED. Los65saltos guardados son pond/mar nominal
con H sobre ambos en el corte (mínimo0,116001077m); no son65roturas sumergidas.
Las5discontinuidades de orilla abren contacto Visual sobre divisorias secas de
los planos base, con desnivel en el tramo común de3,244 a59,533mm. La fórmula
local reproduce10extremos; identidad del ejecutable histórico no acreditada.
4caras H==W entre107.641censadas;2segmentos exactamente nulos, sin eliminarlos.
11tests PASS; Claude SOUND-with-fixes77,390s, tres hallazgos integrados.
R0 5,844/180s; integraciónR1+R2 5,156/120s. R1falló en la fronteraJSON de la
nueva fixture antes de consumir datos; R2PASS. ProductoR0 conservado f4f75e2b.
BackupSHA de7entradas; fuentes intactas y procesos retirados. Perfiles inspeccionados.
Plan: plans/baltic-water-anomalies-20261112.md. Evidencia:
E:/DayZ-Baltic-Build/baltic-resume-20261111/water-anomalies-20261112.
Q08 global requiere referente por cuerpo/clase/anchura/receptor/topología;
no soldar ni corregir campos sin medir ese delta. No agua física, exposición,
volumen, paso vial o reparación aceptados. Q03/Q05, nueve humanos y C1 abiertos.
Sonda nativa28puentes pendiente por el mismo run ajeno; ceroCUA/push/run/lease propios.
