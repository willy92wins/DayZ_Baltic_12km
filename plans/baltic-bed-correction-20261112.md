# Q11: candidato aislado de continuidad del borde

Alcance aprobado Q11/Q18: escoger reparación tras medir cont65 y kit118.
Ambos perímetros completos están consumidos. Se implementa sólo el delta
de las 15 aristas exteriores B−H>0, sin aceptación de los defectos humanos.

## Descubrimiento [EXACT]

`continuous_stream_pilot_v31.py` del checkout original, SHA8b340a2a:
306/308 fija el borde en ground−0,03; 349–361 mezcla remates hacia esa cota;
329/363 cuantiza a 1/512 m; 125–146 crea prismas de espesor180/512;
369–384 escribe Visual, Geometry, Memory y Roadway. Es mecanismo leído,
no prueba de identidad del ejecutable histórico. La correspondencia actual
MLOD/NPZ/ODOL quedó verificada en pilot-visible-surface-extraction.

Diez aristas positivas tienen extremos bajo terreno y máximo al cruzar la
rejilla; cinco CAP_END cont65 tienen extremos elevados. Corregir sólo los
vértices usando H(vertex) repetiría el primer defecto. Siete juntas internas
del análisis inicial no son objetivos. Los sitios medidos no contienen otros
modelos de carretera/puente en su caja completa+2m; esto no verifica el pavimento
de terreno, agua física, accesos viales o huellas globales Q05.

## Implementación [DESIGN]

1. Fijar por SHA los dos productos/recibos, catálogo, 35 NPZ y sus 35 MLOD
   originales. Copia de respaldo verificada de todos los MLOD antes de generar.
2. Para cada arista con max(B−H)>0, bajar ambos extremos por
   ceil((max(B−H)+3/100)*512)/512. En un vértice compartido tomar el máximo
   de las demandas incidentes y aplicarlo a todas sus apariciones de bed.
   Así se conserva la junta geométrica, aunque pueda variar su extremo exterior.
   No bajar las juntas interiores completas. Sin modificar XZ, topología,
   terreno, agua, poses, materiales, UV, componentes, masa o configuración.
3. Parche binario limitado: Y de bed Visual/Roadway y pares top/bottom de
   sus prismas; normales de las caras afectadas y sus vértices compartidos;
   Memory bbox sólo si cambia el extremo correspondiente. Conservar todos los
   demás bytes, incluidos tags desconocidos. Mantener origin para futuro build;
   NO reutilizar a ciegas centro compilado/WRP si la caja cambia.
4. Consumidor separado con py3d47bf1432 para los MLOD cambiados. Comparar todos
   sus puntos contra geometría esperada derivada del NPZ, agua intacta, prismas
   cerrados de igual espesor/volumen orientado, normals y complemento binario.
   Reenumerar los 1022 bordes y 1254 juntas de los 35 modelos y recalcular los
   perfiles contra terreno mediante caminante baricéntrico congelado distinto.
   Todas las aristas exteriores B−H<=0; las 15 objetivo <=−0,03 exactamente.
5. Tests positivos y negativos: valle entre extremos, remate elevado,
   vecino compartido, fuente/agua/UV mutados, sólo Visual sin Roadway/Geometry,
   normal incorrecta, borde omitido y cambio remoto. Un adversarial Claude.

PASS local: candidato MLOD fuente completo y delta auditado; no paquete
desplegado, render, agua física, exposición de área completa o mapa aceptado.
Q11/caps contra carretera global siguen abiertos. Un hallazgo fuera de este
delta se documenta sin rediseño silencioso ni nueva infraestructura general.

Presupuesto antes de corrida1: 1200 s agregados iniciales, 600 s/fase,
1 GiB RSS; producto+backup <=1 GiB, <=35 MLOD, <=4 LOD/modelo. Una revisión
180 s; integración600 s agregados. DEBUG_PROCESS e imágenes/argv fijados;
no relanzar productos consumidos ni ampliar presupuesto. CeroCUA/juego/build.

Preflight: helper de skill no ejecutable por literal `C:\Users` inválido en
línea213. Comprobación equivalente manual fuera del sandbox: P: montado,
AddonBuilder/vanilla/DayZDiag presentes; Mods junction a !Workshop correcto.
No se cambia la skill ni la instalación. Referencia py3d: Point1799–1805,
Face1860–1881, LOD2752–2815, P3D3007–3022; consumidor no usa save/validate
como prueba de geometría ni pretende verificación vanilla/in-game.


## Candidato Q11 de bordes corregido, 12-11-2026

BED_BOUNDARY_CORRECTION_MLOD_VERIFIED:26vértices/8MLOD aislados; descenso
máximo0,150390625m.15aristas objetivo<=−0,03m y1022exteriores<=0;1254juntas
conservan continuidad. MáximoB−H cont65−0,003068098m/kit118−0,000540105m.
Visual/Roadway/63prismas consistentes,espesor/volumen orientado conservado;
1746normales originales reproducidas exactas enfloat32.0contactos posicionales
no-bed o unionesT en35pilotos;no es prueba mundial de costuras/agua física.
Memorybbox de8modelos intacta. Agua,terreno,XZ,UV,materiales,tags/masa intactos.
17tests/Claude SOUND-with-fixes integrado. R0 46,390/1200s; integración53,688/600s.
RSS379314176B,21procesos retirados.35MLOD495255565B respaldados previamente;
78entradas:75copias,3referencias congeladas. R1detectó cambio de test activo;
R2sólo-tests estable, kernels de consumidores exactos; no repetir productos.
Producto72b0e642,consumed-r1 a60e0e8c. Figura inspeccionada. Evidencia:
bed-correction-20261112;plan plans/baltic-bed-correction-20261112.md.
Falta paridad compilada/centro-pose,exposición completa/caps contra carretera,
Q05huellas/accesos,Q08efectivo y pruebas nativas. Sin despliegue/aceptación
humana;9rechazos/C1 abiertos. DayZ sigue ocupado por run ajeno6672d217.
CeroCUA/push/run/lease/cola propios;fuentes intactas.
