# Edición de las casas de Sakhal en Baltic

La versión jugable es `Baltic-Casas.zip`. La carpeta de edición contiene el material de desarrollo y los controles nativos. Se carga únicamente el mod de la versión jugable.

## Continuar el trabajo

1. Abrir `fuente.json` y comprobar con `sha256.json` los archivos de la capa `casas/`. Partir de `casas/mundo/baltic_trial.wrp` y de `casas/config/config.cpp`. El binario de esta configuración está en `casas/config/config.bin`.
2. Consultar `casas/registro_casas.json` y `casas/Baltic-Hitos.json`. El objeto 19401555 de Ust-Luga utiliza `Land_House_1W02_Blue`. El objeto 19401540 de Begunitsy utiliza `Land_House_1W04_Yellow`. Ambos conservan identificación, índice de objeto, posición, escala y orientación. Las rutas oficiales y sus huellas figuran en el registro. Se declara `DZ_Structures_Sakhal` y cada instalación resuelve sus propios modelos.
3. Usar `casas/accesos.json` para los recorridos sobre terreno y superficie pisable y `casas/camaras.json` para los puntos de vista. Los pares del control de compilación con 8.047 objetos están en `casas/controles/`. Son recortes para cotejo local. El mundo completo tiene 2.586.501 objetos.
4. Si cambia un modelo, repetir las comprobaciones con los datos del juego de la versión de destino. Comprobar el giro de las seis puertas de paso, los muebles y las entradas desde la calle. Las dos hojas de estufa se excluyen del recorrido a pie.
5. Conservar la red de 2.792 vías, las superficies y la malla heredada. Generar la malla de navegación cuando se cierre la geometría del mapa. La economía y los puntos de botín de una misión de producción requieren su propia revisión.

## Recuperar la versión anterior

El índice de la entrega anterior está en `control/addab026/fuente.json`. Se mantienen los recursos y registros de las capas precedentes. Para volver a jugarla se restaura en ambos extremos el paquete íntegro `Baltic-Entornos.zip` con SHA-256 `addab0264b1cef5c8d7f22deb13b8ca63a1820269ce12512e855c61b00f5dda6`. Evitar cargar las dos versiones juntas.

Las fuentes externas de Blender se mantienen en la ubicación indicada en `fuentes_blender_heredadas` del manifiesto de entrega. Las dos viviendas no necesitan duplicados de esos archivos.
