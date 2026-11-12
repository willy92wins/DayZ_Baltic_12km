# Q03: composición instanciada consultable

Consumidor: exposición/perfiles Q03 y candidatos de contacto Q05. Plan global
original: quality-council-procedural-map-20261029.md:41-45. Codex ejecutor.

## Anclas [EXACT]

Geometría actual de687a8c11:88raíces+6proxies; poses e17083ad:2578398/5509,
referente17818exacto. Manifiestos/consumidores fijados por SHA. Q03B6 histórico
aa8d3ace483967ac5dec430f6a0e6e99cc7fed27196b16ac480040433454b060
vincula214fuentes, incluido catálogo, secciones, superficie seleccionada y201NPZ.
5220estanques conservan171630caras Visual, cada ordinal completo, cero proxies;
comprobado sobre meta/LOD, no inferido por nombres o cuentas globales.

Original tools/quality/pilot_visible_surface_ev112.py:100-122 aplica la matriz
compilada a cada cara ODOL; :124-137 compara con MLOD+origen. Las201piezas
guardadas ya están en mundo (185744bed+4760water; unknown0), sin orientar de nuevo
según MLOD. No volver a aplicarles la matriz. IDs/secciones de cada cara están
en *_source_ids; unión debe cubrir todo el Visual y todo el Roadway respectivo.
El terreno heights-view ya consumido es SOURCE,2048²float32/6m,sha16873c39.
Orientación norte y diagonal SOURCE siguen siendo supuestos, no prueba nativa.

## Producto [DESIGN]

Un índice de escena instanciada enlaza los5509modelos y todas las2578398poses:
88vanilla actuales locales,5220estanques históricos locales,201pilotos históricos
en mundo;6hijos proxy explícitos. Conserva referencias completas a caras Visual
y Roadway y a materiales guardados; no duplica miles de millones de caras.
Fuente/época y marco figuran por modelo, nunca se hereda aceptación histórica.

Índice de cajas conservadoras para consultar candidatos Visual/Roadway. Todas
las caras siguen con su precisión original. Sólo las cajas se redondean hacia
fuera a metros enteros. No sirven para medir separaciones, exposición o anchura.
Permiten incluir una pieza cuyo origen queda fuera de la consulta.

Cuatro hipótesis locales: filas/columnas y sin/con bounding_center. Proxies igual,
unión conservadora. Los pilotos ya mundiales conservan su referencia autoral.
Coeficientes float32 se encierran en intervalos enteros Q=2^24; productos/sumas
int64 exactos y divisiones piso/techo. Caps explícitos evitan overflow: coordenada
local/centro<=100000m,coeficientes<=16,traslación<=1e6m. Medido en poses actuales:
máximo coeficiente1.575163,posición12289.980469m. No certificar hipótesis como motor.

Productor por bloques; consumidor con algoritmo de extremos distinto, todas las
cajas y un oráculo Fraction en fixtures. Guardar consultas contextuales de los
pilotos Q05 por IDs exactos, con TODOS los candidatos; no fijar anchura de vía
ni identificar un defecto humano por la posición del personaje.

Agua nativa: vínculo no resuelto, explícito; el índice incluye agua de modelos.
Sombras, alfa, viento, LOD distante, posiciones nativas de otros modelos y
oclusiones quedan sin aceptar. Q03 global no se cierra por construir el índice.

## VERDE y parada

VERDE SCENE_SOURCE_INDEX_VERIFIED:5509modelos,2578398instancias,201mundiales,
171630caras Visual de estanques completas, todas las caras de pilotos, cierre
proxy, consumidor de todas las cajas y consultas utilizables desde archivo.
Negativos: cara/modelo omitido, ID repetido, proxy faltante/cíclico/omitido,
traslación/rotación/caja cambiadas, doble transformación del piloto, vértice
lateral fuera del eje, redondeo negativo, overflow/cap, pin cambiado.

Backup de fuentes antiguas seleccionadas antes de derivar; datos nuevos ya
congelados se enlazan por SHA sin modificarlos. Backup/fuentes rehasheados.
Salida nueva E:/DayZ-Baltic-Build/baltic-resume-20261111/scene-composition-20261112.
Autoría/primera validación<=1800s; cada proceso<=300s,1GiB RSS muestreada, salida
<=256MiB sin backups; <=384fuentes (326previstas). Una adversarial Claude<=180s; una integración
<=300s por repro material. No nuevas rondas de forma. Cero juego/build/CUA.

## Resultado 12-11

SCENE_SOURCE_INDEX_VERIFIED, product-r1:2578398instancias/5509modelos+6hijos,
324entradas efectivas y201pilotos mundiales. Consultas49/71/76:710/63/1070;
87/5/134orígenes externos conservados.8tests y Claude SOUND-with-fixes integrado.
R0 intacto. Índice de objetos estáticos; Roadnet generado no forma parte de esa
tabla. Sin contacto/exposición/marco nativo aceptados ni mapa reparado.
Detalles y adjudicación: reviews/baltic-scene-composition-20261112/adjudication.md.
Productor186.485s y consumidor190.593s; cada fase dentro de300s y1GiB, retirada.
Integración total378.578s excede300s: el driver no imponía el plazo agregado.
No repetir para maquillar el presupuesto. Siguiente unidad debe imponer ambos.
