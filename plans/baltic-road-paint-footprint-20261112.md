# Q05/Q11: pintura vial y cuatro remates completos

Continuación autorizada tras588c9669. Consumidor: decidir el contacto de los
remates completos con la carretera pintada, sin sustituir su anchura por el eje
ni atribuir al motor una clasificación SOURCE. Escena candidata1ee8edbe,
consumidor13f9f664. No repetir fuente/compilado/PBO/escena ya consumidos.

## Descubrimiento verificado [EXACT]

- `reviews/baltic-road-paint-footprint-20261112/author-binding.json`,
  SHA2a12f7d2717b216b26b79668e3b658a03066000cad2ed86dfdad81e5b974be3f,
  fija ocho entradas PAA a los PNG y manifiesto de surface-final-ae.
- PBO real775454487B/10e09e3f,6827entradas. Sus ocho payloads de las teselas
  (21,8),(21,7),(13,16),(13,17),SAT+mask, coinciden byte a byte con el manifiesto
  `E:/DayZ-Baltic-Build/v31-pond-layer-20261013/ev112-build-20261018/surface-final-ae/manifest.json`,
  SHA4e88056f1ffb8969cb0e7e8f4c8ab71db0a6c219c51810e163600b9f6c41d0e4.
  También hay copias idénticas runtime-b/final-ad; no prueba cuál ejecutó primero.
- Generador del worktree original, build_surface_v30.py, SHA12547a56758a3b9935ffe5aff7cc5569924b7742d35d27c7bb8c96290ff72e03,
  coincide con generator_sha256 del manifiesto. La copia de este checkout tiene
  SHA3304a933 y NO sirve para atribuir ese artefacto.
- Generador original:99–107 muestra cada0,5m por arclength, excluye extremo final;
  :194–198 clasifica radio3,5m y exclusión por celda rebajada; :245–265 agua
  sobreescribe pintura. :60 y:173–180 fijan512px/384m/64px y centros a0,5m.
- Patch original SHA00bfecc6e077b0b20402a50a9641866430ebade80836493f4f25440e7c0decf9:
  :249–289 afectadas por rebaje/pintura previa, máscaras causeway/dam y clearings;
  :313–329 mezcla PNGbase/regen por zona. El manifiesto no fija su hash histórico:
  mecanismo leído, identidad histórica del patch todavía no acreditada.
- Referente de ejes: reference.npz94ecbca6; road-grade-chains-v6.json
  b31fb7d72398981ee98132ce59eab48c4aa404043718475fbb2725b13de1b824.
  `verify_roads_v30.py:43–46` del original20d9e296 liga esos dos archivos.
- Cuatro remates608triángulos cada uno: kit118_start19394363,kit118_end19394388,
  cont65_start19394389,cont65_end19394397. Geometría desde scene.inputs, no
  constructor Sources histórico. IDs, categorías y cajas exactas en author-binding.
- El terreno pintado0f3034c7 NO coincide con SOURCE16873c39 en las ventanas de
  cada remate+5m:27/72,71/72,56/80,27/54vértices distintos respectivamente.
  Rangos SOURCE−pintado: kit_start[-2,402795,+0,193778]m,
  kit_end[-1,994749,+0,838733]m,cont_start[-4,588759,+1,069274]m,
  cont_end[-2,424148,+0,718821]m. Son ventanas, no desniveles de calzada medidos.
  Reconstruir pintura desde SOURCE actual perdería la historia del artefacto.

## Implementación y consumidor [DESIGN]

1. Backup verificable de entradas locales/recibos/PNG/PAA/ejes/máscaras antes de
   escribir producto nuevo. Fuentes fijadas porSHA antes/después; salidas nuevas
   bajo `baltic-resume-20261111/road-paint-footprint-20261112`.
2. Reconstruir la elegibilidad de pintura en los píxeles completos que intersectan
   los cuatro caps, con margen suficiente para zonas y blur. Distinguir terreno/
   aguaEV95 de losEV112 del autor; aplicar zonas de patch y clearings según bytes
   fijados. Comparar los PNGfinales con la composición base/regen guardada en
   todas las ventanas. Decodificar PAA reales con el consumidor existente fijado;
   comparar la parejaPNG/PAA sin presentar compresión como igualdad de píxeles.
