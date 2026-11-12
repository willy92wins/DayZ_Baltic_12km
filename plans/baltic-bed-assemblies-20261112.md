# Q03/Q11: contorno completo de cont65 y kit118

Continuación del plan global aprobado, Q11: medir ambos sitios antes de elegir
elevar terreno o abatir modelo. Codex ejecutor/integrador. No repetir las
unidades consumidas ni atribuir una cara al recibo humano por proximidad.

## Descubrimiento [EXACT]

CONT65-VIS-01 corresponde al recibo humano `continuous-65.0-0`, aún OPEN y
GEOMETRY_UNBOUND. `continuous65-feedback.json` SHA350f73f7 dice expresamente
que su posición es parada de tour, no geometría del defecto. El catálogo
guardado `pilot-visible-surface-extraction-20261028/models.json` SHA61a01d88
define sitio `65.0-0`, nueve piezas ID19394389..19394397. kit-118 tiene26piezas
ID19394363..19394388. Es selección semántica de sitio guardado, no localización
del rechazo humano. Escena12dc20c2 y poses completas ya verificadas.

Lectura acotada1,031s: cont65 tiene8816caras bed,308aristas exteriores exactas
tras ensamblar,13070interiores; kit118 tiene24244caras bed,714exteriores y
36009interiores. Ninguna multiplicidad>2. Ambos tienen608CAP_START y608CAP_END.
Visual/Roadway bed exactos. Bbox+2m da182/536instancias, sin proxies,50/78modelos;
571792/1655895caras Visual instanciadas. No confundir esos bboxes con huella.

## Trabajo [DESIGN]

1. Ligar cada pieza por site/ID/modelo/estación/hash; verificar todos los
   ordinales/categorías. Ensamblar aristas por XYZ exacto. Una arista compartida
   sólo es interior si las caras tienen interiores a lados opuestos en planta;
   rechazar duplicados superpuestos/nonmanifold. Conservar cada unión entre
   instancias por identidad. Separar CAP_START/BODY/CAP_END del contorno.
2. Perfiles completos de cada arista contra terreno SOURCE6m/NWSE, campo pond/
   mar nominal0,75 y todas las caras de agua/lecho intersectadas. Visual y
   Roadway separados. No promover superficies a volumen de agua.
3. En CADA tramo positivo B−H, recortar su intervalo positivo exacto y tomar
   el punto medio; insertar5% hacia el centro de cara. Segmento2m hacia fuera
   y+0,5m arriba, conservado incluso si el receptor queda bajo terreno/agua.
   Son testigos finitos, no cobertura continua de área ni cámaras humanas.
4. Consultar índice completo para bbox de sitio+2m+guard numérico. Por segmento,
   recortar candidatos con cajas conservadoras, conservando origen fuera del
   área. Cuatro hipótesis; quads convexos, caras potencialmente opacas y guard
   SAT1e-8m. Sólo excluir cara receptora; verificar todos los demás componentes.
5. Si el único impedimento es caja del origen, intentar certificado racional
   de separación de todos los vértices Visual de cada pieza de lecho implicada,
   mediante normals candidatas de sus caras. Las cajas de vegetación conservan
   INCONCLUSO; no inventar sólidos ni mover origen. Registrar certificados y
   resultado previo, sin ocultar causas que permanecen.
6. Consumidor independiente reenumera incidencias/IDs/candidatos, perfiles
   baricéntricos, clipping y rayos simplex; valida certificados racionales de
   soporte completo. Reutiliza helpers congelados por SHA de bed-boundary y
   bed-origin. Declarar loader/inspect/SAT y convenciones compartidas; no lanzar
   CLIs históricas. Denominadores exactos y mutantes de instancia/ID/perfil,
   costura interna, cap lateral, subintervalo positivo corto y falsa promoción.

PASS local: perímetros ensamblados y testigos SOURCE consumidos en ambos sitios,
con cero omisiones/duplicados. No cierra Q03global, Q11reparación,9humanos/C1,
marco nativo, render o agua física. Después elegir delta por clase con sus
protecciones, no rebajar juntas interiores ni cambiar agua para obtener PASS.

## Límites antes de corrida1

1800s agregados;600s/fase,1GiB RSS observado,<=64MiB producto por sitio,
<=128entradas y600instancias por sitio. Procesos separados para cada sitio y
caminante, evitando duplicar la escena en memoria. Una adversarialClaude180s;
integración600s agregados. DEBUG_PROCESS, snapshots exclusivos, backups SHA
antes de derivar; grandes entradas reutilizan copias inmutables verificadas.
No ampliar presupuestos ni relanzar productos consumidos; preservar parciales.
CeroCUA/juego/PBO/WRP, fuentes intactas, sin tocar la sesión DayZ ajena.


## Cont65 y kit118 completos medidos, 12-11-2026

ASSEMBLED_BED_BOUNDARY_AND_SOURCE_SEGMENTS_VERIFIED: cont65/kit118 completos,
9/26piezas,8816/24244caras bed,308/714aristas exteriores,304/950juntas entre
piezas. 14/1aristas positivas y25/2testigos;17/2libres bajo4hipótesis SOURCE.
Cont65 tiene18libres en row y17en column; no escoger la pose favorable.
B−H máximo0,120012918/0,044270951m. Perímetros y perfiles exactos consumidos;
oclusión Visual, no Roadway física ni área expuesta completa. Junta=XYZ exacto.
Proximidad suplementaria no prueba ausencia de T-junctions/costuras aproximadas.
14tests PASS; Claude SOUND-with-fixes integrado. R0 137,859/1800s,
integración52,516/600s;RSS880.340.992B,33procesos retirados.58/84entradas con
backup SHA,fuentes intactas. Productos c1bf490b/672fdc16;consumed-r1 b4530359/
8e9cf6cb,figura inspeccionada. Plan plans/baltic-bed-assemblies-20261112.md.
Q11 ya dispone de ambas mediciones: verificar autor y plantear delta protegido
de bordes, sin rebajar juntas ni cambiar agua. No mapa reparado/aceptado.
Q03/Q05/Q08 efectivo,28puentes nativos,9humanos/C1 siguen abiertos.
CeroCUA/push/run/lease/cola propios; DayZ ocupado por sesión ajena.
