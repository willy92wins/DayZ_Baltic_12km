# Baltic · Casas de Ust-Luga y Begunitsy

Se sustituyeron dos viviendas por referencias oficiales de Sakhal. Se conserva el resto del barrio, incluidos sus caminos, arbolado, cercas y mobiliario exterior.

| Lugar | Referencia | Objeto | Cruces a pie | Distancia en servidor |
| --- | --- | ---: | ---: | ---: |
| Ust-Luga | `Land_House_1W02_Blue` | 19401555 | 5 | 24,94 m |
| Begunitsy | `Land_House_1W04_Yellow` | 19401540 | 4 | 34,72 m |

## Recorrido del jugador

En **Ust-Luga** el personaje entró por el hueco de la cerca, visitó la habitación lateral, cruzó el distribuidor y salió al patio por la galería. En las capturas se distinguen el escalón de piedra del porche, el banco a un lado de la entrada y la torre de Capitanía detrás del tejado.

En **Begunitsy** el personaje cruzó el espacio entre la cerca y la vegetación, entró en la cocina y volvió a la calle por el mismo zaguán. La silla caída junto a la mesa quedó a 56,5 cm de la línea que siguió el centro del personaje en el cliente y a 56,8 cm en la del servidor. Son distancias a la geometría de la silla, medidas sobre las trayectorias registradas. El peldaño y la puerta del porche se ven en la sexta foto.

En una visita del cliente y del servidor se cotejaron 23 puntos, con 297 muestras del servidor y 274 del cliente. El servidor comprobó el estado cerrado y después la apertura completa de las seis puertas de paso. El personaje caminó con los controles de movimiento del juego. En ambos registros atravesó los mismos umbrales en el mismo orden y conservó el 100 % de salud. La distancia excluye el traslado entre pueblos y los movimientos para tomar fotografías. La prueba no incluye la interacción manual con los tiradores.

## Comprobaciones de edición

- Se compararon dos compilaciones locales de 8.047 objetos. Se conservaron las matrices y los identificadores de los 2.586.501 objetos del mundo, los apoyos, las alturas y las 2.792 vías. Se actualizaron los dos modelos, las dos clases y los dos colores de símbolo.
- Se contrastó el giro de las seis hojas con el mobiliario y con los obstáculos exteriores. Los contactos pequeños entre cada hoja y su propio cerco se limitan a los extremos. Ningún mueble invade el giro. Los dos registros de estufa están fuera del recorrido.
- Los 27 PBO se releyeron y se contrastaron con la versión anterior. De 20.535 entradas se conservaron 20.533 byte por byte. Cambian `baltic_trial.wrp` y `config.bin`. Se declara la dependencia `DZ_Structures_Sakhal` y los edificios se resuelven desde la instalación del juego.
- Los registros de carga filtrados no muestran incidencias vinculadas a estas viviendas. Se observaron avisos del entorno de prueba sobre efectos gráficos y el personaje de ensayo, con el mismo recuento por categoría que en la visita anterior. El servidor arrancó sin errores de script.

## Entrega privada

Usar `Baltic-Casas.zip` en los dos extremos. La edición acumulada `Baltic-Edicion.zip` conserva la entrega anterior y la nueva capa `casas/`. Abrir `Galeria.html` junto a la carpeta `Fotos` y los dos planos, o descomprimir `Baltic-Fotos.zip` completo. Las ocho capturas son originales del cliente, a 1.600 × 900.

Los resultados se recogen en `estado-01.json` y `estado-02.json`. Para continuar o recuperar la entrega anterior, consultar [Edición y recuperación](EDICION.md).

La malla de IA sigue siendo la heredada. Su generación queda para el cierre de la geometría del mapa. Esta visita no comprueba el botín ni el movimiento de infectados.