3. Conservar dónde base y regen coinciden pero sus etiquetas de pintura difieren:
   allí la imagen no identifica por sí sola la intención. Reportar ambigüedad;
   no elegir la clasificación favorable. La reconstrucción es una receta que
   reproduce el artefacto, no prueba del ejecutable histórico del patch.
4. Intersectar TODOS los608triángulos de cada cap con los cuadrados de píxel y
   las dos mitades NW-SE de cada celda SOURCE6m. Guardar por cara/celda/píxel
   áreas, extremaB−H y B−W y área de B>H(además B>W por separado), antes/después
   del candidato. Referente de estanques: footprint084171b0(field/plane), mar
   nominal0,75m; es contexto del campo, no oclusión de todos los modelos de agua3D.
   No regenerar pintura con esa agua posterior. Comparar también fuera de pintura
   para que no desaparezcan caras al seleccionar el dominio vial.
5. Productor geométrico con Shapely; consumidor separado con recorte racional
   por semiplanos, interpolación exacta de triángulos y conservación del área
   completa de cada cap. No un consumidor que llame a su propia transformación.
   Tolerancia de comparación de áreas1e-7m²/alturas1e-7m, fijada antes de medir;
   signos y áreas racionales positivas sin tolerancia de aceptación.
6. Figura de las cuatro ventanas, con caps, dominio de pintura/ambigüedad y
   diferencias de superficie. Inspección offline. Una adversarialClaude,
   integrar hallazgos materiales y conservar datos iniciales si son consumibles.

VERDE local: SOURCE_PAINT_FOOTPRINT_AND_CAP_CONTACTS_MEASURED, con cobertura
total y distinción cierta/ambigua. No declarar calzada física, visibilidad entre
otras capasVisual, recorrido, ni aceptación de los nueve rechazos/C1. La huella
es el dominio discreto de elegibilidad de pintura; blur,shader y terreno no
equivalen a un polígono físico de carretera. Ambos accesos completos siguen
enQ05/Q07 después de esta medición, no se cierran por medir sólo los caps.

Contrapruebas cerradas: píxel lateral que el eje omite; franja borrada por rebaje;
agua sobre pintura; mezcla base/regen y ambigüedad; desplazamiento norte6m;
usar terreno actual en la receta histórica; diagonal/celda omitida; cap omitido,
cara duplicada, exposición interior con vértices bajoH; NaN/ID/hash alterado.
Presupuesto ejecución inicial900s agregado,300s/fase,1GiBRSS,512MiBproducto;
una review180s e integración300s. No ampliar después de ver resultados.
El descubrimiento leído1,047+2,578+0,625s y búsqueda de rutas terminada se
conservan aparte, no son ejecución del productor de esta unidad.
CeroCUA/despliegue/WRP nuevo. DayZ ajeno6672d217 sigue ocupado; no gestionarlo.

## Pintura y remates completos Q05/Q11,12-11-2026

PAINT_FOOTPRINT_REVIEW_INTEGRATED:2432caras/9264fragmentos,5875píxeles,
conservación racional de toda el áreaXZ por cara. Producto1244c6cd intacto;
consumidor finalfa4c1e41.59entradas respaldadas enZIP verificado,22tests,
Claude SOUND-with-fixes integrado,21procesos retirados,ceroCUA/despliegue.
Inicial49.984/900s, integración36.547/300s, revisión146.468/180s.
B>H después:kit118 inicio17.570327m²/max0.037062m y final20.651609/max0.022075;
cont65 inicio19.365290/max0.147402 y final16.018783/max0.207112.
La receta etiqueta9.634158m² positivos del inicio kit118 como pintura,
pero máscara negra compartida con otrasgravas: identidad vialAMBIGUA.
Nunca interpretar0m² de receta como ausencia de carretera. Áreas ambiguas
88.949644/103.599388/28.080736/29.573716m². CampoW no es todaagua3D.
Siguiente plans/baltic-cap-scene-exposure-20261112.md: composiciónVisual/
agua3D/Roadway de áreas positivas en cuatro hipótesis antes de elegir otro
ajuste. Censo49instancias, sin proxies; todavía no medición de exposición.
Q03/Q05/Q11global, ambosaccesos, motor y nueve rechazos/C1 siguen abiertos.
DayZ ajeno9f351408 ocupado10:07:18Z; sin run/lease/cola propios.
