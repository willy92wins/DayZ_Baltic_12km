# Q03/Q11: perímetro completo de kit118 y comprobación geométrica lateral

Codex ejecutor/integrador; continuación del plan global aprobado. No repetir
Q03C2R1 ni atribuir las fotografías humanas por posición del personaje.

## Descubrimiento y criterio

Escena fijada por SHA12dc20c2, poses completas y geometría ya consumidas.
kit118_0000: modelo3579, ID19394363, 1520 caras triangulares de lecho; 116
aristas exteriores exactas y2222interiores, ninguna de multiplicidad>2 ni
proyección vertical. CAP_START608caras/BODY912. Visual y Roadway del lecho
son byteidénticos en sus arrays; agua Visual/Roadway difiere y se conserva
separada. source_category está ligada por bed_source_face a bed_source_ids.
Fuente definida en scene_composition/sources.py:124–139; pilotos ya mundiales.

La consulta conservadora del bbox completo del lecho más2m para observadores
diagnósticos da30instancias, sin proxies: tres pilotos, tres ponds y vegetación.
No es una huella vial ni un radio de acceso. Incluye orígenes exteriores; se
recalcula desde el índice completo. Los modelos contienen quads: no elegir una
diagonal como si estuviera acreditada por el motor.

## Trabajo [DESIGN]

1. Consumir las116aristas del lecho completo por identidad geométrica3D; guardar
   cara/ordinal/categoría, extremos y longitud. No soldar puntos próximos.
2. Partir cada arista por celdas y diagonal del terreno SOURCE y por todas las
   caras de agua y otros lechos del entorno que la intersecten en planta.
   Guardar perfiles completos B−H y todas las superficies por separado; evitar
   que un máximo escalar se convierta en prueba de volumen. Detectar continuidad
   con otro lecho por coincidencia planar del tramo, no por cercanía.
3. Para cada arista con punto medio de tramo sobre terreno, seleccionar el de
   mayor B−H, desplazarlo5% hacia el centro de su cara y comprobar un segmento
   lateral de2m, elevado0,5m. El consumidor exige que ninguna arista con extremo
   positivo quede sin punto seleccionado; no acredita todos los subintervalos
   positivos ni exposición continua. El agua se comprueba después, no se da por
   ausente al seleccionar. No sustituye una cámara ni exposición humana.
   Consultar TODAS las caras Visual de las30instancias, terreno y agua nominal,
   bajo las cuatro hipótesis locales. Pilotos sin segunda transformación.
   Excluir sólo la propia cara receptora. Alfa/viento/materiales no acreditados:
   tratar toda cara como potencialmente opaca ofrece un ensayo conservador.
   Para quads, usar su envolvente convexa3D como posible bloqueador; mantener
   degenerados como inconclusos, nunca descartarlos para obtener segmento libre.
4. Consumidor independiente: Fraction para perfiles y pruebas segmento/simplex;
   recorrido propio de aristas/celdas/candidatos. Validar denominadores por IDs,
   no sólo recuentos. El origen de cada segmento debe estar sobre terreno y fuera
   de las cajas de los modelos potencialmente sólidos para reclamar testigo libre.
   Si no se cumple, conservar INCONCLUSO; no mover automáticamente observadores.

PASS de unidad significa perímetro/perfiles y testigos SOURCE verificados. No
prueba volumen de agua nativa, marco global, alfa, winding/render real, conducción,
colisión o Q03 global. Mantener9humanos/C1 abiertos. Sólo después de medir se
concreta la transición lecho-terreno; no editar un borde que continúa en otro
lecho ni recortar agua/receptores para hacer pasar una prueba.

## Validación y parada

Positivos/negativos: cap lateral fuera del eje, pieza oclusora con origen fuera
del área, triángulo coplanario, segmento dentro de tetraedro, quad no planar,
arista/instancia omitida o duplicada, doble pose del piloto, cambio de categoría,
agua Visual/Roadway distinta, NaN y perfil cambiado. Las pruebas de exposición
no se reducen a muestreo del eje ni se promocionan desde igualdad de conteos.

Antes de corrida1: presupuesto agregado1200s; por fase600s, RSS1GiB, salidas
derivadas<=64MiB y<=128entradas. Backup SHA de entradas seleccionadas antes de
derivar; índices/poses ya congelados pueden reutilizar sus backups verificados
sin duplicarlos. Una adversarialClaude<=180s; integración<=300s agregados.
DEBUG_PROCESS, salidas exclusivas y retiro observado; no ampliar intentos
consumidos. Cero CUA/juego/PBO/WRP. El run ajeno actual no bloquea este trabajo.

## Integración de la adversarial

Claude SOUND-with-fixes en66,406s. Se conserva el productoR0 y su recibo;
el consumidorR1 separa cobertura coincidente en otro lecho, junta de aristas
exactas con interiores opuestos y posibles bordes exteriores. Una junta libre
no autoriza rebajar el borde. Cobertura completa requiere unión exacta [0,1]
por vecino/capa; merge y barrido por intervalos deben coincidir.

El índice se apoya en la unidad consumida SCENE_SOURCE_INDEX_VERIFIED,
recibo308f8779 y escena12dc20c2. build.py:54–56 y consume.py:65–70 de
tools/scene_composition acreditan las2.578.398filas. bounds.py:38–44 une las
cuatro hipótesis con redondeo entero exterior; incluye proxies en prototipos.
No se relanza esa unidad. Además se exige que cada vértice de los30candidatos
en los cuatro marcos quede dentro de su caja guardada.

Se contrastan independientemente los perfiles de TODO el segmento contra
terreno y agua nominal, y el agua Visual en el receptor. Inspect y AABB/SAT
siguen compartidos; convención de matrices y mar nominal0,75 son supuestos
SOURCE. La caja del origen engloba todo el modelo, incluso concavidades.
Separación numérica SAT>1e-8m, bajo caps local1024m/centro128m/matriz2/
traslación20000m; no es tolerancia física. Las pruebas incluyen inspect,
verify, origen exterior, todos sus bloqueos, transformaciones calculadas a
mano, doble pose, continuidad parcial/duplicada y lado interior del vecino.


## Perímetro y juntas de kit118 verificados, 12-11-2026

BED_BOUNDARY_AND_SOURCE_SEGMENTS_VERIFIED: 116aristas completas,30instancias,
39segmentos diagnósticos y cuatro hipótesis. Siete libres son juntas exactas
con kit118_0012/19394364, Visual y Roadway, interiores a lados opuestos;
cero testigos libres de borde exterior. No rebajar esas juntas. 38/39aristas
positivas continúan en otro lecho. La restante608:0 tiene máximo B−H0,044271m;
segmento sin caras bloqueadoras, pero origen dentro de AABB propia: INCONCLUSO.
No es evidencia de ausencia de exposición ni aceptación de defectos humanos.
19tests PASS y Claude SOUND-with-fixes integrado. R0 34,813/1200s;
integración38,046/300s; RSS434.233.344B,18procesos observados y retirados.
27entradas fijadas y backups SHA, fuente intacta. Producto d924d7ff;
bed-boundary-20261112/product-r0/consumed-r1.json. Figura views-r2 inspeccionada.
Plan: plans/baltic-bed-boundary-20261112.md. Siguiente discriminador: origen
del segmento608:0 frente a envolvente geométrica conservadora más ajustada,
sin moverlo ni relanzar los perfiles. Q03/Q05 y Q08 efectivo global abiertos.
Sonda28puentes pendiente por el mismo run ajeno; nueve humanos/C1 abiertos.
CeroCUA/push/cambios de mapa, sin procesos/lease/cola propios.
