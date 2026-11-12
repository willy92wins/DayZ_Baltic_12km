# Q03/Q11: vincular los rayos guardados al terreno medido

Petición viva: completar Baltic; Codex ejecutor. Continúa productos laterales
db2aef11/f5213982, controles11004cc2 y medición nativaa464c625. Un análisis de
evidencia guardada: no regenerar geometría, despliegue, cámara ni captura.

Diseño [DESIGN], antes de implementar:

1. Fijar los cuatro recibos y sus contratos/código/inputs porSHA. Verificar
   backup antes de escribir el derivado. Dominio128casos/32rayos inalterado.
2. Conservar los4marcosVisual. Por celda, excluir la diagonal alternativa
   sólo cuando el recibo nativo la haya rechazado:118celdas NW_SE única;
   en22celdas ambiguas conservar ambas diagonales como envolvente conservadora.
   No trasladar una única familia global a las celdas localmente ambiguas.
3. Recalcular la altura SOURCE del target racional para esa celda y familia;
   el dato SurfaceY del target redondeado no sustituye su plano. Usar fuenteH
   fijada, terreno continuo y las identidades de impactos guardadas. Exigir
   censo de todas las celdas de los rayos incluido en el nativo y claves válidas.
4. Evaluar explícitamente todos los bloqueos originales (Visual/agua/mar,
   ojo en caja, cara propia, lado del plano). Un rayo previamente bloqueado
   sólo puede pasar si sus únicos motivos descartados son terreno alternativo
   ahora incompatible y/o el target bajo esa alternativa. Guardar razones,
   impactos conservados/descartados y cualquier promoción, por caso y por cap.
5. Tests analíticos y mutantes: celda ambigua no descartada; hitNW_SE persiste;
   hitNE_SW rechazado sólo en celda única; celda/clave/caso omitido o duplicado;
   destino bajoH/agua, reverso y ojo en caja; independencia respecto a cualquier
   resultado de render. Consumidor recomputa dominio/alturas/decisiones desde
   los recibos previos, sin confiar en la etiqueta producida.
6. Una revisión Claude180s; integrar sólo hallazgos materiales. Resultado
   condicional al modelo de terreno compatible con las muestras, nunca prueba
   de visibilidad nativa. Mantener las limitaciones de las22celdas ambiguas.

Presupuesto:180s total de tests/productor/consumidor,60s/fase,1GiBRSS,
256MiBevidencia; revisión180s e integración120s. Un derivado, recuperación
desde evidencia si falla dentro del presupuesto. Sin repetir unidades previas.
Salida por cap: testigos laterales SOURCE condicionados o motivo inconcluso.
Q11 completo aún exige integrar el remate, juntas/pintura/agua y render/física.
