# Baltic · Nueve edificios y dos piezas de exterior

Se trabaja sobre los once encargos nuevos de Localidades, base 4fed30f7. El usuario sigue preparando los tres edificios de Gátchina, Luga y Nóvgorod. San Petersburgo y su metro se diseñarán juntos posteriormente. La navegación de IA se generará al final del mapa.

## Distribución y colocación prevista

Cada referencia tiene un único autor Astra. Se reparten por turnos de hasta tres autores simultáneos. Antes de construir, cada autor prepara y estudia una lámina de varias vistas originales. El origen de la planta terminada, su orientación y los dos pasos de la plantilla prevalecen sobre cualquier discrepancia de la ilustración.

|Código|Localidad|Encargo|Planta máxima en m|Origen X / Y / Z en m|Giro|Pasos en m|
|---|---|---|---|---|---|---|
|TO01|Tosno|Dispensario del ferrocarril|19 × 12|10157 / 3.84 / 7878|36°|2.10 y 1.80|
|KR01|Kronstadt|Estación de salvamento marítimo|16 × 10|7021 / 2.77 / 10511|9°|2.20 y 1.75|
|PE01|Peterhof|Invernadero de los jardines|23 × 11|7332 / 2.65 / 9624|3°|2.40 y 2.30|
|SL01|Slantsy|Baños y vestuario de la mina|20 × 12|2192 / 3.2 / 5278|194°|2.50 y 2.00|
|SI01|Sillamäe|Café acristalado del paseo|17.4 × 10.6|1226 / 2 / 6967|183°|2.20 y 1.55|
|PU01|Pushkin|Liceo de las afueras|24 × 12|8867 / 2.49 / 8993|-6°|2.45 y 2.20|
|NI01|Nikolskoye|Horno de ladrillo y nave de secado|18 × 11|10150 / 2.29 / 8825|75°|2.45 y 2.30|
|VO01|Vólosovo|Cooperativa lechera|18.5 × 12|6052 / 23.28 / 7252|-83°|1.85 y 2.45|
|SO01|Sosnovy Bor|Baña comunal del pinar|18 × 11|5035 / 1.87 / 9913|14°|1.90 y 1.50|
|GR01|Cooperativa del este|Báscula de carros de grano|10 × 3.45|9540 / 3.17 / 8379.3|0°|3.20 y 3.20|
|AL01|Colmenar del sur|Colmenas con tejadillo|7.8 × 3.8|9524 / 4 / 1621|10°|1.30 y 1.30|

## Modelo y acabado

- Usar las plantillas Blender entregadas. Mantener guías y medidas en la edición y excluirlas del juego. Diseñar siluetas y proporciones reconocibles de lejos. Dedicar el detalle al alcance del jugador, sobre todo a los encuentros con el terreno, huecos, herrajes, equipamiento y desgaste por uso.
- Aprovechar materiales instalados del juego mediante sus rutas. Reservar la obra gráfica original para rótulos, detalles locales o acabados sin equivalente. No incluir archivos del juego ni material ajeno sin permiso.
- Separar detalle visible, colisión, sombra, suelo de paso y versiones lejanas. Conservar abiertas las dos entradas de los edificios. La báscula tiene un tablero central plano, transiciones al terreno y un solo indicador bajo. El colmenar mantiene un pasillo de tierra sin plataforma.

## Comprobaciones y entrega

1. Un paquete independiente por referencia con fuentes editables, lámina, cuatro renders comprobados, MLOD y PBO de desarrollo nativo. Verificar los bytes compilados de cada archivo, sus materiales, accesos, apoyos y el encaje según la plantilla.
2. Crear una versión de prueba separada del mapa con los once objetos. Comprobar la posición real de los modelos compilados, el apoyo, la continuidad de paso y la conservación del mundo anterior, sus edificios, río, carretera y malla. Conservar intacta la anterior entrega.
3. En el portátil y con aviso previo, revisar las vistas reales por solar y la rodadura de la báscula. Respetar turnos compartidos. Diferenciar revisión visual, medición de colisión, conducción y navegación. Si una vista falla, corregir y repetir sólo lo afectado.
4. Entregar galería, originales y documentos con los límites de lo verificado. Limpiar duplicados temporales propios tras releer las entregas. Publicar los cambios de fuente aptos para GitHub manteniendo la ascendencia existente.

La referencia de ejecución son los solares y las uniones del paquete de plantillas de Localidades. Los contactos se comprueban en el WRP de instalación. El posicionamiento sigue la matriz con compensación del centro de la geometría documentada en `baltic-cuatro-hitos-20261220/fuentes/formas20.py`, líneas 41 a 64. La pasada sectorial se basa en `sector20.py`, líneas 13 a 47 y 114 a 146, y en los pasos de conservación de `baltic-localidades-20261221/fuentes/fusion_n.py`, líneas 58 a 161.
