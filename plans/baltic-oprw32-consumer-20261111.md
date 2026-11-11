# Baltic: consumidor de la pareja OPRW32 guardada

Consumidor posterior: Q04, contraste de las cuatro hipótesis de pivote en el
motor; después escena y contactos Q03/Q05. Continúa el plan completo, sin
promover esta unidad a reparación o aceptación global. Codex ejecutor/integrador
por petición viva; Claude independiente para la adversarial ya autorizada.

## Descubrimiento comprobado antes de implementar

Fuente C1B sellada y pareja nativa del commit8f49c769. Control SHA71c07ce5,
candidato SHAde21209a; ambos ligados en world-native-pair.json. No otro build.

- [EXACT] Cabecera OPRW32 con prefijo17bytes conocido y dimensiones desde17.
  Los árboles empiezan en37. La representación de16ramas y hojas4B está leída
  en IntelPackage/core/quadtree.go:55-64,108-123; no se adopta su parser v27.
- [EXACT] Tras geografía, sonido,734montañas y materiales, el control tiene
  u32longitud1805472 en234606, seguido de LZO. Termina en594497 y produce ENFI
  v1 de2048x2048. El intento anterior desde234606 sin saltar longitud fallaba.
  No atribuir semántica visual al payload ENFI.
- [EXACT] LZO siguiente,594497..14737291, produce16777216B de alturas:
  SHA75da155b9fa34ba484a9e1bc35634d634ad58dd670c1a8f7eaaecacd0c85ebb9,
  idéntico a los4194304float32 fuente. No diferencias ni tolerancia añadida.
- [EXACT] Árbol de materiales decodificado a256x256: igualdad de todos los
  índicesuint16 fuente, rango1..4775; no sumar1. Tabla4776 incluye entrada vacía.
- [EXACT] Cola completa:0/3modelos,0entidades; árboles y tamaños, persistent y
  subdiv LZO, máximoID, Roadnet, objetos64B y map-info. Candidato:192B de objetos,
  120B de map-info tipo32 y EOF exacto. La localización no usa poses esperadas.
- [EXACT] Roadnet:65536celdas; tres filas con u16conexiones,3float por posición,
  bytes de tipo, dosu32, nombreNUL y12float de matriz. Recorrido exacto262514B.
  El primeru32 no equivale siempre al ID fuente:19394564/36171781/52948998.
  Se conserva opaco, sin inventar conversión. Sus matrices/nombres sí identifican
  unívocamente las tres instancias. Y de conexiones está cerca del terreno,
  mientras las matrices conservan Y200: no confundir ambos dominios.

Definiciones locales leídas: tools/terrain/wrp0wzd.py:17-51 y
tools/road_texture_inputs/lzo_reader.py:2-104. El nuevo lector LZO devuelve bytes
consumidos por prefijo, manteniendo límites de entrada/salida y fin de bloque;
el lector PAA sellado no se modifica. Fuente primaria RoadLink:
https://github.com/habitualdev/IntelPackage/blob/main/armaformats/wrp/roadlink.go
líneas17-36; el campo adicional se comprobó en bytes actuales, no en ese parser.

## Implementación y puertas

[DESIGN] Módulo nuevo de sólo lectura, sin CUA, herramientas nativas, instalaciones
ni edición de mapas. Cursor acotado, u32/tamaños/strings finitos, árboles con
profundidad/nodos limitados, descompresión acotada, tablas completas y EOF.
Contrato externo fija fuentes0WZD, compilados, recibo de pareja y0/3instancias.
Consumidor verifica pins antes/después y no publica PASS hasta terminar.

VERDE de esta unidad:

1. Dimensiones/celda, todos los float32 de alturas, todos los índices y nombres
   de materiales, e IDs/modelos/matrices completos coinciden con las fuentes.
2. Control vacío y candidato se recorren con el mismo parser, sin anclas de
   contenido esperado. Roadnet/map-info consumidos íntegros; IDs Roadnet opacos,
   nombres/matrices ligados de forma única. Índices y offsets dentro de tablas.
3. Positivos real0/3 y fixtures literales independientes; negativos cerrados:
   cabecera, truncamiento/extraEOF, LZO inválido/longitud, índice material/modelo,
   IDduplicado/omitido, pose movida, NaN, tamaño de objetos/map-info, offsets
   fuera de tabla y pin alterado. Un rechazo no se convierte en PASS parcial.
4. No tocar originales ni artefactos nativos; backup de anclas antes de actualizar
   estado. Fuente ejecutada congelada por SHA y resultado duradero en E:.

Presupuestos antes de ronda1: autoría/suite1200s; consumidor60s/2GiB, supervisor90s.
Una adversarial Claude180s, una ventana de integración360s para repros materiales.
Sin rondas para forma con producto verde. Timeout/fallo se conserva; no repetir
compilaciones ni ensanchar un intento consumido. Si el formato no se acredita,
se detiene esa aceptación y se cambia de discriminador con evidencia.

Límites explícitos: valida la conservación de datos del piloto compilado, no
las cuatro interpretaciones del pivote, colisión, conducción, shader/ENFI visual,
calibración del agua, ni la calidad del mapa. Esos criterios siguen en el plan.
