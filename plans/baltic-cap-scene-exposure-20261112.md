# Q03/Q11: superficies que cubren los cuatro remates

Continuación del plan global, tablasQ03/Q05/Q11 en
`quality-council-procedural-map-20261029.md:41,43,49` del worktree original.
Usuario autoriza completar implementación/validación con backup/adversarial,
sinCUA. Tras cb4530ed/fa4c1e41, antes de elegir otra corrección geométrica.

## Anclas leídas [EXACT]

- Escena candidata `bed-scene-20261112/product-r0/scene.json`1ee8edbe;
  geometría por `scene.inputs[part.input].path`, no constructorSources antiguo.
- Medición completa `road-paint-footprint-20261112/product-r0/product.json`
  1244c6cd, recibo finalfa4c1e41. Cuatro caps608triángulos cada uno,
  9264fragmentos: áreasB>H17.570327/20.651609/19.365290/16.018783m².
  Pintura/otrosgravas no distinguibles por máscara negra; claseambigua
  conservada. Campo de estanques no representa toda el agua3D.
- `reviews/baltic-cap-scene-exposure-20261112/discovery.json`: censo sólo
  lectura1.125s;49instancias únicas,6.446.529B de payloads candidatos.
  Por cap24/10/7/8instancias, Visual66120/28810/15087/12551caras,
  Roadway2492/2714/2480/1862caras. Cero proxies. Grupos: pilotos, estanques
  y vegetación; no filtrar por nombre. SHA de payloads heredados de escena,
  todavía no abiertos en este censo. Revalidarlos al cargar.
- Lector existente `tools/bed_assemblies/data.py:43–64`: formatos indexed,
  selected y world_groups. `common.Scene.source/array/placed` en
  `bed-boundary-20261112/source-r2/common.py:87–108` permite acceso por
  escena y las cuatro hipótesis; no llamar su constructor histórico.
- Bounds es unión conservadora de raw_row/center_row/raw_column/center_column:
  `tools/scene_composition/bounds.py:35–41,69–71`. No convertir cajas en
  contacto exacto. Caps ya-world; no aplicarles poses otra vez.

## Implementación acotada [DESIGN]

1. Backup verificable de los datos/recibos que se consumen antes de producto
   nuevo. Fijar escena, índices, poses, selección de caras, arrays y código
   antes/después. Leer toda la geometría candidata de49instancias; fallar
   cerrado si aparecen proxies/formatos no tratados. No reconstruir escenas.
2. Recuperar todos los fragmentos conB>H de las cuatro superficies completas
   desde el producto fijado; el consumidor debe comprobar dominio y área
   contra las caras originales y terreno, no aceptar sólo un muestreo.
3. Para cada hipótesis de pose, intersectar enXZ la región positiva con TODAS
   las carasVisual candidatas, y recortar por altura de otra superficie>=B.
   Excluir únicamente la misma cara del mismoLOD/instancia; otras caras del
   mismo cap pueden taparla. Distinguir agua, lecho y otrasVisual por roles
   conservados, sin suponer que vegetación o materiales son opacos.
4. Quads no planos: mantener ambas triangulaciones como posibles; no elegir
   la favorable. Las caras verticales tienen proyección de área cero, lo que
   se registra como límite de esta consulta vertical. No decidir exposición
   lateral/humana a partir de esta proyección.
5. Productor GEOS (intersección/unión/diferencia) y consumidor racional por
   semiplanos y resta de polígonos convexos. Censo de candidatos independiente
   del índice espacial de triángulos; identidades/dominio completos. Medir
   áreaXZ de cada fragmento cubierta/posiblemente cubierta/libre y quién la
   cubre; conservación de área y comparación1e-7m². Contacto coplanar separado
   de superior estricto cuando pueda decidirse; no introducir epsilon de
   aceptación. Campo de estanques sólo contexto, aguaVisual desde modelos.
6. Roadway como superficie aparte: cobertura y diferencia de altura. No
   convertir presenciaRoadway en paso físico ni negar contacto en vados sin
   intención acreditada. Mantener pintura ambigua de la unidad previa.
7. Figura y perfiles completos en los bordes de los cuatro caps, comparando
   capas y marcos. La medida vertical es un componenteQ03; lateralidad,
   transparencia y render siguen explícitamente abiertos. Antes de modificar
   alturas, exigir testigo geométrico que sobreviva a las cuatro hipótesis
   y se relacione con los perfiles laterales previos; si no, resolver la
   oclusión/pose específica y conservarINCONCLUSO.

Aceptación local: `SOURCE_CAP_VERTICAL_COVERAGE_MEASURED`, todas las caras y
fragmentos positivos reconciliados, cuatro hipótesis sin omisiones, perfiles
de ambos caps por sitio. No aceptación deQ03global/Q05/Q11 ni de humanos.
No editar alturas/modelos/WRP/PBO ni repetir productores ya consumidos.

Contrapruebas: occluder fuera del eje, agua3D distinta del campo, cara cubierta
parcialmente, coplanaridad, dos oclusores solapados, propia cara excluida pero
vecina incluida, quad no plano con diagonales distintas, cara vertical,
rotación/transposición/centro, candidata omitida, cap omitido, NaN/ID/SHA.
Presupuesto inicial1800s agregado,600s/fase,1GiBRSS,512MiBproducto;
una Claude180s e integración300s, fijados antes del productor. No ampliarlos
según resultado. Descubrimiento1.125s guardado aparte. CeroCUA/despliegue.
DayZ ajeno9f351408 ocupado a10:07:18Z; no adoptar/cerrar ni repetirFIFO sin
cambio de disponibilidad. La sonda28puentes preparada sigue pendiente.

## Caps completos y 28 puentes nativos, 12-11-2026

CAP_COVERAGE_REVIEW_INTEGRATED: consumidor274f6b1b/producto88ef1739 intacto.
49instancias, cuatro caps608caras,959partes B>H y92bordes por cap/marco.
Área libre en las cuatro hipótesis:16,891635/20,651609/19,365290/16,018783m².
28tests, Claude SOUND-with-fixes integrado;42backups ZIP verificados,
54procesos retirados. Inicial430,859/1800s; integración276,765/300s.
Censo sóloXZ sin techoY: mismas49instancias. Catorce diferencias de degeneración
float/exacta, todas de áreaXZexacta0; ningún contacto positivo omitido.
Medida vertical SOURCE: no visibilidad lateral, opacidad, render ni paso físico.

BRIDGE_ROADWAY_NATIVE_FRAME_VERIFIED: raw_row único,28instancias/519caras/
944vértices, error máximo0,000484710m; otras tres hipótesis descartadas.
Consumidor9f6e7bf7; run793e81c6 cerrado ordenadamente, lease liberado,
selfnone/ownernull/cola vacía. RPT prueban mods exactos y no_file_patching.
Cadencia heartbeat incumplida/lease expirada: readopción propia y cierre;
captura166,937s completa, sin relanzar. Sonda baseline conservada.

Siguiente plans/baltic-cap-lateral-witness-20261112.md:32segmentos fijos,
cuatro marcosVisual y ambas diagonales de terreno antes de otra corrección.
Q03/Q05/Q08/Q11 global, accesos, física y nueve rechazos/C1 abiertos.
CeroCUA/push, sin run/lease/cola propios. PBO candidato3fdd6297 sin desplegar.
