# Q05C: remate de kit118 frente al terreno sobre el eje vial

Consumidor: decidir si la intersección en planta del remate requiere investigar
altura, antes de proponer una reparación. La figura de Q05B muestra CAP_START
cruzando los seis tramos de cadena76. La proyección por sí sola no es un fallo
de altura. No modificar terreno/modelos ni decidir anchura, huella o jugabilidad.

[EXACT] Q05B090a6fe2 enlaza tramos20542–20547 y vecinos20541/20548. Fuente
cs_kit_118_0000.npz:1520triángulos,608CAP_START/912BODY, SHA dcfc5504; n=3
en todas las caras. heights-view.npz2048²float32 SHA16873c39 es la vista ya
consumida de SOURCE. Índice Q03B6 conserva ALREADY_WORLD_UNCERTIFIED.
road_water_contacts_ev112.py:18–20,44–63 fija grid6m, top=(n-1)*6, filas desde
norte, diagonalNW-SE. Esta triangulación sigue siendo hipótesis del SOURCE,
no prueba de la triangulación del motor. Shapely2.1.2 local verificado; método
BaseGeometry.intersection(self, other, grid_size=None).

[DESIGN] Para los8tramos distintos, intersectar cada cara de lecho con el eje,
partir los intervalos en TODAS las fronteras de celdas y diagonales del terreno,
y medir B-H en sus extremos. Conservar cara, categoría, arista e intervalo;
no colapsar capas superpuestas. Un consumidor con recorte racional por
semiplanos y altura racional verifica identidad, cobertura y extremos contra
los mismos bytes fuente, sin llamar Shapely ni al algoritmo productor.
Tolerancia de comparación numérica1e-7m/1e-9parámetro; no umbral de aceptación.
Los contactos puntuales quedan registrados; no se cuentan como longitud.

VERDE: SOURCE_AXIS_CLEARANCE_MEASURED, cobertura exacta de esas caras/aristas
y diferencias verificadas. Mantener frame UNVERIFIED, anchura UNKNOWN y cero
rechazos humanos resueltos. Todos los insumos copiados/verificados antes de
producir; salida nueva exclusiva bajo axis-clearance-20261112 en la raíz resume.
No reabrir ni relanzar Q03C2R1 ni su archivo original terrain-buried.

Contrapruebas cerradas: intersección interior/exterior, punto y arista colineal,
triángulo invertido, cambio de diagonal/celda, signo de altura, triángulo inválido,
fila omitida/extra/duplicada, altura/intervalo/ID cambiado, NaN y pin modificado.
Presupuesto desde00:52UTC: autoría+suite+datos900s, una Claude180s, integración
180s por repro material. LOD nativo tiene prioridad al obtener caja pública.


## Marco Roadway y Q05C completados, 12-11

ROADWAY_NATIVE_FRAME_VERIFIED: raw_row,26vertices/3modelos, otras3hipotesis
rechazadas. Run38d2af2d cerrado ordenadamente y lease liberada; hashes del
despliegue exactos. Captura completa y consumidor en runtime-lod-20261112/runtime.
No acepta otrosmodelos,render,superficies fisicas,conduccion ni accesos. La pareja
previa de superficies sigue inconclusa. CeroCUA; sin run/lease propio pendiente.

Q05C SOURCE_AXIS_CLEARANCE_MEASURED:8ejes/59registros, CAP_START B-H
[-0.122174,+0.012307]m, BODY[+0.012307,+0.058336]m. Claude SOUND-with-fixes
integrado con pertenencia racional de extremos al triangulo, mutante de diagonal
y limites de orientacion/cobertura.8tests PASS;R1 0.875s,datos numericos identicos
aR0. Fallo conservador de franjaGEOS deunaULP documentado, no forzado aPASS.
Fuente ALREADY_WORLD_UNCERTIFIED; ejes no equivalen a anchura ni huella fisica.
Plan: plans/baltic-kit118-axis-clearance-20261112.md; evidencia axis-clearance-20261112.

Siguiente: Q03/Q05, fuente/pose/huella completa de capas y ambos accesos; no
repetir las sondas consumidas. Nueve rechazos humanos yC1 siguen abiertos.
