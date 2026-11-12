# Q03: resolver el origen del segmento608:0

Continuación autorizada del plan global y del checkpoint a66016a3. Codex ejecutor
e integrador. No modificar geometría, mover observador, relanzar perfiles o
atribuir un defecto humano. La arista608:0 es la única positiva del perímetro
sin cobertura completa de otra pieza; el recibo anterior es inconcluso sólo
porque el origen pertenece a la AABB completa de kit118_0000.

## Descubrimiento verificado

`bed-boundary-20261112/product-r0/boundary.json` d924d7ff y `consumed-r1.json`
2e7aeb18 fijan segmento/identidades/30candidatos/4marcos. Ninguna cara, terreno
o agua lo bloquea. Origen[8271,278594;8,516141;8920,571095]. Modelo19394363
ya mundial:1544caras Visual (1520lecho+24agua),4632vértices usados. No proxies.
Diagnóstico de sólo lectura0,062s: una normal de la cara952 deja el origen a
~1,17134m del soporte de TODOS los vértices. Es candidato numérico, no prueba.

## Trabajo [DESIGN]

1. Fijar producto, recibo,27entradas y loader congelado. Copiar metadatos a
   backup nuevo; reutilizar backups grandes previos por SHA. SOURCE intacto.
2. Buscar normal entre las caras; selección float por lotes<=64, sin
   usarla como criterio de aceptación. Derivar la normal elegida con Fraction
   desde los tres vértices exactos de una cara fijada, sin jitter ni Qhull.
3. Hallar el máximo producto escalar entre TODOS los vértices Visual del modelo
   y demostrar que el origen excede ese soporte en>1e-8m. Certificado racional:
   gap>0 y gap²>norma²·(1e-8)². Un plano así separa también toda envolvente
   convexa de esos vértices, incluidas caras/quads y cualquier volumen interior.
   Si no existe normal candidata certificable, conservar INCONCLUSO.
4. Consumidor: determinantes y dot escalares propios, censo exacto por
   (instancia,cara,slot), soporte máximo completo, normal/origen/identidades
   fijados. Ni una cuenta igual ni quitar vértices permite PASS. Confirmar que
   las cuatro hipótesis conservan el mismo segmento/única caja obstructora y
   los flags previos. Promover sólo ese segmento SOURCE, nunca render/agua nativa.

PASS local: SOURCE_SEGMENT_FREE_WITH_ORIGIN_SEPARATOR para608:0, con soporte
del modelo completo y respaldo del consumidor previo. No prueba área expuesta,
fallo humano, marco nativo o mapa reparado. Reparación posterior necesita cumplir
las protecciones de agua, continuidad, Roadway y límites del plan global.

## Validación y parada

Antes de primera corrida:180s agregados,60s/fase,1GiB RSS, salida<=8MiB.
Una adversarialClaude<=180s; integración<=120s agregados. DEBUG_PROCESS,
source snapshots, destinos nuevos exclusivos y retiro observado. No ampliar
productos consumidos. Positivos analíticos y negativos: punto interior/sobre
plano, normal invertida, soporte falsificado, origen desplazado, vértice/cara
omitida o duplicada, mismos recuentos con IDs cambiados, aceptación global falsa.
Backups previos; ceroCUA/juego/PBO/WRP. El run ajeno no condiciona esta unidad.

## Revisión y continuación

Claude SOUND en43,359s; sin hallazgo material. N1: enlazar código congelado
del raycast previo y prueba de oclusor del mismo modelo, sólo se excluye cara608,
no el modelo completo. N2: negativo directo de ID duplicado en el consumidor.
N3 mantiene loader compartido explícito; N4 cosmético, sin cambio adyacente.
R0 falló por shadow de import antes de datos; se restauró sys.path tras cargar
Scene congelado. R1 produjo/consumió una sola vez el certificado. R2 sólo tests
y consumidor tras esos dos ajustes; productoR0 se conserva.

El plan global Q11 exige medir kit118 Y cont65 antes de elegir elevar terreno
o abatir modelo (`quality-council-procedural-map-20261029.md:49`, worktree
original). Este resultado no autoriza atribuir al punto608:0 el rechazo humano
de kit118 ni reparar el otro sitio sin su diagnóstico.


## Origen608:0 certificado fuera del modelo, 12-11-2026

SOURCE_SEGMENT_FREE_WITH_ORIGIN_SEPARATOR: el mismo origen queda fuera de
la envolvente convexa de todos los4632vértices/1544caras Visual del modelo.
Plano racional desde cara952, margen1,171340188m. Se conservan los tests de
toda la escena y el segmento fijo bajo cuatro hipótesis; sólo se sustituye
el inconcluso de la AABB. No mover/rebajar las siete juntas con kit118_0012.
La arista608:0 tiene B−H máximo0,044271m; su segmento SOURCE queda libre,
sin atribución a foto humana, área visible, agua física o reparación aceptada.
7tests PASS y Claude SOUND, dos observaciones integradas. R0falló por import
antes de datos; R0+R1 8,188/180s, integraciónR2 3,890/120s. RSS417.071.104B;
18procesos retirados,3backups metadata y27fuentes de escena SHA intactas.
Producto bdf6789e; bed-origin-20261112/product-r0/consumed-r2.json7b6ce240.
Plan: plans/baltic-bed-origin-20261112.md. Q11 exige medir también cont65
antes de elegir elevar terreno/abatir modelo; Q05huellas/accesos y Q08efectivo
siguen abiertos. Sonda28puentes pendiente por run ajeno,9humanos/C1 abiertos.
CeroCUA/push/cambios de mapa; sin run/lease/cola propios.
