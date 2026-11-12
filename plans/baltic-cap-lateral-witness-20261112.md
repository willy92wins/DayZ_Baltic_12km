# Q03/Q11: testigos laterales de los cuatro remates

Continuación de `quality-council-procedural-map-20261029.md:41,49` del
worktree original. Usuario autoriza completar el plan con backup/adversarial
y sin CUA. La unidad de cobertura vertical debe quedar consumida con las
correcciones de su revisión antes de iniciar este experimento.

## Anclas y revisión previa [EXACT]

- Escena candidata `bed-scene-20261112/product-r0/scene.json`, SHA1ee8edbe.
  `tools/cap_scene_exposure/inputs.py` lee por scene.inputs y conserva los
  modelos ya en mundo. Las cuatro hipótesis siguen siendo necesarias para
  Visual: la sonda nativa acredita raw_row sólo en 28 Roadway concretos.
- Caps19394363/19394388/19394389/19394397,608caras cada uno. Producto vertical
  guardado y consumidor racional final deben fijarse por SHA al arrancar.
  Los polígonos libres en las cuatro hipótesis son candidatos a testigo,
  no evidencia de visión lateral ni una tolerancia de reparación.
- `tools/bed_boundary/rays.py:21–36` define intersección racional de segmento
  con triángulo, incluido el caso coplanar; `:67–82` da certificado SAT de
  separación. No reutilizar su `inspect`: restringe capas y depende de una
  escena anterior. `tools/road_paint_footprint/geometry.py:51–54` conserva
  celda6m, norte12282 y las cuatro esquinas de terreno.
- Bounds de escena encierra las cuatro transformaciones; caja sólo como
  broad phase. El lector debe rechazar proxies no resueltos. No filtrar por
  nombre, por Y del cap ni por proyección XZ de área cero: una cara vertical
  puede cortar una línea lateral.

La revisión del diseño identifica dos límites materiales: la diagonal nativa
del terreno no queda acreditada por las pruebas Roadway y todas las VisualLOD
no necesariamente renderizan juntas. Se consideran ambas diagonales como
oclusores posibles y todas las Visual disponibles. Un bloqueo es conservador,
no una afirmación sobre lo que ve el jugador. No se eleva terreno ni se abate
otro modelo durante esta unidad.

## Ejecución acotada [DESIGN]

1. Elegir un punto por cap, determinista: centro de vértices del polígono
   convexo libre de mayor área del recibo final, con desempate por identidad.
   Revalidar pertenencia estricta a su cara y B>H con aritmética racional.
   Guardar coordenadas racionales; no confiar en que el redondeo decimal del
   polígono conserve por sí solo la pertenencia.
2. Ocho ojos por punto: offsets XZ(±10,0),(0,±10),(±10,±10)m. Altura de ojo
   sobre máximo de las dos triangulaciones SOURCE de terreno y mar nominal
   más1,7m. Son puntos de consulta, no cámaras ni posiciones jugables probadas.
   Determinar censo completo de instancias contra las 32 cajas de segmentos.
   Límite2000instancias/1GiB; proxies/formato desconocido => INCONCLUSO.
3. Backup verificable antes del producto de todos los inputs que se lean.
   Recorrer carasVisual completas de cada candidato, incluyendo verticales;
   quads con ambas diagonales. Roadway se registra aparte y no tapa Visual.
   Terreno continuo de todas las celdas atravesadas, ambas diagonales; mar
   nominal y aguaVisual separadas. No certificar agua dinámica/volumen.
4. Productor con plano y semiespacios racionales; consumidor con
   Moller–Trumbore racional y clip2D para coplanaridad, independiente.
   Enmienda previa a implementar: usar dos algoritmos exactos evita convertir
   el redondeo de un contacto en epsilon de visibilidad. Identidades, dominio y contactos
   completos. Fronteras/coplananidad/cara degenerada potencial no se descartan
   por epsilon. La cara destino sólo se exime en su endpoint: un solape abierto
   de la propia cara también bloquea. Ojo dentro de caja conservadora de un
   modelo sólido => INCONCLUSO, sin asumir que una ausencia de cruce prueba
   que el ojo está fuera de un volumen.
