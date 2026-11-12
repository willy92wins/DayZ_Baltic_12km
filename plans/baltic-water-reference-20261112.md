# Q08: referente geográfico y cinco discontinuidades, 12-11-2026

Unidad del plan vigente Q08/P2/P8; Codex ejecutor/integrador. No edita mapa.
Descubrimiento: v10b fue aceptada como base de orillas/niveles, según
`plans/v30-cadena-desde-diseno.md:149` y README v11:8–18. El JSON de aceptación
enlazado por ese README no existe en los dos checkouts inspeccionados; no se
presenta como recibo leído. Los cuatro archivos de diseño existen bajo
E:/DayZ-Baltic-Build/v30-v10/design y se fijan por hash antes de usarlos.

## Alcance y revisión previa

[EXACT] `build_v30_water.py:114–120` consume contour_lakes, water_v3, streams
tier>=2500 y profiles. `:170–246` conserva lagos y asigna niveles a ríos mediante
el perfil más cercano del conjunto: un río sólo poligonal carece de perfil
propio. `design_water_v3.py:69–80` orienta los perfiles por cotas del relieve;
el último punto no constituye por sí mismo un receptor acreditado.
`plans/ev112-shape-gates-20261025.md:7` prohíbe elegir receptor por proximidad.

[DESIGN] Catalogar todos los elementos seleccionados del diseño previo al
recorte del borde, cada parte poligonal, propiedades/anchuras declaradas y
vínculos explícitos a profiles. Medir contactos entre partes, distinguiendo
área/línea/punto, y particiones por identidad/localización. No llamar receptor
a un contacto geométrico. Conservar componentes aislados y huecos.

Para las cinco aristas guardadas, intersectar exactamente su segmento de 6 m
con el referente; separar los cuerpos a <=12 m (sólo contexto). Repetir con
aritmética racional y anillos GeoJSON sin usar Shapely en el consumidor local.
Conservar todos los intervalos, incluidos componentes múltiples y agujeros.
Medir soporte del intervalo común mojado SOURCE respecto al diseño.

Inspeccionar además ventanas de hasta 78x78 m alrededor de cada arista: clip de los
triángulos de terreno/field con W>H, grafo por contacto de longitud positiva,
vínculos a partes del diseño por intersección de área positiva. La adyacencia
se calcula en las aristas originales compartidas, sin soldar coordenadas de
polígonos calculadas en coma flotante. Guardar las
caras y contactos de referencia que comparten un componente SOURCE local.
Esto es conectividad de proyección nominal, no continuidad 3D ni volumen de
agua, ni topología global actual. No soldar nada para construir el grafo.

El catálogo es ANTERIOR al recorte de borde y a deltas posteriores v31. Sus
conexiones no son la topología aceptada del mapa actual; no se reconstruyen
flags históricos faltantes. Las cinco aristas están >60 m del borde, pero
esa distancia sola no prueba ausencia de cualquier delta posterior.
Las anchuras declaradas son metadatos, no sección útil física. Conservar
ausencias y ambigüedades; no inventar perfil para el río sólo poligonal.

## API y validación

[EXACT] Shapely instalado en GIS env: geometry/geo.py:54 shape;
geometry/base.py:343 distance, :669 intersection, :764 covers,
:817 intersects; strtree.py:109 query devuelve índices, :31 STRtree.
NPZ y convención SOURCE NW/NE/SW/SE, 6 m, norte=12282, verificadas en
tools/water_anomalies/common.py y tools/water/pond_footprint_v31.py.

Productor: Shapely + BFS. Consumidor: reconstrucción de catálogo y contactos
desde entradas fijadas, grafo union-find; aristas por Fraction/ray casting.
La librería GEOS se comparte para polígonos/ventanas; declarar ese límite.
Pruebas: isla/agujero, contacto puntual vs lineal, componentes intercambiados
con igual conteo, omisión/duplicado, intervalo desplazado y wet projection con
separación seca. Rechazar NaN/inf y productos no ligados a entradas.

PASS de unidad: cobertura exacta por IDs, coincidencia de los consumidores,
respaldo íntegro y fuentes sin cambios. No es PASS de hidrografía global.
FAIL: pin/esquema/correspondencia/cálculo; INCONCLUSO: presupuesto o recursos.

Antes de primera corrida: 240 s agregados iniciales, 120 s/fase, RSS 1 GiB;
120 s agregados para integración de hallazgos. No ampliar ni relanzar un
producto consumido. Una adversarial Claude nativa <=180 s, sin subagentes.
Backup SHA de cada entrada antes de producir. Salidas nuevas exclusivas;
DEBUG_PROCESS y retiro observado. Cero CUA/DayZ/PBO/WRP.

## Integración de adversarial, sin alterar producto R0

Claude SOUND-with-fixes, 48,422 s. H1/H2: clasificar contactos por GEOS es una
dependencia compartida; se explicita en el recibo. Un suplemento mide área y
perímetro del contacto 216/217, mínimo/máximo de enlaces a SOURCE y certifica
puntos interiores de ambos polígonos con Fraction. Para SOURCE verifica además
baricéntricas estrictas y W>H exacto. Guarda numérica de testigo: distancia a
borde >=1 micrómetro y altura positiva >=1 micrómetro; no es tolerancia física
ni se usa para filtrar/reclasificar el grafo R0. Sin testigo: INCONCLUSO.

H3: la sugerencia de exigir 77 claves NPZ sería incorrecta: hay 114 y el diseño
incluye arroyos de tier inferior que se excluyen del producto. Se contabilizan
todas las claves, sus features seleccionadas/excluidas y los cuatro cuerpos
fluviales sin id/osm_id/body. No se infiere una asociación espacial alternativa.
`build_v30_water.py:205–208` acredita el contrato explícito property.id;
`design_water_v3.py:174–178` crea los ríos poligonales sin clave de perfil.
Shapely base.py:391 representative_point sólo propone testigo: Fraction lo
certifica de manera independiente. No se cambia el grafo ni regenera R0.


## Referente de agua ligado al diseño base, 12-11-2026

WATER_REFERENCE_BASE_AND_LOCAL_PROJECTION_VERIFIED: 761 elementos, 921 partes,
cinco ventanas SOURCE; catálogo previo al borde/deltas posteriores. Los 668
componentes del referente dependen de GEOS compartido, no son topología global
actual. Intervalos de las cinco aristas comprobados con Fraction.
Los estanques way/43059838 y way/43059839 ya se solapan 16,160265 m² en el
diseño base; testigos racionales a >1,4 m de sus bordes y dos enlaces SOURCE
robustos. No atribuir una unión nueva a su discontinuidad. Las otras cuatro
aristas cruzan Шелонь, sin ID explícito de perfil; no inventar receptor/nivel.
114 perfiles contabilizados: 77 seleccionados, 37 excluidos por tier, cero
huérfanos/duplicados. 13 tests PASS y Claude SOUND-with-fixes integrado.
R0 17,719/240 s; integración 17,469/120 s; backup SHA de siete entradas,
fuentes intactas, procesos retirados. Producto e8bd5267 conservado.
Plan: plans/baltic-water-reference-20261112.md. Evidencia: water-reference-20261112
bajo E:/DayZ-Baltic-Build/baltic-resume-20261111; consumed-r1 y contact-proof-r1.
Figura final views-r1/reference-context.png inspeccionada. Cero CUA o cambios
de mapa. Q03/Q05, referente efectivo global y reparación siguen abiertos.
Sonda28puentes pendiente por el mismo run ajeno; sin run/lease/cola propios.
