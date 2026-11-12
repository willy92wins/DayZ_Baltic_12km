# Q04: coordenadas del LOD nativo

Unidad nueva derivada de b11e4d6f. La pareja anterior ejecutó384sondas porbrazo,
pero respondió sólo terreno idéntico. No se repite ni se convierte en PASS.
Consumidor de esta unidad: escoger la convención local raw/origin y la matriz
row/column para las caras guardadas. No acredita contacto físico o apariencia.

APIs leídas [EXACT], scripts vanilla coincidentes con scripts.pbo instalado:
Object.c:98 GetLODS(out array<LOD>),101 GetLODName(LOD),103GetBoundingCenter;
gameplay.c:210 LOD.NAME_ROADWAY="roadway",218GetVertexPosition(int).
Object.c:106–124 busca por nombre, sin atribuir un índice de array al LOD.
LOD no expone conteo global de vértices: sólo se piden índices que figuran en
las caras B0 guardadas de los mismos modelos pinneados. No barrer hasta fallo.

[DESIGN] Misión nueva, mismo PBO candidato verificado52af727c. Leer inventario
local, tres modelos únicos, lista completa de nombresLOD y único "roadway".
Para TODOS los índices usados por las20caras Roadway de B0, registrar vector
nativo local y sus dos transformaciones ModelToWorld/ObjectModelToWorld.
GetBoundingCenter sólo diagnóstico: no presuponer su espacio. Sin crear/mover
objetos, sin CE, sin cambiar WRP/PBO. Jugador cercano estable10s y nonce nuevo.

Esperado independiente: B0 y24filasB2 ya guardados, joins exactos por modelo,
LOD/face/vertex-index. Sin nearest, tolerancia0.03m fijada. El consumidor exige
cobertura exacta, mundo/nonce/instrumento/paquete, captura completa y matrices
iguales a las medidas anteriormente. Selección sólo si una hipótesis satisface
locales y mundo de TODOS los vértices; de otro modo INCONCLUSIVE.
No llama Visual a ViewGeometry ni asume que el orden de GetLODS sea el delP3D.
Sólo Roadway queda resuelto; render/colisión/Roadnet y accesos permanecen abiertos.

Contrapruebas cerradas: missing/duplicate/extra vertex, shape/LOD ambiguo,
pose cambiada, nonce/mundo/fin inválidos, NaN, APIs discordantes, raw y origin,
ninguna hipótesis/ambigüedad. Fuente B0/B2/paquete/captura previa porSHA.
Presupuesto desde23:55UTC: autoría+suite900s; una review Claude autocontenida180s,
integración180s sólo repro material. Una ejecución nativa300s desde admisión,
captura60s, FIFO público y cierre porrun_id. Sin CUA ni toma de runs ajenos.
Backups: b11e4d6f y runtime-pivot-20261112 sellados; todo nuevo bajo
E:/DayZ-Baltic-Build/baltic-resume-20261111/runtime-lod-20261112.

R2 offline:8tests/linter PASS, Claude SOUND-with-fixes integrado. Despliegue
verificado14b90c6f. Tres esperas sin arranque por caja ajena, ultima perdida de
ventana antes del lanzamiento. Nueva FIFO pendiente; no runtime propio aun.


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