5. Un testigo exige segmento libre en las cuatro hipótesis, con endpoint
   estrictamente por encima del terreno y sin aguaVisual encima. Registrar
   todos los intentos fijos, incluso bloqueados, sin buscar otra posición
   después de conocer el resultado. Figura de perfiles/rayos y bloqueadores.
6. Positivos/negativos: pared vertical fuera del eje, oclusor detrás del
   destino, oclusor más allá del ojo, oblicuo, borde, coplanar, cara propia
   en endpoint y solape, quads no planos, diagonal de terreno alternativa,
   punto bajo terreno/agua, omisión de candidato/cap, NaN/ID/SHA.

Salida: por cap `CONSERVATIVE_SOURCE_LATERAL_WITNESS` si existe al menos uno
de sus ocho rayos que cumple en cuatro marcos, o `BLOCKED_OR_INCONCLUSIVE`.
No extrapolar un punto a toda el área ni aceptar Q11/rechazos humanos.
Si no hay testigo, conservar el motivo y seguir el discriminador específico;
no materializar un ajuste basándose sólo en cobertura vertical.

Presupuesto previo:900s iniciales agregados,300s/fase,1GiBRSS,512MiBproducto;
una revisión Claude180s e integración240s. Un producto; consumidor puede
recuperar evidencia guardada dentro del mismo presupuesto. No repetir
productores consumidos, despliegue, DayZ, cámara ni Computer Use.

## Recuperación estructural tras timeout [DESIGN, 12-11]

La integración inicial agotó240,126s:40testsPASS y dos marcos calculados,
sin recibo final. Se conserva INCONCLUSIVE; no se amplía ese presupuesto.
La rama escalar de `placed_all` recorre todas las caras de61instancias para
reconstruir un pool completo aunque los controles nuevos sólo consumen agua.
Se sustituye para estos controles por `review_water_pool`: transforma arrays,
comprueba TODOS los vértices reales contra bounds, pero triangula sólo agua
Visual. Los predicados laterales del producto/consumidor original no se repiten.
Contrapruebas: transformación analítica cuatro marcos; mutante de bounds en
cara sólida y Roadway; quad de agua conserva ambas diagonales; pool vacío.
Se verifica el backup suplementario ya escrito, sin duplicarlo, y cada marco
guarda su resultado antes del siguiente. Una sola recuperación180s total,
1GiBRSS/512MiBproducto; éxito exige42tests,128controles y figura. Fallo =>
se conserva la unidad inconclusa y se continúa con la sonda nativa de alturas.
La revisión Claude ya realizada gobierna los hallazgos; sin segunda ronda.

## Rayos laterales y alturas nativas, 12-11-2026

CAP_LATERAL_REVIEW_INTEGRATED, consumidor11004cc2:32rayos/128casos/61instancias.
Kit118 conserva5y6testigos en4marcos, con margenSOURCE8,3/1,2mm frente a ambas
diagonales; cont65 era inconcluso por diagonal alternativa.42tests/Claude
integrado. Timeout240,126s conservado; recuperación estructural19,719/180s.

NATIVE_TERRAIN_SAMPLE_FAMILY_VERIFIED, consumidora464c625:933puntos/140celdas,
dos pasadas. NW_SE único global, máximo0,137221mm;197esquinas0,000954mm.
118celdas únicas,22ambiguas conservadas. NE_SW hasta1,506167m;bilineal0,753084m.
17tests/Claude integrado;33procesos por unidad retirados. Run37b72679 cerrado
ordenadamente/release/selfnone. Sólo servidor; ceroCUA. Espera substring agotó
60s; captura completa parseada antes/después del cierre, sin repetir motor.

Siguiente plans/baltic-cap-terrain-binding-20261112.md: consumir128casos
guardados con las familias compatibles por celda, sin descartar22ambiguas ni
los4marcosVisual. Todavía sin otro ajuste ni despliegue del candidato3fdd6297.
La medición SurfaceY no acredita toda la función/render. Q03/Q05/Q08/Q11,
accesos/física/nueve rechazos/C1 siguen abiertos. Sin run/lease/cola propios.
