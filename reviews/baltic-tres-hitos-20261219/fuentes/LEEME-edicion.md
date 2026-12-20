# Edición de Baltic · Begunitsy y Ust-Luga

En la raíz del archivo, `fuente.json` apunta al mundo activo y `sha256.json` recoge cada entrada. Esta edición ya contiene Moskovski y su plaza. No hay que sumar las entregas anteriores al mod ni cargar en paralelo los dos prototipos llamados Baltic_UstLuga.

## Qué abrir

- `hitos/Baltic-Hitos.json` da las cuatro ubicaciones en metros. Las coordenadas de la matriz están en orden X, altura, Z. Los identificadores de objeto permanecen estables. El índice de fila depende de la versión del WRP. El registro actualizado de la plaza se encuentra en `hitos/registro_plaza.json`.
- El WRP completo que lee el motor está en `hitos/mundo/baltic_trial.wrp`. Su configuración está en `hitos/config/`. Las capas de suelo corregidas se encuentran bajo `suelo/`, siguiendo la ruta del mapa. Las anteriores están en `control/b87d5a4f/`. La malla de IA permanece heredada en el mod.
- `hitos/terreno/` reúne las alturas, los movimientos de objetos, las rutas exteriores y las capas modificadas. El cambio en cada nodo está registrado con su cota previa. Las dos ramas `testigo` e `intervencion` contienen los sectores de comparación utilizados para la integración. Sus WRP parciales no sustituyen al mundo completo.
- Las fichas de autor y las identidades de los paquetes están en `hitos/identidades.json`. El plan y las fuentes de integración documentan el proceso en el árbol de trabajo de Baltic. Los scripts dependen de la biblioteca de construcción del proyecto y de las herramientas locales de DayZ.

## Editar los edificios

| Carpeta de proyecto | Clase en el mapa | Contenido |
|---|---|---|
| `begunitsy_dk` | `Land_Begunitsy_DK` | Casa de la Cultura |
| `baltic_harbour` | `Land_Baltic_Harbour` | Capitanía, oficinas y puestos |
| `baltic_logyard` | `Land_Baltic_Logyard` | Terminal maderera con torre |

Para formar cada carpeta de proyecto, conservar las rutas relativas de ese prefijo. Reunir los P3D de `mlod/<prefijo>/`, las tres declaraciones de `hitos/proyecto/<prefijo>/`, los RVMAT de `material/fuentes/<prefijo>/` y los PAA de `material/<prefijo>/`. Los ODOL, los RVMAT de juego y los binarios ya preparados están en `odol/<prefijo>/` y `material/<prefijo>/`. No usar los ODOL ni los binarios como entradas de autoría. Conservar los dos modelos auxiliares de la Capitanía.

La terminal maderera se entra por los extremos y el patio posterior. El frente de carga cerrado queda junto a la zona de giro del camión, que se mantiene libre.

Para volver al estado anterior, usar íntegramente la entrega de Moskovski y plaza `b87d5a4f`. Mezclar la configuración nueva con los tres PBO anteriores impediría resolver las dependencias.
