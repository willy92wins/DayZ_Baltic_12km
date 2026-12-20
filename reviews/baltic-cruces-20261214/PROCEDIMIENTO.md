# Baltic · Reconstrucción de Cruces

## Material y entrada

El punto de partida es Baltic-Pasos.zip, SHA-256 ae7f97461d8758e7b58ff239adf9ac0ba07bcf52210cabda82b762979050eba7, junto a su manifiesto en outputs. La copia de viales y ferrocarril de este equipo sigue siendo necesaria para compilar. El informe y el atlas son independientes de esa copia. El material final de autor está en modelos/mlod, modelos/odol y evidencia/cambios.npz. La carpeta evidencia/finales contiene las dos listas de triángulos de grava y la asociación de cada fichero con su identificador.

El proyecto está en la rama codex/baltic-q11-body-20261116. Las rutas de entorno figuran en fuentes/local.cmd.txt como registro, con la ruta temporal de esta fase ya retirada. Usar una caja nueva vacía en E, precrear A, U y P, sustituir T en la copia del lanzador y usar las fuentes de este informe en P. Conservar los tres informes anteriores indicados en el lanzador y sus dependencias locales. El directorio base de las fuentes contiene una copia de las versiones utilizadas de fuente.py, datos.py, soporte.py, construir.py y leer_definitivo.py.

## Secuencia de reconstrucción

1. Ejecutar basezip.py en la caja nueva. Comprueba el ZIP padre y las tres firmas, reconstruye los archivos de origen y obtiene las colocaciones del WRP. Ejecutar geometria.py y casos.py en ese orden para reconstruir las ventanas y los límites.
2. Ejecutar reponer.py. Comprueba los valores originales de cada nodo antes de aplicar el delta, la firma de las alturas finales y los modelos del padre. Restaura los dos modelos de entrega y los dos cuerpos de agua previos a Baltic-Pasos que sirven para medir las uniones. Los archivos con el sufijo base del recorrido corresponden a la comprobación previa a la agrupación de la colisión.
3. Ejecutar mundo.py build. Usa el constructor del proyecto y las referencias de viales. El paso de sellado conserva el catálogo, las clases y los tramos. La lectura definitiva se hace sobre obra02/certified.wrp. Comparar contra el padre con control.py. El WRP de autor de la cadena histórica procede de 6843f5e2. Las diferencias declaradas en este informe se calculan contra 80950d3f.
4. Ejecutar acabar.py, piedras.py e hilo.py para comprobar el apoyo y el agua a partir de las piezas finales. A continuación ejecutar paquete.py y lectura.py para producir un ZIP privado en obra02/previa y volver a leer sus tres PBO. La fecha interna del ZIP puede cambiar al recomprimirlo. Contrastar las firmas del contenido.
5. Para reconstruir el atlas ejecutar vistas.py y desde Node ejecutar comprobar.cjs y lamina.cjs con Playwright y Chrome sin interfaz. El recorrido del Suyda solo se dibuja en la mitad actual de la vista. Los colores son convencionales. No interviene el cliente de DayZ.

## Fuentes de las decisiones

- geometria.py, líneas 14 a 78 y 128 a 183. Superposición de triángulos de suelo, grava y agua, por separado en contacto y vista. La diagonal de cada celda responde a la interpolación de suelo del proyecto.
- margen.py, líneas 9 a 80, modelar.py, líneas 13 a 97 y agrupar.py, líneas 5 a 64. Desvío a la cota del Zhelcha, tablero, estribos y agrupación convexa. Los pasos de autoría probaron dos variantes de la pieza del tren. La del Zhelcha viene de tramos02 y la del tren de tramos03. El fichero finales/models.json manda sobre los datos históricos de las compilaciones parciales.
- recodos.py y escoger.py, líneas 3 a 74. Búsqueda local de curvas y conservación del paso. El delta final evita depender de las variantes intermedias de exploración. Los registros codo.log y codo2.log corresponden a grava descartada y quedan fuera de los modelos.
- curvas.py, líneas 25 a 48, revisar.py, líneas 58 a 124 y lectura.py, desde la línea 4. Medida del contorno, erosión del paso compartido y prueba de solape de los dos extremos. En Lemovzha y Saba se hace la comparación contra los dos cuerpos separados del estudio anterior. En Suyda y Zhelcha se compara con el último padre.
- hilo.py, líneas 3 a 89. El muestreo local propone un recorrido. La prueba calcula los intervalos cubiertos por cada triángulo con coordenadas baricéntricas sobre cada segmento continuo. En cada intervalo se comprueban los dos extremos contra el fondo y el techo de colisión. Se excluye toda la proyección de la roca, incluso las partes sumergidas. El control de huecos usa una tolerancia de 10⁻⁸ m.
- paquete.py, líneas 9 a 88. Escritura directa al ZIP, lectura de cabeceras, contenido conservado, pie SHA-1, firma de cada PBO, WRP y malla. El registro de compilación del mundo se conserva filtrado por los dos nombres modificados. Los registros de los modelos y los resultados de la reconstrucción quedan en evidencia.

## Reversión

La variante es privada y está separada del ZIP anterior. Para volver al terreno anterior seleccionar Baltic-Pasos.zip y sus tres PBO juntos. No mezclar los PBO de ambas versiones. No se ha modificado ninguna instalación del juego. La carpeta provisional de compilación contiene uniones hacia los recursos originales, por lo que se desvinculan las uniones antes de retirar ficheros temporales.
