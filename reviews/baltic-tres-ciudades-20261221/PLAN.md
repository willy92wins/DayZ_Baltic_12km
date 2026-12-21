# Tres ciudades de Baltic · Plan de implantación
21 de diciembre de 2026 · Ejecución por Codex tras el Consejo de diseño

## Alcance e intención
Gátchina, Luga y Nóvgorod han de poder recorrerse antes de recibir sus edificios singulares. Se trabaja sobre el archivo 51735368, mundo a624b17c y edición b129da3c. No se toca San Petersburgo ni su metro. El encargo actual aplaza la malla hasta el cierre global. Se conserva la anterior y se señala su desfase. El juego solo se abre en el portátil, con aviso antes.

Se mantiene el encuadre y los elementos naturales, product-spec.md líneas 7–9 y 15–21. Prioridad al catálogo instalado y a una composición propia, líneas 12–14. El paso de población anterior muestra cómo colocar y documentar reservas, reviews/baltic-poblamiento-20261217/README.md líneas 12–32. Las tres propuestas y la conexión regional proceden de ca.URB y ca.RED, resueltas en fuentes/base_z.py y fuentes/area_z.py. Los elementos permanentes, vías y niveles proceden del mundo vigente, no del mapa de referencia.

## Council · dictamen y alcance de la consulta
COBERTURA de opinión. Manifiesto council/MESA-PATRONES.md, entrada común 35591061 y respuestas completas en council/patrones-*.md. Cuatro voces de base y DeepSeek local aparte. Opus y Grok informaron del modelo servido, Neon solo identificó el estado de éxito. Codex participa y resuelve con acceso a los datos del proyecto. Ninguna respuesta truncada ni bloque de disenso fuerte. La primera consulta con datos internos fue rechazada por la revisión automática y no se envió. El ejercicio que se consultó no contenía datos privados. El replanteo y las decisiones de medida son locales.

| Pregunta | Criterio compartido y discrepancia | Aplicación |
|---|---|---|
| A, villa con parque | Opus, Grok y Neon prefieren el borde norte. Parque atravesable también para Codex y la voz local. Difieren entre anillo, bulevar y peine. | Dejar el edificio en cabeza del paseo al norte del carrusel, en la horquilla ya abierta. El anillo lo forman dos senderos con sombra y salida por ambos brazos. |
| B, mercado | Las cuatro voces piden actividad exterior antes de levantar el edificio y separar el movimiento de carga del público. Hay propuestas de muelle y plataforma que exigirían obra fluvial. | Situar el mercado en alto al noroeste. Mantener el río libre, cargar por una calle trasera y acercarse a pie desde las casas. El puente y sus apoyos quedan como están. |
| C, oficios | Opus, Grok y Neon proponen rematar la plazuela en ángulo. Todos proponen un patio de trabajo. | Tomar la terraza occidental y girar las calles en torno al patio, con una salida al sendero y una conexión hacia el restaurador. La cresta conserva su perfil. |
| Densidad y espera | Hay gran dispersión en las cifras teóricas por hectárea. El material temporal no debe cerrar la puerta futura. | Más distancias y jardines en la villa, comercios en la cabecera de río, más frentes juntos en el casco. Una huella limpia y dos llegadas separadas por cada encargo. No anclar en la reserva elementos que haya que retirar. |

## Replanteo previsto
- **GA01, casa de servicios del parque.** Galería porticada hacia juegos y plaza, ladrillo claro y cubierta de chapa. Meta aproximada 22 × 13 m. Vivienda mixta, quiosco y servicios escalonados al sur. Dar continuidad al camino que conduce en dirección al tren.
- **LU01, mercado cubierto.** Nave de madera y cerchas con luz alta, meta 24 × 14 m. Puestos en el frente, oficios y carga a espaldas. El punto original se encuentra a seis metros del agua.
- **NO01, lonja de los canteros.** Edificio cívico de piedra, arcade transitable y patio de trabajo, meta 20 × 12 m. Frente a la plazuela y acceso de taller desde el callejón. El puerto del lago es otro destino.

Las dimensiones son de partida. Las fichas de entrega fijan el contrato real de cada modelo tras medir el suelo y los vuelos. Como orden de magnitud se buscan de 14 a 22 edificios principales nuevos por núcleo, con contrastes de uso y altura, sin forzar las pendientes. Se conservan las once casas previas con sus pasos, el carrusel y el banco de restauración. Se seleccionan referencias instaladas por geometría, accesos, apoyos y nivel. Calles locales sobre terreno con bordes gastados. Los árboles que estorben se recolocan cerca, conservando el ejemplar y evitando cambios de orilla. Mobiliario por uso, sin repetición regular.

## Verificación y entrega
1. Replantear sobre las superficies reales y el trazado existente. Descartar choques, solapes de hojas y entradas bloqueadas, pendientes en el umbral, solares que corten caminos y vegetación en el edificio. Conectar los accesos con las vías sin atravesar la reserva ni siquiera cuando esté vacía.
2. Contrastar el mundo resultante con el anterior. Se permiten nuevas instancias y traslados registrados, cambios de cobertura del suelo y sus recursos de edición correspondientes. Conservar cotas, agua, vías, configuración, anteriores modelos propios y malla. Si fallan las invariantes, detener la entrega y corregir.
3. Releer el paquete. Hacer una visita breve al portátil con fotografías a altura humana y algunas vistas de conjunto. Corregir fallos visibles y volver solo a puntos modificados si se requiere. La fotografía no acredita IA, economía, recorrido jugado completo ni rendimiento de servidor lleno. Si no hay cliente utilizable se indica por separado.
4. Entregar mapa, edición acumulativa, planos y fichas de modelado, fotos y relevo. Mantener el historial lineal y retirar solo los temporales de esta intervención.
